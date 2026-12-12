---
title: "How It All Fits Together"
linkTitle: "Start Here: How It Fits Together"
weight: 5
toc_hide: false
description: "A short, plain-language guide to how barcodes, the inventory, capture specifications, file naming, packaging, and JSON sidecars connect in a vendor digitization project."
---

Vendor digitization is described across five detailed pages. Each one answers a different question, but they all describe **one workflow**: a physical object gets an identifier, is described on an inventory, is captured, named, and packaged by the vendor, and comes back with a small metadata file for every image. This page walks through that workflow once, in order, and points to the page that holds the details for each step.

You do not need to read the detailed pages end to end. Read this page, then use the links when you need a specific rule.

<div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:.6rem;margin:1.5rem 0;">
  <div style="border:1px solid currentColor;border-radius:.4rem;padding:.75rem;"><strong>1. Barcode</strong><br><small>Decide what the barcode identifies: an item, or a whole box.</small></div>
  <div style="border:1px solid currentColor;border-radius:.4rem;padding:.75rem;"><strong>2. Inventory</strong><br><small>One row per item, or one row per folder in a box.</small></div>
  <div style="border:1px solid currentColor;border-radius:.4rem;padding:.75rem;"><strong>3. Capture</strong><br><small>Vendor images each format to its specification, with calibration targets.</small></div>
  <div style="border:1px solid currentColor;border-radius:.4rem;padding:.75rem;"><strong>4. Name &amp; package</strong><br><small>One bag per barcode; folders become <code>u###</code> directories.</small></div>
  <div style="border:1px solid currentColor;border-radius:.4rem;padding:.75rem;"><strong>5. Sidecars</strong><br><small>One JSON file per image, checked against the schema.</small></div>
  <div style="border:1px solid currentColor;border-radius:.4rem;padding:.75rem;"><strong>6. Deliver &amp; check</strong><br><small>Library validates, reviews, and accepts or requests rework.</small></div>
</div>

## 1. Decide what the barcode identifies

Every digital package starts from one Library barcode. The first decision is what that barcode stands for:

- **An item.** A bound volume, a microfilm reel, a single photograph, a map. One barcode, one package.
- **A whole archival box.** For boxes of folders, the **box barcode** is used for the entire box. Folders are *not* barcoded; each folder becomes a numbered **unit** inside the box's package. This is called **container-level digitization**, and it is the default for archival boxes.

Folders receive their own barcodes only in specific situations, such as different access restrictions or separate storage.

**Details:** [Barcode Recommendations]({{< relref "barcode-assignment-recommendations" >}}): the decision steps (Section 5), material-by-material table (Section 6), and archival boxes (Sections 7.2, 7.7, and 7.8).

## 2. Describe it on the inventory

The Library sends the vendor an inventory spreadsheet built from the [template](/digital-imaging-resources/templates/NYPL_Vendor_Digital_Imaging_Inventory_Template.xlsx). It is the vendor's source for every identifier that ends up in the delivered files.

- **Items:** one row per barcode.
- **Archival boxes:** one row **per folder**, repeating the box barcode, with `packaging_level` set to `container` and the folders numbered `1, 2, 3…` in `unit_index`, in physical order. List *every* folder, even ones not to be digitized (mark those `No` in `[INFO] digitize`), so the whole box can be checked when it comes back.
- **Yellow `[INFO]` columns** (page counts, formats present, and so on) help the vendor price and plan the work. They never appear in the delivered files.

**Details:** [Inventory Spreadsheet]({{< relref "inventory_spreadsheet_spec" >}}): column-by-column rules (Section 3) and a worked box example (Section 5.3).

## 3. Capture each object to its specification

Each format has its own technical specification: resolution, bit depth, color, and which files to deliver. A single folder can mix formats (letters, contact sheets, negative strips); each image simply follows the rules for what it shows.

- **Two files per capture:** a **preservation** file (`pres`, TIFF) that records the object as captured, and a **production** file (`prod`): lossless **HTJ2K** (`.jph`) is preferred, encoded to the Library's required profile, with lossless TIFF accepted while systems are tested that is cropped and adjusted for use; for negatives, the production file is the inverted positive.
- **No access JPEGs are delivered.** The Library makes access images, thumbnails, and QC previews from the production files when needed.
- **Calibration targets** are photographed **separately**, per session, per batch for each material type, and whenever the setup changes, never inside the collection images. They are delivered in their own batch-level package with a log.

**Details:** [Digital Asset Specifications]({{< relref "digital_asset_specifications" >}}): formats (Sections 3–6), the HTJ2K profile (Section 2.6), and targets (Sections 2.5 and 7.6). General handling and quality expectations are in [Scope of Services]({{< relref "scope_of_services" >}}).

## 4. Name and package the files

Every barcode is delivered as **one BagIt bag** named by the barcode. Inside a box's bag, each folder is a unit directory: `data/u001/`, `data/u002/`, and so on.

Every file follows one naming rule:

```text
[barcode]_[number]_[side]_[role].[extension]
```

- **Number:** five digits, always present. For pages and film frames, the capture sequence across the whole item or box. For flat objects such as prints and loose sheets, one number per object.
- **Side:** `r` or `v`, only when the image shows one side of a flat object. The front and back of a print share its number.
- **Role:** `pres` (preservation), `prod` (production), or `ocr` (text).

```text
33433123456789_00001_r_pres.tif    ← a single print, front
33433123456789_00001_v_pres.tif    ← the same print, back
33433222333444_00141_pres.tif      ← frame 141 in a box (raw negative)
33433222333444_00141_prod.jph      ← the same frame, inverted positive
```

Folder numbers never appear in filenames; they live in the directory and the sidecar. Numbers run continuously through a whole box, so sorting the files by name puts them back in physical order.

**Details:** [Digital Asset Specifications]({{< relref "digital_asset_specifications" >}}), Section 7 (naming, examples, and directory layouts).

## 5. Describe each file in a JSON sidecar

Every delivered file has a matching `.json` file with the same name. The sidecar brings together two kinds of information:

| From the Library's inventory | Added by the vendor during capture |
|---|---|
| Barcode, division, titles, identifiers | Filename and file role |
| Box or item packaging level | Number and side |
| Folder number, type, title, ArchivesSpace ID | The format shown in this image |
| | Capture device, software, operator |
| | The calibration target image used |

The Library publishes a JSON Schema that checks every sidecar's structure and rules automatically, including the filename pattern and the agreement between the filename and the sidecar. Vendors run it before delivery.

**Details:** [JSON Sidecar Schema]({{< relref "json_schema_sidecar" >}}): field-by-field rules (Sections 2–3) and how to run the validation (Section 4). Sample sidecars: [photograph](/digital-imaging-resources/templates/sample_photograph_sidecar.json), [negative in a box](/digital-imaging-resources/templates/sample_archival_box_negative_sidecar.json), [contact sheet in a box](/digital-imaging-resources/templates/sample_archival_box_contact_sheet_sidecar.json), [microfilm reel with several works](/digital-imaging-resources/templates/sample_split_microfilm_sidecar.json).

## 6. Deliver and check

A delivery contains one bag per barcode plus one calibration-target bag for the batch. When it arrives, the Library:

1. validates every sidecar against the schema and checks the files against the bags' checksums;
2. compares the delivery with the inventory: expected barcodes and folders present, folder numbers matching their directories, folders marked not to digitize left out, and every image linked to a delivered target;
3. reviews the images visually; and
4. accepts the batch, or returns specific problems to the vendor for rework.

**Details:** quality control and acceptance are in [Digital Asset Specifications]({{< relref "digital_asset_specifications" >}}), Section 9, and [Scope of Services]({{< relref "scope_of_services" >}}).

## Follow one box from shelf to delivery

**Box 12** of a theater collection holds three folders: letters, programs, and a folder of contact sheets with 35mm negatives. Folder 4 is restricted.

1. **Barcode:** the box already has barcode `33433222333444`. The folders get none.
2. **Inventory:** four rows, all with barcode `33433222333444` and `packaging_level` = `container`, numbered `1` to `4`. Folder 4 is marked `[INFO] digitize` = `No`.
3. **Capture:** letters and programs at a copy stand; the contact sheets front and back; each negative frame at a film station (two files each). Targets are shot for each setup.
4. **Package:**

    ```text
    33433222333444/data/
    ├── u001/   letters          33433222333444_00001_r_pres.tif …
    ├── u002/   programs         …
    └── u003/   photos           33433222333444_00127_r_pres.tif  (contact sheet, front)
                                 33433222333444_00127_v_pres.tif  (contact sheet, back)
                                 33433222333444_00141_pres.tif    (negative frame)
    ```

    There is no `u004`, because folder 4 was not digitized.
5. **Sidecars:** each file's sidecar records the box barcode, `packagingLevel: "container"`, its folder (`unitIndex: 3`, `unitTitle`, …), its number and side, the format it shows, and the name of its target image.
6. **Check:** the Library confirms that folders 1–3 arrived, folder 4 did not, every file validates, and every target is in the batch's target bag.

## The rules on one page

1. A barcode identifies an item, or a whole archival box. Folders inside a box are not barcoded.
2. The inventory has one row per item, or one row per folder for a box, in physical order, including folders not to digitize.
3. Each image follows the specification for the format it shows.
4. Each capture produces a preservation file (`pres`, TIFF) and a production file (`prod`, lossless HTJ2K `.jph`). Access JPEGs are not delivered.
5. Calibration targets are separate images, delivered in one target bag per batch.
6. One bag per barcode; a box's folders are `u###` directories inside it.
7. Filenames are `[barcode]_[number]_[side]_[role]`; side (`r`/`v`) only for one side of a flat object.
8. Numbers follow physical order and never restart within an item or box.
9. Every file has a matching JSON sidecar that validates against the published schema.
10. The vendor never creates barcodes, renumbers folders, or reorders material; discrepancies are reported to the Library.

## Which page answers which question?

| Question | Page |
|---|---|
| What gets a barcode? Box or folder? Where does the label go? | [Barcode Recommendations]({{< relref "barcode-assignment-recommendations" >}}) |
| How do I fill in the inventory for an item or a box? | [Inventory Spreadsheet]({{< relref "inventory_spreadsheet_spec" >}}) |
| What resolution, bit depth, and files for this format? How are targets handled? | [Digital Asset Specifications]({{< relref "digital_asset_specifications" >}}) |
| How must files be named and packaged? | [Digital Asset Specifications]({{< relref "digital_asset_specifications" >}}), Section 7 |
| What goes in a sidecar, and how is it validated? | [JSON Sidecar Schema]({{< relref "json_schema_sidecar" >}}) |
| What are the vendor's general obligations for handling, transport, and QC? | [Scope of Services]({{< relref "scope_of_services" >}}) |

## Key terms

- **Item:** a physical object delivered under its own barcode (a volume, reel, print, map).
- **Container-level box:** an archival box delivered as one package under the box barcode.
- **Unit:** a numbered part of one package: a folder in a box, or a separate work on one reel or volume. Delivered as `data/u001/`, `data/u002/`, ….
- **Number:** the five-digit number in every filename: a page or frame position, or a flat object's number.
- **Side:** `r` (recto, front) or `v` (verso, back) for one side of a flat object.
- **Sidecar:** the JSON file delivered alongside every image.
- **Target bag:** the per-batch package of calibration target images and their log.

---

<small>Drafted with AI assistance and reviewed by Digital Imaging staff.</small>
