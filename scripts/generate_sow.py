#!/usr/bin/env python3
"""
nypl_sow_generator.py — NYPL Vendor Digitization Statement of Work Generator

Reads an NYPL inventory Excel template and produces a formatted PDF Statement
of Work (SOW) for submission to a digitization vendor.

Usage:
    python generate_sow.py -i inventory.xlsx --vendor BLW --ocr \
        --contact-name "Name" --contact-email "name@nypl.org"

    # Specialist vendor: TIFF production files and a file metadata
    # spreadsheet in place of JSON sidecars (BagIt packaging still required)
    python generate_sow.py -i inventory.xlsx --vendor CAW --alternate-deliverables \
        --contact-name "Name" --contact-email "name@nypl.org"

Dependencies:
    pip install pandas openpyxl reportlab
"""

import argparse
import datetime
import logging
import sys
from typing import Any

import pandas as pd
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.platypus import (
    HRFlowable,
    KeepTogether,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")

# Vendor display-name registry
VENDORS: dict[str, str] = {
    "BLW": "Backstage Library Works",
    "CAW": "Chicago Albumen Works",
}

# Vendor address registry
VENDOR_ADDRESSES: dict[str, str] = {
    "BLW": "Backstage Library Works<br/>Nine S. Commerce Way<br/>Bethlehem, PA, US<br/>18017",
    "CAW": "Chicago Albumen Works<br/>174 Front Street<br/>Housatonic, MA 01236",
}

# Physical shipping destination for digital deliverables
DELIVERY_ADDRESS = """\
New York Public Library<br/>
31-11 Thomson Ave., Room 305<br/>
Long Island City, NY 11101"""

SPEC_BASE = "https://nypl-research.github.io/digital-imaging-resources/docs/vendor_digitization"

# Columns of the file metadata spreadsheet that replaces JSON sidecars under
# --alternate-deliverables. Barcode, sequence number, side and file role are
# read from the filename, and item-level fields come from the Library's
# inventory, so the vendor records only what the filename cannot carry.
FILE_METADATA_COLUMNS: list[tuple[str, str, str]] = [
    ("file_path", "Required",
     "Path of the file within its bag, e.g. 33433012345678/data/u003/33433012345678_00141_pres.tif"),
    ("sequence_label", "Optional", "Human-readable position, e.g. Recto, Page 42, Front cover"),
    ("capture_date", "Required", "Date of capture, YYYY-MM-DD"),
    ("capture_device", "Required", "Camera or scanner make and model"),
    ("lens", "Optional", "Lens, if applicable"),
    ("capture_software", "Required", "Capture software name and version"),
    ("calibration_target", "Required", "Filename of the target image this capture was made under"),
    ("operator", "Optional", "Name or initials of the operator"),
    ("notes", "Optional", "Condition observations, capture exceptions, or other notes"),
]

# ---------------------------------------------------------------------------
# Excel template constants
# ---------------------------------------------------------------------------

# The NYPL inventory template has 3 rows of institutional header (rows 0-2),
# row 3 is the true column header, and rows 4-5 are instruction / example
# rows that must be discarded before processing.
TEMPLATE_SKIP_ROWS: list[int] = [0, 1, 2, 4, 5]

REQUIRED_COLUMNS: list[str] = [
    "barcode",
    "object_type",
    "object_format",
    "[INFO] estimated_page_count",
]

# Column names with the [INFO] prefix used throughout the template
COL_PAGE_COUNT = "[INFO] estimated_page_count"
COL_IS_OVERSIZED = "[INFO] is_oversized"
COL_NEEDS_CATALOGING = "[INFO] needs_cataloging"
COL_DIGITIZE = "[INFO] digitize"

# Standard-industry microfilm frame estimates for 100-foot reels
MICROFILM_ESTIMATES: dict[str, int] = {
    "35mm": 800,
    "16mm": 2500,
}

# String values that map to boolean True for flag columns
TRUTHY_VALUES: frozenset[str] = frozenset({"YES", "Y", "TRUE", "1", "T"})
FALSY_VALUES: frozenset[str] = frozenset({"NO", "N", "FALSE", "0", "F"})

# ---------------------------------------------------------------------------
# PDF colour palette
# ---------------------------------------------------------------------------

CLR_NAVY        = colors.HexColor("#1A365D")   # Document title
CLR_BLUE        = colors.HexColor("#2B6CB0")   # Section headings / links
CLR_BLUE_LIGHT  = colors.HexColor("#EBF4FF")   # Table header background
CLR_STRIPE      = colors.HexColor("#F7FAFC")   # Alternating table row
CLR_RULE        = colors.HexColor("#BEE3F8")   # Horizontal divider
CLR_BORDER      = colors.HexColor("#CBD5E0")   # Table grid
CLR_HEADER_TXT  = colors.HexColor("#2D3748")   # Table header text
CLR_META        = colors.HexColor("#718096")   # Page header / footer text
CLR_ITALIC      = colors.HexColor("#4A5568")   # Disclaimer / fine print
CLR_TOTAL_BG    = colors.HexColor("#EBF8FF")   # Totals row background

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def get_clean_unique(series: pd.Series) -> list[str]:
    """Return unique, non-empty, non-NaN string values from a pandas Series."""
    return [
        str(v).strip()
        for v in series.dropna().unique()
        if str(v).strip() and str(v).lower() != "nan"
    ]


def get_column_or_empty(df: pd.DataFrame, col: str) -> pd.Series:
    """Return the named column, or an empty Series if the column is absent."""
    return df[col] if col in df.columns else pd.Series(dtype=str)


# ---------------------------------------------------------------------------
# Inventory parsing
# ---------------------------------------------------------------------------


def parse_inventory(excel_path: str) -> dict[str, Any]:
    """
    Parse the NYPL inventory Excel template and return aggregated statistics.

    Inventories mix three kinds of rows: a barcoded item (one row, or one row
    per intellectual unit), a unit inside a container-level box (packaging_level
    = container, unit_index filled), and a container-level box whose contents
    are not yet listed (packaging_level = container, unit_index blank, with an
    image estimate for the whole box). Volume is therefore counted in barcodes
    and units, never in rows. Rows marked "[INFO] digitize" = No are excluded.

    Raises:
        FileNotFoundError: If the file path does not exist.
        ValueError: If the expected sheet or required columns are missing.
        RuntimeError: For all other read errors.
    """
    try:
        df = pd.read_excel(
            excel_path,
            sheet_name="Inventory Template",
            header=0,
            skiprows=TEMPLATE_SKIP_ROWS,
            dtype={"barcode": str},
        )
    except FileNotFoundError:
        raise FileNotFoundError(f"File not found: {excel_path}")
    except ValueError as e:
        raise ValueError(
            "Could not find the sheet 'Inventory Template' in the Excel file."
        ) from e
    except Exception as e:
        raise RuntimeError(f"Unexpected error reading the Excel file: {e}") from e

    # Normalise column names
    df.columns = [str(col).strip() for col in df.columns]

    # Validate required columns
    missing = [c for c in REQUIRED_COLUMNS if c not in df.columns]
    if missing:
        raise ValueError(f"Missing required column(s): {', '.join(missing)}")

    # Drop rows with no barcode (blank template rows)
    df["barcode"] = df["barcode"].astype(str).str.strip().str.replace(r"\.0$", "", regex=True)
    df = df[~df["barcode"].isin(["", "nan", "None"])].copy()
    if df.empty:
        raise ValueError("The inventory has no rows with a barcode.")

    for col in ("object_type", "object_format"):
        df[col] = df[col].fillna("").astype(str).str.strip()

    def flag(col: str, values: frozenset[str]) -> pd.Series:
        if col not in df.columns:
            return pd.Series(False, index=df.index)
        return df[col].astype(str).str.strip().str.upper().isin(values)

    df["_container"] = (
        get_column_or_empty(df, "packaging_level").reindex(df.index)
        .astype(str).str.strip().str.lower() == "container"
    )
    df["_has_unit"] = (
        pd.to_numeric(get_column_or_empty(df, "unit_index").reindex(df.index), errors="coerce")
        .notna()
    )
    df["_skip"] = flag(COL_DIGITIZE, FALSY_VALUES)
    skipped_units = int(df["_skip"].sum())
    df = df[~df["_skip"]].copy()

    # ---- Image estimates ---------------------------------------------------
    # A blank or zero estimate means "not yet estimated", not "no images".
    est = pd.to_numeric(df[COL_PAGE_COUNT], errors="coerce")
    df["_est"] = est.where(est > 0)

    # Roll microfilm with no count: apply a standard reel estimate once per
    # barcode (not once per unit row, which would overcount multi-unit reels).
    estimated_reels = 0
    for gauge, estimate in MICROFILM_ESTIMATES.items():
        is_gauge = df["object_format"].str.contains(f"{gauge} roll microfilm", case=False)
        for bc in df.loc[is_gauge, "barcode"].unique():
            rows = df.index[df["barcode"] == bc]
            if df.loc[rows, "_est"].isna().all():
                df.loc[rows[0], "_est"] = estimate
                estimated_reels += 1

    # ---- Volume ------------------------------------------------------------
    items = df[~df["_container"]]
    boxes = df[df["_container"]]
    units = boxes[boxes["_has_unit"]]

    est_by_barcode = df.groupby("barcode")["_est"].sum(min_count=1)
    unestimated = set(est_by_barcode[est_by_barcode.isna()].index)

    summary_rows = []
    for (otype, ofmt), g in df.groupby(["object_type", "object_format"], sort=True):
        summary_rows.append({
            "object_type": otype or "(not specified)",
            "object_format": ofmt or "(not specified)",
            "items": g.loc[~g["_container"], "barcode"].nunique(),
            "boxes": g.loc[g["_container"], "barcode"].nunique(),
            "units": int((g["_container"] & g["_has_unit"]).sum()),
            "est_images": int(g["_est"].sum()),
        })
    type_format_summary = pd.DataFrame(summary_rows)

    # Boxes that appear under more than one format (counted under each)
    box_formats = boxes.groupby("barcode")[["object_type", "object_format"]].apply(
        lambda g: len(g.drop_duplicates())
    ) if not boxes.empty else pd.Series(dtype=int)

    # ---- Flags -------------------------------------------------------------
    for col, default in [(COL_IS_OVERSIZED, "NO"), (COL_NEEDS_CATALOGING, "NO")]:
        if col in df.columns:
            df[col] = df[col].astype(str).str.strip().str.upper()
        else:
            df[col] = default
    notes = get_column_or_empty(df, "physical_condition_notes").reindex(df.index)
    has_notes = notes.notna() & ~notes.astype(str).str.strip().str.lower().isin(["", "nan"])

    oversized_count = int(df[COL_IS_OVERSIZED].isin(TRUTHY_VALUES).sum())
    needs_cat_count = int(df[COL_NEEDS_CATALOGING].isin(TRUTHY_VALUES).sum())

    return {
        "project_codes": ", ".join(get_clean_unique(get_column_or_empty(df, "project_code"))) or "N/A",
        "funding_sources": ", ".join(get_clean_unique(get_column_or_empty(df, "funding_source"))) or "N/A",
        "divisions": ", ".join(get_clean_unique(get_column_or_empty(df, "division_code"))) or "N/A",
        "item_count": items["barcode"].nunique(),
        "box_count": boxes["barcode"].nunique(),
        "unit_count": len(units),
        "boxes_without_units": boxes.groupby("barcode")["_has_unit"].any().eq(False).sum()
        if not boxes.empty else 0,
        "total_est_images": int(df["_est"].sum()),
        "unestimated_items": len(unestimated & set(items["barcode"])),
        "unestimated_boxes": len(unestimated & set(boxes["barcode"])),
        "skipped_units": skipped_units,
        "multi_format_boxes": int((box_formats > 1).sum()),
        "has_roll_microfilm": bool(
            df["object_format"].str.contains("roll microfilm", case=False).any()
        ),
        "estimated_reels": estimated_reels,
        "type_format_summary": type_format_summary,
        "oversized_count": oversized_count,
        "needs_cat_count": needs_cat_count,
        "needs_cataloging": needs_cat_count > 0,
        "condition_notes_count": int(has_notes.sum()),
    }


# ---------------------------------------------------------------------------
# PDF page callback
# ---------------------------------------------------------------------------


def add_header_footer(canvas, doc) -> None:  # noqa: ANN001 — ReportLab callback sig
    """Draw the NYPL page header and page-number footer on every page."""
    _ = doc  # Required by ReportLab's onPage callback signature; unused here.
    canvas.saveState()

    # ---- Footer: page number (bottom-right) --------------------------------
    canvas.setFont("Helvetica", 9)
    canvas.setFillColor(CLR_META)
    canvas.drawRightString(
        letter[0] - 50, 22, f"Page {canvas.getPageNumber()}"
    )

    # ---- Header: NYPL tag (top-left) with thin rule beneath ----------------
    canvas.setFont("Helvetica-Bold", 9)
    canvas.setFillColor(CLR_META)
    canvas.drawString(50, letter[1] - 26, "New York Public Library | Vendor Digitization Services")

    canvas.setStrokeColor(CLR_RULE)
    canvas.setLineWidth(0.75)
    canvas.line(50, letter[1] - 32, letter[0] - 50, letter[1] - 32)

    canvas.restoreState()


# ---------------------------------------------------------------------------
# PDF generation
# ---------------------------------------------------------------------------


def _build_styles() -> dict[str, ParagraphStyle]:
    """Return a dict of named ParagraphStyles for the SOW document."""
    base = getSampleStyleSheet()
    return {
        "title": ParagraphStyle(
            "DocTitle", parent=base["Heading1"],
            fontSize=20, leading=26,
            textColor=CLR_NAVY,
            spaceBefore=0, spaceAfter=10,
        ),
        "meta": ParagraphStyle(
            "DocMeta", parent=base["Normal"],
            fontSize=10, leading=14,
            textColor=CLR_META,
            spaceAfter=6,
        ),
        "heading": ParagraphStyle(
            "SectionHeader", parent=base["Heading2"],
            fontSize=12, leading=15,
            textColor=CLR_BLUE,
            spaceBefore=12, spaceAfter=6,
        ),
        "body": ParagraphStyle(
            "Body", parent=base["Normal"],
            fontSize=10, leading=14,
            spaceAfter=8,
        ),
        "list": ParagraphStyle(
            "List", parent=base["Normal"],
            fontSize=10, leading=14,
            spaceAfter=4, leftIndent=15,
        ),
        "table_body": ParagraphStyle(
            "TableBody", parent=base["Normal"],
            fontSize=9, leading=11,
            spaceAfter=0,
        ),
        "table_bold": ParagraphStyle(
            "TableBold", parent=base["Normal"],
            fontSize=9, leading=11,
            fontName="Helvetica-Bold",
            spaceAfter=0,
        ),
        "disclaimer": ParagraphStyle(
            "Disclaimer", parent=base["Normal"],
            fontSize=8.5, leading=12,
            textColor=CLR_ITALIC,
            spaceBefore=4, spaceAfter=4,
            fontName="Helvetica-Oblique",
        ),
    }


def _build_inventory_table(
    data: dict[str, Any], styles: dict[str, ParagraphStyle]
) -> Table:
    """Build the inventory breakdown table with alternating rows and a totals row.

    Count columns appear only when the inventory has that kind of material:
    barcoded items, container-level boxes, and the units listed inside them.
    """
    summary: pd.DataFrame = data["type_format_summary"]
    tb = styles["table_body"]
    tbo = styles["table_bold"]

    count_cols = [
        (key, label, total) for key, label, total in (
            ("items", "Items", data["item_count"]),
            ("boxes", "Boxes", data["box_count"]),
            ("units", "Units in Boxes", data["unit_count"]),
        ) if total
    ]
    cols = count_cols + [("est_images", "Est. Images", data["total_est_images"])]

    rows = [[Paragraph("<b>Object Type</b>", tbo), Paragraph("<b>Object Format</b>", tbo)]
            + [Paragraph(f"<b>{label}</b>", tbo) for _, label, _ in cols]]
    for _, row in summary.iterrows():
        rows.append([Paragraph(str(row["object_type"]), tb),
                     Paragraph(str(row["object_format"]), tb)]
                    + [Paragraph(f"{row[key]:,}" if row[key] else "—", tb) for key, _, _ in cols])
    # Totals count each barcode once, even where a box spans several formats.
    rows.append([Paragraph("<b>TOTAL</b>", tbo), Paragraph("", tb)]
                + [Paragraph(f"<b>{total:,}</b>", tbo) for _, _, total in cols])

    num_w = 74
    text_w = (512 - num_w * len(cols)) / 2
    table = Table(rows, colWidths=[text_w, text_w] + [num_w] * len(cols), repeatRows=1)

    # Alternating stripe commands (skip header row 0 and totals row -1)
    stripe_cmds = [
        ("BACKGROUND", (0, i), (-1, i), CLR_STRIPE)
        for i in range(2, len(rows) - 1, 2)
    ]

    table.setStyle(TableStyle([
        # Header row
        ("BACKGROUND",    (0, 0),  (-1, 0),  CLR_BLUE_LIGHT),
        ("TEXTCOLOR",     (0, 0),  (-1, 0),  CLR_HEADER_TXT),
        ("BOTTOMPADDING", (0, 0),  (-1, 0),  8),
        ("TOPPADDING",    (0, 0),  (-1, 0),  8),
        # Totals row
        ("BACKGROUND",    (0, -1), (-1, -1), CLR_TOTAL_BG),
        ("TOPPADDING",    (0, -1), (-1, -1), 6),
        ("BOTTOMPADDING", (0, -1), (-1, -1), 6),
        ("LINEABOVE",     (0, -1), (-1, -1), 1.0, CLR_BLUE),
        # Global
        ("FONTSIZE",      (0, 0),  (-1, -1), 9),
        ("VALIGN",        (0, 0),  (-1, -1), "MIDDLE"),
        ("TOPPADDING",    (0, 1),  (-1, -2), 5),
        ("BOTTOMPADDING", (0, 1),  (-1, -2), 5),
        ("GRID",          (0, 0),  (-1, -1), 0.4, CLR_BORDER),
        *stripe_cmds,
    ]))

    return table


def _volume_lines(data: dict[str, Any]) -> list[str]:
    """Describe the physical and image volume in plain sentences."""
    def n(count: int, word: str, plural: str = "") -> str:
        return f"{count:,} {word if count == 1 else (plural or word + 's')}"

    parts = []
    if data["item_count"]:
        parts.append(n(data["item_count"], "barcoded item"))
    if data["box_count"]:
        box = n(data["box_count"], "box", "boxes")
        box += " digitized at container level"
        detail = []
        if data["unit_count"]:
            detail.append(f"{n(data['unit_count'], 'listed unit')}")
        if data["unit_count"] and data["boxes_without_units"]:
            detail.append(f"{n(data['boxes_without_units'], 'box', 'boxes')} not yet listed")
        if detail:
            box += f" ({'; '.join(detail)})"
        parts.append(box)
    lines = [f"<b>Physical Volume:</b> {' and '.join(parts)}"]

    images = f"<b>Estimated Total Image Volume:</b> {data['total_est_images']:,} images"
    gaps = []
    if data["unestimated_boxes"]:
        gaps.append(n(data["unestimated_boxes"], "box", "boxes"))
    if data["unestimated_items"]:
        gaps.append(n(data["unestimated_items"], "item"))
    if gaps:
        images += (f" (excludes {' and '.join(gaps)} not yet estimated; see the note "
                   "under Section 2)")
    lines.append(images)
    if data["skipped_units"]:
        lines.append(
            f"<b>Not to Be Digitized:</b> {n(data['skipped_units'], 'listed unit')} marked "
            "\"digitize: No\" in the inventory, excluded from all counts above"
        )
    return lines


def generate_sow_pdf(
    data: dict[str, Any], args: argparse.Namespace, output_filename: str
) -> None:
    """Generate a PDF Statement of Work from parsed inventory data."""

    doc = SimpleDocTemplate(
        output_filename,
        pagesize=letter,
        rightMargin=50, leftMargin=50,
        topMargin=55, bottomMargin=50,
    )

    styles = _build_styles()
    story: list = []

    today_str = datetime.date.today().strftime("%B %-d, %Y")
    vendor_full_name = VENDORS.get(args.vendor, args.vendor)
    vendor_full_address = VENDOR_ADDRESSES.get(args.vendor, vendor_full_name)
    needs_cataloging: bool = data["needs_cataloging"]

    # ---- Title block -------------------------------------------------------
    story.append(Paragraph("Statement of Work: Image-Based Digitization", styles["title"]))
    story.append(Paragraph(
        f"<b>Project:</b> {data['project_codes']} &nbsp;&nbsp;|&nbsp;&nbsp; <b>Date:</b> {today_str}",
        styles["meta"],
    ))
    story.append(HRFlowable(width="100%", thickness=1.5, color=CLR_NAVY, spaceAfter=10))

    # ---- Contact block -----------------------------------------------------
    link_color = CLR_BLUE.hexval()
    story.append(Paragraph(
        f"<b>Statement of Work prepared by:</b><br/>"
        f"New York Public Library, Vendor Digitization Services<br/>"
        f"{args.contact_name} — "
        f'<a href="mailto:{args.contact_email}" color="{link_color}">'
        f"{args.contact_email}</a>"
        f"<br/><br/>"
        f"<b>Estimate Requested From:</b><br/>"
        f"{vendor_full_address}",
        styles["body"],
    ))
    story.append(Spacer(1, 4))

    # ---- Introduction ------------------------------------------------------
    story.append(Paragraph("Introduction", styles["heading"]))
    story.append(Paragraph(
        f"The New York Public Library (NYPL) invites {vendor_full_name} to submit a "
        "formal cost estimate for image-based digitization services in support of an archival "
        "preservation initiative. This Statement of Work (SOW) defines the project scope, "
        "technical specifications, and deliverable requirements to serve as the basis for "
        "that estimate.<br/><br/>"
        "All work is contingent upon issuance of an NYPL Purchase Order (PO). No work may "
        "commence prior to receipt of an authorized PO. Please submit your estimate by email "
        "to the NYPL contacts listed above. Where a Master Service Agreement (MSA) is in "
        "effect, all pricing must conform to its established terms; any materials, formats, "
        "or services that fall outside existing MSA scope must be identified and quoted "
        "separately.<br/><br/>"
        "<b>Please structure your estimate with a separate subtotal for each of the "
        "following cost categories:</b>",
        styles["body"],
    ))

    # Build ordered list of estimate subtotals dynamically
    subtotals = [
        "(a) Image capture and digitization services — itemized by object type and format, "
        "with separate line items for any applicable special handling surcharges",
        "(b) Return shipping costs for digital storage media",
    ]
    optional_items: list[str] = []
    if args.vendor_shipping:
        optional_items.append("Secure transit / shipping of physical materials")
    if args.vendor_packing:
        optional_items.append("On-site collection packing and preparation services")
    if args.ocr:
        optional_items.append("OCR / Text extraction services")
    if needs_cataloging:
        optional_items.append(
            "Cataloging and bibliographic services "
            "(original cataloging and bibliographic record creation)"
        )

    for i, label in enumerate(optional_items, start=ord("c")):
        subtotals.append(f"({chr(i)}) {label}")

    for item in subtotals:
        story.append(Paragraph(item, styles["list"]))
    story.append(Spacer(1, 8))

    # ---- Section 1: Project Overview ---------------------------------------
    story.append(HRFlowable(width="100%", thickness=0.5, color=CLR_RULE, spaceAfter=2))
    story.append(Paragraph("1. Project Overview &amp; Scope", styles["heading"]))
    overview = [
        f"<b>Project Code(s):</b> {data['project_codes']}",
        f"<b>Division(s):</b> {data['divisions']}",
        f"<b>Funding Source(s):</b> {data['funding_sources']}",
        *_volume_lines(data),
    ]
    story.append(Paragraph("<br/>".join(f"• {line}" for line in overview), styles["body"]))

    # ---- Section 2: Inventory Breakdown ------------------------------------
    story.append(HRFlowable(width="100%", thickness=0.5, color=CLR_RULE, spaceAfter=2))
    heading = Paragraph("2. Inventory Breakdown", styles["heading"])
    table = _build_inventory_table(data, styles)
    # Keep the heading with a short table; let long tables split (header repeats).
    if len(data["type_format_summary"]) <= 15:
        story.append(KeepTogether([heading, table]))
    else:
        story.extend([heading, table])
    notes: list[str] = []
    if data["box_count"]:
        notes.append(
            "Boxes are digitized at container level: each box is one barcode and one "
            "delivery package, and the units listed for it (folders, sleeves, or "
            "individual items) are its unit subdirectories."
            + (" A box holding more than one format is counted under each of its formats; "
               "the total counts each box once." if data["multi_format_boxes"] else "")
        )
    if data["unestimated_boxes"] or data["unestimated_items"]:
        notes.append(
            "Image counts are not yet available for some materials, and the estimated "
            "image volume excludes them. Please quote per-image rates for each format so "
            "that the final cost can be confirmed once counts are known, and note any "
            "survey or scoping charge separately."
        )
    if data["has_roll_microfilm"] and data["estimated_reels"]:
        notes.append(
            f"Where exact frame counts for roll microfilm are unavailable "
            f"({data['estimated_reels']:,} reel{'' if data['estimated_reels'] == 1 else 's'}), "
            "estimates use standard 100-foot reel averages — typically 800 frames for 35mm "
            "and 2,500 frames for 16mm — based on common library digitization benchmarks. "
            "Actual counts will vary by reduction ratio, document size, and filming standard."
        )
    for note in notes:
        story.append(Paragraph(f"Note: {note}", styles["disclaimer"]))
    story.append(Spacer(1, 6))

    # ---- Section 3: Special Handling ---------------------------------------
    story.append(HRFlowable(width="100%", thickness=0.5, color=CLR_RULE, spaceAfter=2))
    story.append(Paragraph("3. Special Handling &amp; Logistics Flags", styles["heading"]))
    story.append(Paragraph(
        f"• <b>Oversized:</b> {data['oversized_count']:,} item(s) or unit(s) flagged as oversized.<br/>"
        f"• <b>Condition Notes:</b> {data['condition_notes_count']:,} item(s) or unit(s) have "
        f"documented physical condition notes.<br/>"
        f"• <b>Cataloging Required:</b> {data['needs_cat_count']:,} item(s) or unit(s) require "
        f"cataloging and bibliographic services from the vendor.",
        styles["body"],
    ))

    # ---- Section 4: Technical Specifications -------------------------------
    story.append(HRFlowable(width="100%", thickness=0.5, color=CLR_RULE, spaceAfter=2))
    story.append(Paragraph("4. Technical Specifications", styles["heading"]))
    alt = args.alternate_deliverables
    docs = [("Digital Asset Specifications", "digital_asset_specifications")]
    if not alt:
        docs.append(("JSON Sidecar Schema and Validation", "json_schema_sidecar"))
    docs.append(("Inventory Spreadsheet Instructions", "inventory_spreadsheet_spec"))
    links = "<br/><br/>".join(
        f"<b>{n}. {label}:</b><br/>"
        f'<a href="{SPEC_BASE}/{slug}/" color="{link_color}">{slug}</a>'
        for n, (label, slug) in enumerate(docs, start=1)
    )
    intro = (
        "Vendor shall adhere strictly to NYPL's image-based digitization standards, "
        "with the project-specific modifications listed below, which take precedence "
        "over the linked documentation where they differ."
        if alt else
        "Vendor shall adhere strictly to NYPL's image-based digitization standards."
    )
    story.append(Paragraph(
        f"{intro} Please review the following required documentation:<br/><br/>{links}",
        styles["body"],
    ))

    if alt:
        story.append(Paragraph(
            "<b>Project-Specific Modifications:</b>", styles["body"],
        ))
        mods = [
            "<b>TIFF production files.</b> Production (<i>prod</i>) files shall be delivered "
            "as lossless TIFF (.tif, ZIP/Deflate compression) as described in Section 2.6.3 "
            "of the Digital Asset Specifications, in place of HTJ2K. Preservation "
            "(<i>pres</i>) files remain TIFF as specified for each material type. All other "
            "requirements for each file role (bit depth, color profile, resolution, "
            "cropping, inversion of negatives, and embedded metadata) still apply.",

            "<b>File metadata spreadsheet in place of JSON sidecars.</b> JSON sidecar files "
            "are not required for this project. Instead, the vendor shall deliver one file "
            "metadata spreadsheet per delivery batch, with one row for every delivered "
            "preservation, production, and OCR file. Name it "
            "<i>[project_code]_[batch_id]_file_metadata.csv</i> (or .xlsx) and place it in "
            "the <i>data/</i> directory of the batch's calibration target bag, alongside "
            "<i>target_log.csv</i>. The required columns are listed in Appendix A.",

            "<b>BagIt packaging still required.</b> File naming, the one-bag-per-barcode "
            "rule, unit subdirectories, MD5 manifests, and the batch calibration target "
            "bag remain as specified in Section 7 of the Digital Asset Specifications.",
        ]
        for m in mods:
            story.append(Paragraph(f"• {m}", styles["list"]))
        story.append(Spacer(1, 6))

    # ---- Section 4 key requirements callout --------------------------------
    story.append(Paragraph(
        "<b>Key Requirements (see full specification for detail):</b>",
        styles["body"],
    ))
    key_reqs = [
        "<b>No silent substitution.</b> The vendor shall not substitute file formats, "
        "compression methods, color profiles, bit depths, resolutions, OCR formats, "
        "naming conventions, metadata fields, or delivery structures without prior "
        "written approval from the Library.",

        "<b>Two files per captured image.</b> Every captured image is delivered as one "
        "preservation file (<i>pres</i>, TIFF) and one production file (<i>prod</i>, "
        + ("TIFF" if alt else "HTJ2K preferred, or TIFF") +
        "), for all material types. For negatives (film and glass), the preservation "
        "file is the raw, un-inverted negative and the production file is the inverted "
        "positive; no other polarity version is delivered. Access derivatives such as "
        "JPEGs are not delivered. Each side of a flat object captured separately (e.g., "
        "recto and verso) is its own captured image. OCR files are added only where OCR "
        "is in scope. Vendors must confirm their pricing reflects this file structure.",

        *([] if alt else [
            "<b>JSON sidecar 1:1 pairing and co-location.</b> Every delivered asset — "
            "including all preservation, production, and OCR files — must be "
            "accompanied by exactly one matching JSON sidecar file. Bulk or combined "
            "JSON manifests do not satisfy this requirement. The sidecar filename must "
            "match its paired asset character-for-character, changing only the "
            "extension to .json, and must reside in the same directory as its paired "
            "asset.",
        ]),

        "<b>Continuous absolute sequence numbering.</b> For multi-unit items (e.g., "
        "microfilm reels containing multiple distinct intellectual works), the physical "
        "frame sequence must be continuous across the complete barcode-level object. "
        "Sequence numbering must not reset at intellectual unit boundaries. "
        "All files derived from the same physical frame must share the same "
        "absolute sequence number.",

        "<b>Pilot batch required before mass production.</b> The vendor must deliver "
        "a representative pilot batch consisting of at least one complete bag per format type "
        "for Library review and approval before full production begins. Mass production shall "
        "not commence until the Library provides written approval of the pilot, unless this "
        "requirement is explicitly waived in writing.",
    ]
    for req in key_reqs:
        story.append(Paragraph(f"• {req}", styles["list"]))
    story.append(Spacer(1, 6))

    # ---- Section 5: Expanded Services (conditional) -----------------------
    has_expanded = any([args.vendor_shipping, args.vendor_packing, args.ocr, needs_cataloging])
    if has_expanded:
        story.append(HRFlowable(width="100%", thickness=0.5, color=CLR_RULE, spaceAfter=2))
        story.append(Paragraph("5. Expanded Services Requirements", styles["heading"]))

        expanded: list[tuple[str, str]] = []
        if args.vendor_packing:
            expanded.append((
                "On-Site Packing and Collection Preparation",
                "The Contractor shall provide professional, on-site packing services at NYPL "
                "facilities prior to transport using archival-grade, acid-free, or "
                "high-density packing materials. Pre-transport inventory verification against "
                "the NYPL manifest is required.",
            ))
        if args.vendor_shipping:
            expanded.append((
                "Secure Transportation",
                "The Contractor shall provide secure, climate-controlled logistics with "
                "shock/vibration mitigation. Cargo areas must remain locked at all times, "
                "and transit must be dedicated exclusively to NYPL materials unless "
                "otherwise authorized.",
            ))
        if args.ocr:
            expanded.append((
                "OCR and Text Extraction",
                "The Contractor shall provide OCR / text extraction services for suitable "
                "materials. Deliverables may include Searchable PDF, plain text, ALTO XML, "
                "or METS/ALTO packages as defined in final project specs. Searchable PDF "
                "shall not be the exclusive deliverable without explicit NYPL approval.",
            ))
        if needs_cataloging:
            expanded.append((
                "Cataloging and Bibliographic Services",
                "The Contractor shall provide cataloging, bibliographic record creation, or "
                "metadata remediation services conforming to NYPL-specified standards "
                "(e.g., RDA, MARC21). The Contractor shall not make direct changes in NYPL "
                "systems unless expressly authorized.",
            ))


        for title, body in expanded:
            story.append(Paragraph(f"<b>{title}:</b>", styles["body"]))
            story.append(Paragraph(body, styles["list"]))

    # ---- Section 6 (or 5): Deliverables & Shipping -------------------------
    delivery_section = 6 if has_expanded else 5
    story.append(HRFlowable(width="100%", thickness=0.5, color=CLR_RULE, spaceAfter=2))
    story.append(Paragraph(f"{delivery_section}. Deliverables &amp; Shipping Addresses", styles["heading"]))
    story.append(Paragraph(
        f"Please ship the first hard drive for Library review as soon as it is complete. "
        f"For larger projects, ship the remaining drives in batches of 3–5; for smaller "
        f"projects, the remaining drives may ship together, or as agreed with the "
        f"Library.<br/><br/>"
        f"<b>Ship Digital Assets (Hard Drives) To:</b><br/>"
        f"{args.contact_name}<br/>"
        f"{DELIVERY_ADDRESS}",
        styles["body"],
    ))

    # ---- Appendix A: file metadata spreadsheet (alternate deliverables) ----
    if alt:
        story.append(HRFlowable(width="100%", thickness=0.5, color=CLR_RULE, spaceAfter=2))
        story.append(Paragraph("Appendix A. File Metadata Spreadsheet", styles["heading"]))
        story.append(Paragraph(
            "One row per delivered file, using these column names in this order as the "
            "first row. The Library reads the barcode, sequence number, side, and file "
            "role from the filename and takes item-level information from its inventory, "
            "so these do not need to be repeated.",
            styles["body"],
        ))
        tb, tbo = styles["table_body"], styles["table_bold"]
        rows = [[Paragraph("<b>Column</b>", tbo), Paragraph("<b>Use</b>", tbo),
                 Paragraph("<b>Contents</b>", tbo)]]
        rows += [[Paragraph(c, tb), Paragraph(u, tb), Paragraph(d, tb)]
                 for c, u, d in FILE_METADATA_COLUMNS]
        table = Table(rows, colWidths=[110, 60, 342], repeatRows=1)
        table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), CLR_BLUE_LIGHT),
            ("TEXTCOLOR", (0, 0), (-1, 0), CLR_HEADER_TXT),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("GRID", (0, 0), (-1, -1), 0.4, CLR_BORDER),
            ("TOPPADDING", (0, 0), (-1, -1), 4),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
            *[("BACKGROUND", (0, i), (-1, i), CLR_STRIPE) for i in range(2, len(rows), 2)],
        ]))
        story.append(table)

    # ---- Build PDF ---------------------------------------------------------
    doc.build(story, onFirstPage=add_header_footer, onLaterPages=add_header_footer)
    logging.info("SOW PDF generated: %s", output_filename)


# ---------------------------------------------------------------------------
# CLI Entry Point
# ---------------------------------------------------------------------------


def main() -> None:
    parser = argparse.ArgumentParser(
        description=(
            "Parse an NYPL inventory Excel file and generate a vendor "
            "Statement of Work (SOW) PDF."
        )
    )
    parser.add_argument(
        "-i", "--input", required=True, metavar="INPUT_XLSX",
        help="Path to the input Excel (.xlsx) file containing the 'Inventory Template' sheet.",
    )
    parser.add_argument(
        "-o", "--output", default="Digitization_Vendor_SOW.pdf", metavar="OUTPUT_PDF",
        help="Path for the generated output PDF (default: Digitization_Vendor_SOW.pdf).",
    )

    # Vendor & scope flags
    parser.add_argument(
        "--vendor", choices=list(VENDORS.keys()), default="BLW",
        help="Target vendor for the SOW.",
    )
    parser.add_argument("--ocr", action="store_true", help="Include OCR/text extraction services.")
    parser.add_argument("--vendor-shipping", action="store_true", help="Include secure vendor transit.")
    parser.add_argument("--vendor-packing", action="store_true", help="Include on-site vendor packing.")
    parser.add_argument(
        "--alternate-deliverables", action="store_true",
        help=(
            "For specialist vendors who cannot produce HTJ2K or JSON sidecars: require "
            "TIFF production files and a per-batch file metadata spreadsheet instead of "
            "JSON sidecars. BagIt packaging is still required."
        ),
    )

    # Contact info — no hardcoded personal defaults
    parser.add_argument(
        "--contact-name", required=True, metavar="NAME",
        help="Full name of the NYPL contact authoring the SOW.",
    )
    parser.add_argument(
        "--contact-email", required=True, metavar="EMAIL",
        help="Email address of the NYPL contact authoring the SOW.",
    )

    args = parser.parse_args()

    logging.info("Processing inventory: %s", args.input)
    try:
        sow_data = parse_inventory(args.input)
    except (FileNotFoundError, ValueError, RuntimeError) as exc:
        logging.error(str(exc))
        sys.exit(1)

    generate_sow_pdf(sow_data, args, args.output)


if __name__ == "__main__":
    main()
