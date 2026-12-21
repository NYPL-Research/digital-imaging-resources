#!/usr/bin/env python3
"""
NYPL Vendor Digital Imaging — Inventory Metadata Template Generator (v6, schema 1.3)
Generates a schema-compliant Excel workbook with:
  1. Instructions & Guidelines tab (Active on open, includes Division Code lookup table)
  2. Inventory Template tab (3-row header block, 100 pre-formatted data entry rows & drop-downs)
     v5 adds container-level digitization (archival boxes delivered as one bag with folder units):
     packaging_level, unit_type, unit_aspace_component_id, [INFO] formats_present, [INFO] digitize.
     v6 adds unit_identifier (the division's own number for a folder or item; schema 1.3).
     Column letters are computed from TEMPLATE_STRUCTURE, so instructions and drop-downs stay aligned.
  3. Hidden Schema Reference tab (Source data for dependent drop-down validation)
"""

import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.utils import get_column_letter
from openpyxl.workbook.defined_name import DefinedName

# Ordered columns: (header, REQUIRED/OPTIONAL, short description shown in row 6).
# Headers starting with "[INFO]" are planning fields that are never written to sidecars.
TEMPLATE_STRUCTURE = [
    ("barcode", "REQUIRED", "14-digit code"),
    ("item_title", "OPTIONAL", "plain text, no formatting"),
    ("project_code", "REQUIRED", "assigned by VDS team"),
    ("funding_source", "REQUIRED", "assigned by VDS team"),
    ("collection_id", "REQUIRED", "3-7 digit code, not classmark"),
    ("division_code", "REQUIRED", "choose from dropdown"),
    ("shelf_locator", "OPTIONAL", "also known as classmark"),
    ("bnumber", "OPTIONAL", "from catalog"),
    ("object_type", "REQUIRED", "choose from dropdown"),
    ("object_format", "REQUIRED", "choose from dropdown"),
    ("aspace_component_id", "OPTIONAL", "from finding aid"),
    ("physical_condition_notes", "OPTIONAL", "condition observed at selection"),
    ("packaging_level", "OPTIONAL", "blank = item; container for boxes"),
    ("unit_index", "OPTIONAL", "folder or unit number: 1, 2, 3..."),
    ("unit_type", "OPTIONAL", "choose from dropdown"),
    ("unit_title", "OPTIONAL", "folder title or unit title"),
    ("unit_identifier", "OPTIONAL", "division's own folder or item number"),
    ("unit_aspace_component_id", "OPTIONAL", "folder's finding-aid record"),
    ("[INFO] estimated_page_count", "OPTIONAL", "estimated images for this row"),
    ("[INFO] is_oversized", "OPTIONAL", "choose from dropdown"),
    ("[INFO] needs_cataloging", "OPTIONAL", "choose from dropdown"),
    ("[INFO] formats_present", "OPTIONAL", "all formats in this folder"),
    ("[INFO] digitize", "OPTIONAL", "blank = Yes; No = skip, return"),
]

PACKAGING_LEVELS = ["item", "container"]
UNIT_TYPES = ["folder", "envelope", "sleeve", "packet", "item", "intellectual unit", "other"]


def col_letter(name):
    """Spreadsheet column letter for a TEMPLATE_STRUCTURE header."""
    for idx, (col_name, _, _) in enumerate(TEMPLATE_STRUCTURE, 1):
        if col_name == name:
            return get_column_letter(idx)
    raise KeyError(name)


def col_index(name):
    return [c[0] for c in TEMPLATE_STRUCTURE].index(name) + 1


def generate_inventory_template(output_filename="NYPL_Vendor_Digital_Imaging_Inventory_Template.xlsx", inventory_data=None):
    wb = openpyxl.Workbook()
    L = col_letter  # short alias for instruction text

    # Setup sheets
    ws_inst = wb.active
    ws_inst.title = "Instructions & Guidelines"
    ws_template = wb.create_sheet(title="Inventory Template")
    ws_ref = wb.create_sheet(title="Schema Reference")

    # Enable gridlines on visible sheets
    ws_inst.views.sheetView[0].showGridLines = True
    ws_template.views.sheetView[0].showGridLines = True
    ws_ref.views.sheetView[0].showGridLines = True

    # ==============================================================================
    # --- 1. BUILD INSTRUCTIONS & GUIDELINES SHEET ---
    # ==============================================================================
    ws_inst.merge_cells("A1:G1")
    ws_inst["A1"] = "NYPL VENDOR DIGITAL IMAGING — INSTRUCTIONS & GUIDELINES"
    ws_inst["A1"].font = Font(name="Calibri", size=16, bold=True, color="FFFFFF")
    ws_inst["A1"].fill = PatternFill(start_color="1E293B", end_color="1E293B", fill_type="solid")
    ws_inst["A1"].alignment = Alignment(horizontal="center", vertical="center")
    ws_inst.row_dimensions[1].height = 40

    ws_inst.merge_cells("A2:G2")
    ws_inst["A2"] = "Best Practices, Requirements, and Schema Guidelines for Completing Digitization Inventories"
    ws_inst["A2"].font = Font(name="Calibri", size=11, italic=True, color="FFFFFF")
    ws_inst["A2"].fill = PatternFill(start_color="334155", end_color="334155", fill_type="solid")
    ws_inst["A2"].alignment = Alignment(horizontal="center", vertical="center")
    ws_inst.row_dimensions[2].height = 24

    ws_inst.row_dimensions[3].height = 14 # Spacer

    def add_inst_section(ws, start_row, title, items, header_fill="0F766E", row_height=30):
        """Helper to build formatted guideline sections."""
        ws.merge_cells(start_row=start_row, start_column=1, end_row=start_row, end_column=7)
        c_head = ws.cell(row=start_row, column=1, value=title)
        c_head.font = Font(name="Calibri", size=12, bold=True, color="FFFFFF")
        c_head.fill = PatternFill(start_color=header_fill, end_color=header_fill, fill_type="solid")
        c_head.alignment = Alignment(horizontal="left", vertical="center", indent=1)
        ws.row_dimensions[start_row].height = 28
        
        current_row = start_row + 1
        for label, desc in items:
            ws.row_dimensions[current_row].height = row_height
            
            # Label cell (Col A)
            c_lbl = ws.cell(row=current_row, column=1, value=label)
            c_lbl.font = Font(name="Calibri", size=10, bold=True, color="1E293B")
            c_lbl.fill = PatternFill(start_color="F8FAFC" if current_row%2==0 else "FFFFFF", end_color="F8FAFC" if current_row%2==0 else "FFFFFF", fill_type="solid")
            c_lbl.alignment = Alignment(horizontal="left", vertical="top" if row_height >= 30 else "center", wrap_text=True)
            c_lbl.border = Border(left=Side(style='medium', color='CBD5E1'), top=Side(style='thin', color='E2E8F0'), bottom=Side(style='thin', color='E2E8F0'), right=Side(style='thin', color='E2E8F0'))
            
            # Description cells merged (Col B to G)
            ws.merge_cells(start_row=current_row, start_column=2, end_row=current_row, end_column=7)
            c_desc = ws.cell(row=current_row, column=2, value=desc)
            c_desc.font = Font(name="Calibri", size=10, color="334155")
            c_desc.fill = PatternFill(start_color="F8FAFC" if current_row%2==0 else "FFFFFF", end_color="F8FAFC" if current_row%2==0 else "FFFFFF", fill_type="solid")
            c_desc.alignment = Alignment(horizontal="left", vertical="top" if row_height >= 30 else "center", wrap_text=True)
            
            for col_i in range(2, 8):
                c_temp = ws.cell(row=current_row, column=col_i)
                right_side = Side(style='medium', color='CBD5E1') if col_i == 7 else Side(style='thin', color='E2E8F0')
                c_temp.border = Border(top=Side(style='thin', color='E2E8F0'), bottom=Side(style='thin', color='E2E8F0'), right=right_side)
                
            current_row += 1
        
        ws.row_dimensions[current_row].height = 14 # Bottom spacer
        return current_row + 1

    # Section 1: Scoping & Purpose
    sec1_items = [
        ("Purpose & Vendor Estimates", "This inventory directly informs vendor scoping, equipment preparation, and cost estimates. It is vital that this spreadsheet be filled out as completely and accurately as possible."),
        ("Completeness vs. Mandatory Fields", "Not every field is strictly required! Notice rows 5 and 6 of the template indicate REQUIRED vs OPTIONAL status and provide field descriptions. If optional metadata exists in your records, please include it!"),
        ("Internal Tracking Fields", f"You do NOT need to fill out 'project_code' (Col {L('project_code')}) or 'funding_source' (Col {L('funding_source')}) if they are unassigned. The Vendor Digitization Services team will verify/complete internal tracking codes before submitting the inventory to a vendor.")
    ]
    r = add_inst_section(ws_inst, 4, "1. GENERAL PURPOSE & SCOPING GUIDELINES", sec1_items, "0F766E")

    # Section 2: Granularity & Barcodes (Amber Header for Critical Rules)
    sec2_items = [
        ("One Row per Physical Item", "Each barcoded physical item being digitized (e.g., each bound volume, reel, or individually barcoded photograph) gets its own row. If multiple physical items belong to a single catalog record ('bnumber') or finding aid component, create separate rows for each physical item and repeat the 'bnumber' or 'shelf_locator' across those rows."),
        ("Archival Boxes (One Row per Folder)", f"When a whole archival box is digitized under the BOX barcode (folders are not barcoded), set 'packaging_level' (Col {L('packaging_level')}) to 'container' and create ONE ROW PER FOLDER in physical box order: repeat the box barcode, number folders 1, 2, 3... in 'unit_index' (Col {L('unit_index')}), choose 'folder' (or envelope, sleeve, etc.) in 'unit_type' (Col {L('unit_type')}), enter the folder title in 'unit_title' (Col {L('unit_title')}), and the finding-aid folder number in 'unit_identifier' (Col {L('unit_identifier')}). Each folder is delivered as its own u### directory inside the box's single digital package."),
        ("Numbered Items in a Box", f"For boxes of individually numbered but unbarcoded items, such as glass plate or film negatives in sleeves, use the same pattern: one row per item in physical box order, 'item' (or 'sleeve') in 'unit_type', and the division's number for the item (e.g., a job and negative number) in 'unit_identifier' (Col {L('unit_identifier')}). The identifier links the images to the item's description; it may repeat or be blank and is never used in filenames."),
        ("Mixed-Format Folders", f"For a folder holding several formats (e.g., contact sheets, 35mm negative strips, programs), choose the main format in 'object_type' / 'object_format' and list everything in the folder in '[INFO] formats_present' (Col {L('[INFO] formats_present')}), e.g. 'contact sheets; 35mm b&w negative strips; programs'. Vendors use this for pricing and equipment routing."),
        ("Folders Not to Digitize", f"List every folder in the box, even empty, restricted, or too-fragile folders, so the box can be checked on return. Mark those rows 'No' in '[INFO] digitize' (Col {L('[INFO] digitize')}) and explain in 'physical_condition_notes'."),
        ("Multi-Work Bound Volumes and Reels", "If a single volume or reel contains several distinct works, create one row per work, repeat the barcode, number the works in 'unit_index', choose 'intellectual unit' in 'unit_type', and give each a 'unit_title'. Leave 'packaging_level' blank (item). All works are delivered in one digital package for the barcode."),
        ("Mandatory Barcodes", f"Every item or box scheduled for digitization requires a valid 14-digit barcode ('barcode' - Col {L('barcode')}) or the project cannot be initiated! Folders inside a container-level box do not need barcodes. If you require assistance with barcoding, please contact the Vendor Digitization Services team.")
    ]
    r = add_inst_section(ws_inst, r, "2. ITEM-LEVEL GRANULARITY & BARCODE REQUIREMENTS (CRITICAL)", sec2_items, "B45309")

    # Section 3: Dropdown consistency
    sec3_items = [
        ("Use Drop-Down Menus", f"To ensure data consistency and schema compliance, always use the built-in drop-down menus for 'division_code' (Col {L('division_code')}), 'object_type' (Col {L('object_type')}), 'object_format' (Col {L('object_format')}), 'packaging_level' (Col {L('packaging_level')}), and 'unit_type' (Col {L('unit_type')}). Do not type manual overrides."),
        ("Curatorial Identifier Order", f"Notice that 'division_code' (Col {L('division_code')}), 'shelf_locator' (Col {L('shelf_locator')}), and 'bnumber' (Col {L('bnumber')}) are grouped logically together so you can log your core curatorial and catalog citations in sequence."),
        ("Dependent Format Filtering", f"Notice that the options in the 'object_format' drop-down (Col {L('object_format')}) automatically filter to match the top-level 'object_type' you select in Column {L('object_type')} (e.g., selecting 'microform' will only display microform formats).")
    ]
    r = add_inst_section(ws_inst, r, "3. SCHEMA VALIDATION & DROP-DOWN CONSISTENCY", sec3_items, "0F766E")

    # Section 4: [INFO] Gold Headers
    sec4_items = [
        ("Why They Are Yellow", "The '[INFO]' columns (Cols " + ", ".join(get_column_letter(i) for i, c in enumerate(TEMPLATE_STRUCTURE, 1) if c[0].startswith("[INFO]")) + ") are highlighted with a distinct yellow/gold header to differentiate them from archival metadata."),
        ("Purpose of [INFO] Fields", "This data is NOT retained in final archival digital packages or sidecars. However, it is essential for vendor cost estimates, sizing timelines, capture equipment allocation, and return checks—so please fill out these fields whenever possible! Use the 'needs_cataloging' dropdown (Yes/No) to flag items requiring metadata enhancement, and '[INFO] digitize' = No for folders the vendor must skip.")
    ]
    r = add_inst_section(ws_inst, r, "4. VENDOR ESTIMATE [INFO] FIELDS (YELLOW HIGHLIGHTS)", sec4_items, "D97706")

    # Section 5: Curatorial Division Codes
    div_items = [
        ("THE", "Billy Rose Theatre Division"),
        ("DAN", "Jerome Robbins Dance Division"),
        ("MUS", "Music Division"),
        ("RHA", "Rodgers and Hammerstein Archives of Recorded Sound"),
        ("TOFT", "Theatre on Film and Tape Archive"),
        ("BRG", "Berg Collection"),
        ("JWS", "Dorot Jewish Division"),
        ("GRD", "General Research Division"),
        ("ARN", "George Arents Collection"),
        ("MSS", "Manuscripts and Archives Division"),
        ("MAP", "Map Division"),
        ("LHG", "Milstein Division"),
        ("NYPLA", "NYPL Archives"),
        ("CPS", "Pforzheimer Collection"),
        ("RBK", "Rare Book Division"),
        ("ART", "Wallach Division: Art & Architecture Collection"),
        ("PHG", "Wallach Division: Photography Collection"),
        ("MMPC", "Wallach Division: Picture Collection"),
        ("PRN", "Wallach Division: Print Collection"),
        ("SPN", "Wallach Division: Spencer Collection"),
        ("SCF", "Schomburg Art and Artifacts Division"),
        ("SCR", "Schomburg Jean Blackwell Hutson Research and Reference Division"),
        ("SCM", "Schomburg Manuscripts, Archives and Rare Books Division"),
        ("SCL", "Schomburg Moving Image and Recorded Sound Division"),
        ("SCG", "Schomburg Photographs and Prints Division")
    ]
    r = add_inst_section(ws_inst, r, f"5. CURATORIAL DIVISION CODES (COLUMN {L('division_code')} DROPDOWN REFERENCE)", div_items, "1E40AF", row_height=22)

    # Auto-fit Instructions column widths
    ws_inst.column_dimensions["A"].width = 28
    for c_idx in range(2, 8):
        ws_inst.column_dimensions[get_column_letter(c_idx)].width = 16

    # ==============================================================================
    # --- 2. BUILD SCHEMA REFERENCE SHEET (HIDDEN ARCHITECTURE) ---
    # ==============================================================================
    ws_ref.merge_cells("A1:J1")
    ws_ref["A1"] = "NYPL Digitized Image Schema — Dependent Dropdown Source Data"
    ws_ref["A1"].font = Font(name="Calibri", size=14, bold=True, color="FFFFFF")
    ws_ref["A1"].fill = PatternFill(start_color="1E293B", end_color="1E293B", fill_type="solid")
    ws_ref["A1"].alignment = Alignment(horizontal="center", vertical="center")
    ws_ref.row_dimensions[1].height = 35

    ref_headers = [
        "Object Types", 
        "reflective textual and graphic", 
        "reflective photographic", 
        "transmissive photographic", 
        "glass substrate", 
        "microform",
        "Oversized / Boolean Flags",
        "Division Codes",
        "Packaging Levels",
        "Unit Types"
    ]

    ws_ref.row_dimensions[3].height = 24
    for col_idx, header in enumerate(ref_headers, 1):
        c = ws_ref.cell(row=3, column=col_idx, value=header)
        c.font = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
        c.fill = PatternFill(start_color="0F766E", end_color="0F766E", fill_type="solid")
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        c.border = Border(left=Side(style='thin', color='CBD5E1'), right=Side(style='thin', color='CBD5E1'), top=Side(style='medium', color='1E293B'), bottom=Side(style='medium', color='1E293B'))

    object_types = [
        "reflective textual and graphic",
        "reflective photographic",
        "transmissive photographic",
        "glass substrate",
        "microform"
    ]

    formats_dict = {
        "reflective textual and graphic": ["bound volume", "loose paper"],
        "reflective photographic": ["photographic print"],
        "transmissive photographic": ["black-and-white negative", "color negative", "color transparency", "mounted slide"],
        "glass substrate": ["glass plate negative", "lantern slide"],
        "microform": ["16mm roll microfilm", "35mm roll microfilm", "microfiche", "aperture card"]
    }

    boolean_flags = ["Yes", "No"]
    division_codes = [code for code, name in div_items]

    # Write Object Types
    for idx, val in enumerate(object_types, start=4):
        c = ws_ref.cell(row=idx, column=1, value=val)
        c.font = Font(name="Calibri", size=10, bold=True, color="1E293B")
        c.fill = PatternFill(start_color="EFF6FF", end_color="EFF6FF", fill_type="solid")

    # Write Formats mapped to their respective columns
    col_map = {
        "reflective textual and graphic": 2,
        "reflective photographic": 3,
        "transmissive photographic": 4,
        "glass substrate": 5,
        "microform": 6
    }

    for obj_type, formats in formats_dict.items():
        col_num = col_map[obj_type]
        for idx, fmt in enumerate(formats, start=4):
            c = ws_ref.cell(row=idx, column=col_num, value=fmt)
            c.font = Font(name="Calibri", size=10, color="334155")

    # Write Boolean Flags (Col 7)
    for idx, flag in enumerate(boolean_flags, start=4):
        c = ws_ref.cell(row=idx, column=7, value=flag)
        c.font = Font(name="Calibri", size=10, bold=True, color="1E293B")
        c.alignment = Alignment(horizontal="center")

    # Write Division Codes (Col 8)
    for idx, code in enumerate(division_codes, start=4):
        c = ws_ref.cell(row=idx, column=8, value=code)
        c.font = Font(name="Calibri", size=10, bold=True, color="1E293B")
        c.alignment = Alignment(horizontal="center")

    # Write Packaging Levels (Col 9) and Unit Types (Col 10)
    for col_num, values in ((9, PACKAGING_LEVELS), (10, UNIT_TYPES)):
        for idx, val in enumerate(values, start=4):
            c = ws_ref.cell(row=idx, column=col_num, value=val)
            c.font = Font(name="Calibri", size=10, bold=True, color="1E293B")
            c.alignment = Alignment(horizontal="center")

    # Define Workbook-Level Named Ranges for INDIRECT lookup formulas and dropdowns
    wb.defined_names.add(DefinedName("object_type_list", attr_text="'Schema Reference'!$A$4:$A$8"))
    wb.defined_names.add(DefinedName("reflective_textual_and_graphic", attr_text="'Schema Reference'!$B$4:$B$5"))
    wb.defined_names.add(DefinedName("reflective_photographic", attr_text="'Schema Reference'!$C$4:$C$4"))
    wb.defined_names.add(DefinedName("transmissive_photographic", attr_text="'Schema Reference'!$D$4:$D$7"))
    wb.defined_names.add(DefinedName("glass_substrate", attr_text="'Schema Reference'!$E$4:$E$5"))
    wb.defined_names.add(DefinedName("microform", attr_text="'Schema Reference'!$F$4:$F$7"))
    wb.defined_names.add(DefinedName("boolean_list", attr_text="'Schema Reference'!$G$4:$G$5"))
    wb.defined_names.add(DefinedName("division_code_list", attr_text=f"'Schema Reference'!$H$4:$H${3+len(division_codes)}"))
    wb.defined_names.add(DefinedName("packaging_level_list", attr_text=f"'Schema Reference'!$I$4:$I${3+len(PACKAGING_LEVELS)}"))
    wb.defined_names.add(DefinedName("unit_type_list", attr_text=f"'Schema Reference'!$J$4:$J${3+len(UNIT_TYPES)}"))

    # Auto-fit columns in Schema Reference
    for col in ws_ref.columns:
        max_len = max(len(str(cell.value or '')) for cell in col)
        ref_letter = get_column_letter(col[0].column)
        ws_ref.column_dimensions[ref_letter].width = max(max_len + 4, 15)

    # Hide reference sheet from standard users
    ws_ref.sheet_state = 'hidden'

    # ==============================================================================
    # --- 3. BUILD INVENTORY TEMPLATE SHEET ---
    # ==============================================================================
    template_structure = TEMPLATE_STRUCTURE
    last_col = get_column_letter(len(template_structure))
    info_cols = [i for i, c in enumerate(template_structure, 1) if c[0].startswith("[INFO]")]
    left_aligned_cols = [col_index(n) for n in ("item_title", "physical_condition_notes", "unit_title", "[INFO] formats_present")]

    # Title Block
    ws_template.merge_cells(f"A1:{last_col}1")
    ws_template["A1"] = "NYPL DIGITAL IMAGING INVENTORY — SCHEMA 1.3"
    ws_template["A1"].font = Font(name="Calibri", size=16, bold=True, color="FFFFFF")
    ws_template["A1"].fill = PatternFill(start_color="1E293B", end_color="1E293B", fill_type="solid")
    ws_template["A1"].alignment = Alignment(horizontal="center", vertical="center")
    ws_template.row_dimensions[1].height = 40

    ws_template.merge_cells(f"A2:{last_col}2")
    ws_template["A2"] = "Standardized Sidecar Metadata Ingestion Sheet | Compliant with Digitized Image Schema v1.3"
    ws_template["A2"].font = Font(name="Calibri", size=11, italic=True, color="FFFFFF")
    ws_template["A2"].fill = PatternFill(start_color="334155", end_color="334155", fill_type="solid")
    ws_template["A2"].alignment = Alignment(horizontal="center", vertical="center")
    ws_template.row_dimensions[2].height = 24

    ws_template.row_dimensions[3].height = 10 # Spacer

    # Write 3-Row Header Block (Row 4: Name, Row 5: Required/Optional, Row 6: Description)
    ws_template.row_dimensions[4].height = 26
    ws_template.row_dimensions[5].height = 20
    ws_template.row_dimensions[6].height = 24

    for col_idx, (col_name, req_status, col_desc) in enumerate(template_structure, 1):
        c_head = ws_template.cell(row=4, column=col_idx, value=col_name)
        c_req  = ws_template.cell(row=5, column=col_idx, value=req_status)
        c_desc_cell = ws_template.cell(row=6, column=col_idx, value=col_desc)
        
        # Color coding for Header Names (Row 4)
        if col_idx in info_cols: # [INFO] columns
            c_head.fill = PatternFill(start_color="D97706", end_color="D97706", fill_type="solid") # Warm Amber Gold
            c_head.font = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
            c_req.fill = PatternFill(start_color="B45309", end_color="B45309", fill_type="solid")  # Lighter/dark amber
            c_req.font = Font(name="Calibri", size=9.5, bold=True, color="FFFFFF")
            c_desc_cell.fill = PatternFill(start_color="FEF3C7", end_color="FEF3C7", fill_type="solid") # Light amber tint
            c_desc_cell.font = Font(name="Calibri", size=9, italic=True, color="78350F")
        else:
            c_head.fill = PatternFill(start_color="0F766E", end_color="0F766E", fill_type="solid") # Deep Teal
            c_head.font = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
            c_req.fill = PatternFill(start_color="0D9488", end_color="0D9488", fill_type="solid")  # Lighter Teal
            c_req.font = Font(name="Calibri", size=9.5, bold=True, color="FFFFFF")
            c_desc_cell.fill = PatternFill(start_color="CCFBF1", end_color="CCFBF1", fill_type="solid") # Light teal tint
            c_desc_cell.font = Font(name="Calibri", size=9, italic=True, color="134E4A")
            
        c_head.alignment = Alignment(horizontal="center" if col_idx not in left_aligned_cols else "left", vertical="center", wrap_text=True)
        c_req.alignment = Alignment(horizontal="center", vertical="center")
        c_desc_cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        
        # Borders around the header block
        c_head.border = Border(left=Side(style='thin', color='CBD5E1'), right=Side(style='thin', color='CBD5E1'), top=Side(style='medium', color='1E293B'), bottom=Side(style='thin', color='E2E8F0'))
        c_req.border  = Border(left=Side(style='thin', color='CBD5E1'), right=Side(style='thin', color='CBD5E1'), top=Side(style='thin', color='E2E8F0'), bottom=Side(style='thin', color='E2E8F0'))
        c_desc_cell.border = Border(left=Side(style='thin', color='CBD5E1'), right=Side(style='thin', color='CBD5E1'), top=Side(style='thin', color='E2E8F0'), bottom=Side(style='medium', color='1E293B'))

    # Write styled rows for data entry (Rows 7 onwards)
    num_rows = max(len(inventory_data), 100) if inventory_data else 100
    end_row = 7 + num_rows - 1

    for row_idx in range(7, end_row + 1):
        ws_template.row_dimensions[row_idx].height = 22
        fill_color = "FFFFFF" if row_idx % 2 != 0 else "F8FAFC"
        
        row_data = inventory_data[row_idx - 7] if inventory_data and (row_idx - 7) < len(inventory_data) else {}
        
        for col_idx, (col_name, req_status, col_desc) in enumerate(template_structure, 1):
            c = ws_template.cell(row=row_idx, column=col_idx)
            c.font = Font(name="Calibri", size=10, color="1E293B")
            
            val = row_data.get(col_name, "")
            if col_name in ('[INFO] estimated_page_count', 'unit_index') and str(val).isdigit():
                c.value = int(val)
            elif val != "":
                c.value = str(val)
            
            # Apply subtle warm tint to [INFO] data rows; neutral grey/white striping for standard columns
            if col_idx in info_cols:
                c.fill = PatternFill(start_color="FFFBEB" if row_idx % 2 != 0 else "FEF3C7", end_color="FFFBEB" if row_idx % 2 != 0 else "FEF3C7", fill_type="solid")
            else:
                c.fill = PatternFill(start_color=fill_color, end_color=fill_color, fill_type="solid")
                
            c.border = Border(left=Side(style='thin', color='E2E8F0'), right=Side(style='thin', color='E2E8F0'), top=Side(style='thin', color='E2E8F0'), bottom=Side(style='thin', color='E2E8F0'))
            
            if col_idx not in left_aligned_cols:
                c.alignment = Alignment(horizontal="center", vertical="center")
            else:
                c.alignment = Alignment(horizontal="left", vertical="center")

    # --- ADD DATA VALIDATION DROPDOWNS ---
    # 1. Division Code Dropdown (Col F)
    dv_div = DataValidation(type="list", formula1="division_code_list", allow_blank=True)
    dv_div.error = "Please select a valid division_code from the dropdown list."
    dv_div.errorTitle = "Invalid Division Code"
    dv_div.prompt = "Select a division code."
    dv_div.promptTitle = "Curatorial Division"

    # 2. Primary Dropdown: object_type (Col I)
    dv_type = DataValidation(type="list", formula1="object_type_list", allow_blank=True)
    dv_type.error = "Please select a valid object_type from the schema dropdown list."
    dv_type.errorTitle = "Invalid Object Type"
    dv_type.prompt = "Select an object_type from the list."
    dv_type.promptTitle = "Schema: object_type"

    # 3. Dependent Dropdown: object_format -> Dynamically maps spaces/hyphens to underscores
    type_col = col_letter("object_type")
    dv_format = DataValidation(type="list", formula1=f'INDIRECT(SUBSTITUTE(SUBSTITUTE(${type_col}7, " ", "_"), "-", "_"))', allow_blank=True)
    dv_format.error = "Please select a valid object_format matching the chosen object_type."
    dv_format.errorTitle = "Invalid Dependent Format"
    dv_format.prompt = "Select a format valid for the selected object_type."
    dv_format.promptTitle = "Dependent Schema Format"

    # 4. Boolean Flags for [INFO] columns (is_oversized, needs_cataloging, digitize)
    dv_bool = DataValidation(type="list", formula1="boolean_list", allow_blank=True)
    dv_bool.error = "Please select Yes or No."
    dv_bool.errorTitle = "Invalid Flag"

    # 5. packaging_level and unit_type dropdowns
    dv_pack = DataValidation(type="list", formula1="packaging_level_list", allow_blank=True)
    dv_pack.error = "Choose item or container (blank means item)."
    dv_pack.errorTitle = "Invalid Packaging Level"
    dv_pack.prompt = "Blank = item. Choose 'container' when a whole box is digitized under the box barcode, one row per folder."
    dv_pack.promptTitle = "Packaging level"
    dv_unit = DataValidation(type="list", formula1="unit_type_list", allow_blank=True)
    dv_unit.error = "Please select a unit type from the dropdown list."
    dv_unit.errorTitle = "Invalid Unit Type"
    dv_unit.prompt = "Folder, envelope, sleeve, packet or item for boxes; 'intellectual unit' for works on one reel or volume."
    dv_unit.promptTitle = "Unit type"

    ws_template.add_data_validation(dv_div)
    ws_template.add_data_validation(dv_pack)
    ws_template.add_data_validation(dv_unit)
    ws_template.add_data_validation(dv_type)
    ws_template.add_data_validation(dv_format)
    ws_template.add_data_validation(dv_bool)

    def col_range(name):
        letter = col_letter(name)
        return f"{letter}7:{letter}{end_row}"

    dv_div.add(col_range("division_code"))
    dv_type.add(col_range("object_type"))
    dv_format.add(col_range("object_format"))
    dv_pack.add(col_range("packaging_level"))
    dv_unit.add(col_range("unit_type"))
    for flag_col in ("[INFO] is_oversized", "[INFO] needs_cataloging", "[INFO] digitize"):
        dv_bool.add(col_range(flag_col))

    # Freeze Panes below the 3-row header block (so headers, required status, and description stay visible)
    ws_template.freeze_panes = "A7"

    # Auto-fit columns
    for col_idx, (col_name, req_status, col_desc) in enumerate(template_structure, 1):
        width_letter = get_column_letter(col_idx)
        max_width = max(len(col_name), len(col_desc)) + 4
        ws_template.column_dimensions[width_letter].width = max(max_width, 16)

    wb.save(output_filename)
    print(f"Successfully generated: {output_filename}")

if __name__ == "__main__":
    generate_inventory_template()