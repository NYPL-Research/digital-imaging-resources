---
title: "Vendor Digitization Inventory Spreadsheet"
linkTitle: "Inventory Spreadsheet"
weight: 20
toc: true
description: "Schema specification, required fields, operational guidelines, and controlled vocabulary for vendor digitization inventory spreadsheets."
---

## 1. Overview and Workflow

When initiating an external digitization project, the Library provides vendors with a standardized metadata inventory spreadsheet. This document serves as the foundational tracking manifest for physical materials selected for digitization, establishes the baseline data required for item identification, and directly informs vendor scoping, equipment preparation, and cost estimates.

### 1.1 Downloads & Sample Files
* **Inventory Spreadsheet Template:** [NYPL_Vendor_Digital_Imaging_Inventory_Template.xlsx](/digital-imaging-resources/templates/NYPL_Vendor_Digital_Imaging_Inventory_Template.xlsx)
* **Sample Photograph Sidecar (Single-Unit):** [sample_photograph_sidecar.json](/digital-imaging-resources/templates/sample_photograph_sidecar.json)
* **Sample Split Microfilm Sidecar (Multi-Unit):** [sample_split_microfilm_sidecar.json](/digital-imaging-resources/templates/sample_split_microfilm_sidecar.json)
* **Sample Archival Box Sidecars (Container-Level):** [negative frame in a folder](/digital-imaging-resources/templates/sample_archival_box_negative_sidecar.json) · [contact sheet verso in a folder](/digital-imaging-resources/templates/sample_archival_box_contact_sheet_sidecar.json)

### 1.2 Completeness & Internal Tracking Fields
This spreadsheet is a shared tool between curatorial staff, the Vendor Digitization Services team, and external vendors. When filling out this sheet, staff must adhere to the following division of responsibilities:

* **Fill Out to the Best of Your Ability:** Not every field in the spreadsheet is mandatory. Some archival inventory items may not be fully cataloged, described in a finding aid, or possess formalized collection IDs. However, **because this inventory is used to calculate vendor estimates and resource allocation, it is vital that it be filled out as completely and accurately as possible.** If descriptive metadata exists, include it.
* **Internal Tracking Fields:** Users preparing inventories do not need to fill out `project_code` (Column C) or `funding_source` (Column D) if they are unassigned. The Vendor Digitization Services team will complete and verify administrative tracking codes before submitting the final sheet to a vendor.

### 1.3 How Vendors Must Use This Data
This spreadsheet represents the **initial selection and inventory stage** of the digitization workflow. The data provided here must be ingested by the vendor and used as the root source for generating item-level metadata during capture.

When delivering digitized assets back to the Library, the vendor is responsible for generating individual JSON sidecar files for each asset. To build valid sidecars, the vendor must:
1. **Map Library Metadata:** Parse the item-level fields from this spreadsheet (such as `barcode`, `division_code`, `object_type`, and `object_format`) directly into their corresponding schema paths in the final JSON sidecar.
2. **Append Capture Metadata:** Generate and populate all capture-specific technical and administrative fields that occur during digitization (capture device, capture software, calibration target, and operator and organization details).
3. **Append Asset-Level Metadata:** Generate individual file-level tracking data for every image captured (`fileRole`, `referenceFilename`, `sequenceNumber`, `side`, and `sequenceLabel`). In container-level boxes, also record the format actually shown in each image in `source.object` (see Section 2.3).

> **Scope Limitation:** Because technical capture fields, `schemaVersion`, and asset-level file specifications are generated dynamically during the digitization process, they are strictly excluded from this initial inventory spreadsheet.

---

## 2. Row Granularity: Physical vs. Intellectual Content

The spreadsheet must be populated according to the physical and intellectual structure of the materials being shipped. **Every item scheduled for digitization requires a valid barcode (`barcode`), or the project cannot be initiated.**

### 2.1 Standard Physical Granularity (One Row per Item)
As a baseline rule, each physical item being digitized (e.g., each bound volume, box, folder, reel, or photograph) must get its own dedicated row. If multiple physical items belong to a single catalog record (`bnumber`) or finding aid component, create a separate row for each physical carrier and reuse/repeat that `bnumber` or `shelf_locator` across those rows.

### 2.2 Intellectual Splitting on a Single Physical Item (Multi-Unit Objects)
Frequently, a single physical carrier (such as a volume of bound pamphlets or a microfilm reel) contains **multiple distinct intellectual works** that require the vendor to build separate digital packages/sidecars. Because splitting intellectual units impacts vendor pricing and capture workflows, staff must capture known complexities upfront:

* **Known Intellectual Units:** If staff know at the inventory stage that a single physical item must be split into multiple digital packages, create **one row per intellectual unit**. Repeat the physical `barcode` across every row associated with the item, increment the `unit_index` field sequentially (`1`, `2`, `3`, etc.), and provide descriptive titles in `unit_title`.
* **Unknown/Unscoped Splits:** If staff know a physical carrier contains multiple works but do not yet know the specific unit boundaries or titles, log **one row for the physical item**, leave `unit_index` and `unit_title` blank, and explicitly note the complexity in `physical_condition_notes` (e.g., *"Contains multiple titles; vendor scoping required to determine unit boundaries"*).

All units of one physical item are delivered in **one BagIt bag** named by the barcode, with each unit in its own `data/u###/` directory. For these rows, choose `intellectual unit` in `unit_type` and leave `packaging_level` blank.

### 2.3 Archival Boxes Digitized at Container Level (One Row per Folder)
When a whole archival box is digitized under the box barcode, its folders are **not** barcoded. Instead, list every folder as its own row:

* Repeat the **box barcode** in `barcode` on every row, and set `packaging_level` to `container`.
* Number the folders `1`, `2`, `3`, … in `unit_index`, **in physical box order**. Numbering follows the box, not the finding aid's folder numbers; record the finding-aid folder number in `unit_identifier` (e.g., *"Folder 7"*) and the folder title in `unit_title` (e.g., *"Correspondence, 1948"*).
* Choose the kind of grouping in `unit_type` (`folder`, `envelope`, `sleeve`, `packet`, or `item` for a loose object lying directly in the box).
* Enter the folder's ArchivesSpace archival-object identifier, when one exists, in `unit_aspace_component_id`. The box-level identifier stays in `aspace_component_id`.
* Use `item_title` for the box (repeated on each row) and `object_type` / `object_format` for the folder's main format.
* For folders that combine formats, list everything present in `[INFO] formats_present` (e.g., *"contact sheets; 35mm b&w negative strips; programs"*). Vendors use this for pricing and equipment routing; each delivered image records its own format.
* **List every folder, including those that will not be digitized** (empty, restricted, or too fragile). Mark them `No` in `[INFO] digitize` and explain why in `physical_condition_notes`. They keep their unit number so the box can be checked in full when it is returned; no directory is created for them in the delivery.

### 2.4 Individually Numbered Items in a Box (One Row per Item)
Some boxes hold individually described items that are not barcoded, such as glass plate negatives or film negatives in numbered sleeves. Treat these like folders (Section 2.3): one row per item, the box barcode repeated, `packaging_level` set to `container`, and `unit_index` numbered in physical box order. Choose `item` (or `sleeve` or `envelope`, if that is how the item is housed) in `unit_type`, and record the number the division uses for the item, such as a job and negative number, in `unit_identifier`.

`unit_identifier` links each unit to its description in the finding aid, catalog, or curatorial inventory, so that description does not need to be copied into the vendor inventory. It may be repeated or missing for some units; record it exactly as the division has it. It is never used to name files or directories: `unit_index` remains the unit's key, so physical order in the box matters even when items are numbered.

### 2.5 What Belongs in the Inventory
The inventory carries what the vendor needs to capture and package correctly (barcode, units and their order, format, condition, image counts) and the identifiers that connect each file to its catalog or finding-aid description. Fuller curatorial description, such as dates, scope notes, series, and provenance, stays in the catalog, finding aid, or source spreadsheet, linked through `bnumber`, `aspace_component_id`, `unit_aspace_component_id`, and `unit_identifier`. A short date or descriptive phrase may be included in `item_title` or `unit_title` where it helps the vendor recognize the item.

The vendor must not add, renumber, merge, or reorder units. If the box does not match the inventory, the vendor stops work on that box and reports the discrepancy so the Library can issue a corrected inventory. See the *Barcode Assignment and Application Recommendations*, Section 7, for when a folder should be barcoded separately instead.

---

## 3. Column Specification (A–W)

The spreadsheet follows an ordered curatorial citation structure, grouping `division_code`, `shelf_locator`, and `bnumber` together, followed by the unit columns used for multi-unit items and container-level boxes.

| Col | Column Header | Schema Path | Required | Allowed Values / Format | Notes |
|---|---|---|---|---|---|
| A | `barcode` | `identifiers.barcode` | **Yes** | `33433` + 9 digits | Primary item key; **mandatory to initiate**. For container-level boxes, the box barcode, repeated on every folder row |
| B | `item_title` | `identifiers.title` | No | String | Plain text, no formatting. For boxes, the box title |
| C | `project_code` | `administrative.projectCode` | **Yes** | String | Assigned by VDS team |
| D | `funding_source` | `administrative.fundingSource` | **Yes** | String | Assigned by VDS team |
| E | `collection_id` | `identifiers.collectionId` | **Yes** | String | 3–7 digit code, not classmark |
| F | `division_code` | `identifiers.divisionCode` | **Yes** | Controlled vocabulary | Curatorial division code; use dropdown |
| G | `shelf_locator` | `identifiers.classmark` | No | String | Also known as classmark / call number |
| H | `bnumber` | `identifiers.bnumber` | No | String | Sierra / catalog record number |
| I | `object_type` | `source.object.type` | **Yes** | Controlled vocabulary | Broad material category; use dropdown. For folders, the main format; each image records its own |
| J | `object_format` | `source.object.format` | **Yes** | Controlled vocabulary | Must match valid `object_type`; use dropdown |
| K | `aspace_component_id` | `identifiers.aspaceComponentId` | No | String | ArchivesSpace record for the barcoded item or box |
| L | `physical_condition_notes` | `source.notes.physicalConditionNotes` | No | Free text | Condition observed at selection / split notes / reason a folder is not digitized |
| M | `packaging_level` | `source.packagingLevel` | No | `item`, `container` | Blank means `item`. Use `container` for archival boxes digitized as one package; use dropdown |
| N | `unit_index` | `source.sequence.unitIndex` | Conditional | Integer 1–999 | Required for multi-unit items and every container-level row; maps to the `u###` directory (e.g., `2` → `u002`) |
| O | `unit_type` | `source.sequence.unitType` | Conditional | Controlled vocabulary | Required when `unit_index` is filled; use dropdown |
| P | `unit_title` | `source.sequence.unitTitle` | No | Free text | Folder, item, or intellectual-unit title |
| Q | `unit_identifier` | `source.sequence.unitIdentifier` | No | String | The division's own number for the unit, such as a finding-aid folder number or a negative number; need not be unique; never used in filenames |
| R | `unit_aspace_component_id` | `source.sequence.unitAspaceComponentId` | No | String | ArchivesSpace archival object for this folder or unit |
| S | `[INFO] estimated_page_count` | *(None)* | No | Integer | Estimated images for this row (pages, sides, or frames); strip before sidecar creation |
| T | `[INFO] is_oversized` | *(None)* | No | `Yes`, `No` | Use dropdown; strip before sidecar creation |
| U | `[INFO] needs_cataloging` | *(None)* | No | `Yes`, `No` | Use dropdown; strip before sidecar creation |
| V | `[INFO] formats_present` | *(None)* | No | Free text | Every format in the folder or unit, for pricing and routing; strip before sidecar creation |
| W | `[INFO] digitize` | *(None)* | No | `Yes`, `No` | Blank means `Yes`. `No` = list for return checks but do not capture; use dropdown |

---

### 3.1 Non-Schema Tracking Columns (`[INFO]`)

Columns S through W (`[INFO] estimated_page_count`, `[INFO] is_oversized`, `[INFO] needs_cataloging`, `[INFO] formats_present`, and `[INFO] digitize`) are explicitly differentiated in the template with a **yellow header background**. They are color-coded differently because **this data will not be retained in final digital archival packages or sidecars**. 

However, **these fields are critical for calculating vendor cost estimates, timeline sizing, capture equipment allocation, and curatorial remediation.** Staff should make every effort to fill out these yellow columns whenever possible.

**Vendors must strip all `[INFO]` columns** when generating JSON sidecars: these columns do not map to the metadata schema and must never appear in sidecar files. Vendors do use them for scoping and production planning, and must honor `[INFO] digitize` = `No` by not capturing that unit.

---

## 4. Controlled Vocabulary

### 4.1 Material Types (`object_type` & `object_format`)
To ensure data consistency and schema compliance across all projects, **users must use the built-in drop-down menus in the Excel template for `object_type` (Col I), `object_format` (Col J), `packaging_level` (Col M), and `unit_type` (Col O)** rather than typing manual entries. 

The template features dependent data validation: selecting an `object_type` in Column I will automatically filter the allowed values in Column J (`object_format`) to only show legal pairings. Any unrecognized string or mismatched pair will fail schema validation.

| `object_type` (Column I Dropdown) | Valid `object_format` Values (Column J Dependent Dropdown) |
|---|---|
| `reflective textual and graphic` | `bound volume`, `loose paper` |
| `reflective photographic` | `photographic print` |
| `transmissive photographic` | `black-and-white negative`, `color negative`, `color transparency`, `mounted slide` |
| `glass substrate` | `glass plate negative`, `lantern slide` |
| `microform` | `16mm roll microfilm`, `35mm roll microfilm`, `microfiche`, `aperture card` |

In container-level boxes, `object_type` and `object_format` on a folder row describe the folder's main format for planning. In the delivered sidecars, each image records the format of the object it actually shows (for example, a contact sheet is `reflective photographic` / `photographic print`; a frame from a negative strip is `transmissive photographic` / `black-and-white negative`).

### 4.2 Packaging Levels and Unit Types

| Column | Allowed values | Meaning |
|---|---|---|
| `packaging_level` (Col M) | `item` (or blank) | The barcode identifies one physical item, optionally divided into intellectual units |
| | `container` | The barcode identifies a box digitized as one package; each row is a folder or other unit inside it |
| `unit_type` (Col O) | `folder`, `envelope`, `sleeve`, `packet` | Physical groupings inside a container-level box |
| | `item` | A loose object lying directly in a container-level box, such as a glass plate negative |
| | `intellectual unit` | A distinct work on one physical carrier (e.g., a pamphlet on a microfilm reel) |
| | `other` | Anything else; explain in `physical_condition_notes` |

### 4.3 Curatorial Division Codes (`division_code`)
Column F (`division_code`) requires a standardized administrative code selected from the built-in dropdown menu. Do not enter full division names.

| Code | Curatorial Division Name |
|---|---|
| `THE` | Billy Rose Theatre Division |
| `DAN` | Jerome Robbins Dance Division |
| `MUS` | Music Division |
| `RHA` | Rodgers and Hammerstein Archives of Recorded Sound |
| `TOFT` | Theatre on Film and Tape Archive |
| `BRG` | Berg Collection |
| `JWS` | Dorot Jewish Division |
| `GRD` | General Research Division |
| `ARN` | George Arents Collection |
| `MSS` | Manuscripts and Archives Division |
| `MAP` | Map Division |
| `LHG` | Milstein Division |
| `NYPLA` | NYPL Archives |
| `CPS` | Pforzheimer Collection |
| `RBK` | Rare Book Division |
| `ART` | Wallach Division: Art & Architecture Collection |
| `PHG` | Wallach Division: Photography Collection |
| `MMPC` | Wallach Division: Picture Collection |
| `PRN` | Wallach Division: Print Collection |
| `SPN` | Wallach Division: Spencer Collection |
| `SCF` | Schomburg Art and Artifacts Division |
| `SCR` | Schomburg Jean Blackwell Hutson Research and Reference Division |
| `SCM` | Schomburg Manuscripts, Archives and Rare Books Division |
| `SCL` | Schomburg Moving Image and Recorded Sound Division |
| `SCG` | Schomburg Photographs and Prints Division |

---

## 5. Worked Examples

### 5.1 Standard Single-Unit Item (Photographic Print)
For standard materials containing a single intellectual work on a single physical carrier, leave the unit index and unit title fields blank.

* **View Output Sample:** [sample_photograph_sidecar.json](/digital-imaging-resources/templates/sample_photograph_sidecar.json)

| Field | Value |
|---|---|
| `barcode` | `33433087654321` |
| `item_title` | `Portrait of unidentified woman, ca. 1910` |
| `project_code` | `NEH-2024-001` |
| `funding_source` | `NEH_GRANT_1` |
| `collection_id` | `col_4567` |
| `division_code` | `PHG` |
| `shelf_locator` | `MFZ (Photo) 99-12` |
| `bnumber` | `b10293847` |
| `object_type` | `reflective photographic` |
| `object_format` | `photographic print` |
| `aspace_component_id` | `aspace_c_00123` |
| `packaging_level` | *(blank)* |
| `unit_index` | *(blank)* |
| `unit_title` | *(blank)* |
| `unit_identifier` | *(blank)* |
| `[INFO] estimated_page_count` | `1` |
| `[INFO] is_oversized` | `No` |
| `[INFO] needs_cataloging` | `No` |

### 5.2 Single Physical Item Containing Multiple Intellectual Works (Bound Pamphlets)
When staff know upfront that a single physical volume contains multiple distinct works that must be delivered as separate digital packages, repeat the physical barcode across rows while assigning sequential unit indexes and titles to estimate the scope of each digital package.

* **View Output Sample:** [sample_split_microfilm_sidecar.json](/digital-imaging-resources/templates/sample_split_microfilm_sidecar.json) *(Illustrates multi-unit sidecar packaging syntax)*

| `barcode` | `unit_index` | `unit_title` | `object_type` | `object_format` | `[INFO] estimated_page_count` |
|---|---|---|---|---|---|
| `33433999888777` | `1` | `An Essay on the Harbor of New York (1820)` | `reflective textual and graphic` | `bound volume` | `45` |
| `33433999888777` | `2` | `Regulations of the Port of New York (1822)` | `reflective textual and graphic` | `bound volume` | `30` |
| `33433999888777` | `3` | `Report of the Waterfront Commission (1825)` | `reflective textual and graphic` | `bound volume` | `60` |

---

### 5.3 Archival Box Digitized at Container Level (Mixed Formats)
A box of theater production records is digitized under its box barcode. Each folder is one row; folder 4 is restricted and will not be digitized but is still listed.

* **View Output Samples:** [negative frame in folder 3](/digital-imaging-resources/templates/sample_archival_box_negative_sidecar.json) · [contact sheet verso in folder 3](/digital-imaging-resources/templates/sample_archival_box_contact_sheet_sidecar.json)

| `barcode` | `packaging_level` | `unit_index` | `unit_type` | `unit_title` | `unit_identifier` | `object_type` | `object_format` | `[INFO] formats_present` | `[INFO] digitize` |
|---|---|---|---|---|---|---|---|---|---|
| `33433222333444` | `container` | `1` | `folder` | `Correspondence, 1948` | `Folder 1` | `reflective textual and graphic` | `loose paper` | | |
| `33433222333444` | `container` | `2` | `folder` | `Programs, 1948` | `Folder 2` | `reflective textual and graphic` | `bound volume` | `stapled programs; flyers` | |
| `33433222333444` | `container` | `3` | `folder` | `Production photographs, programs, and negatives, 1948` | `Folder 3` | `reflective photographic` | `photographic print` | `contact sheets; 35mm b&w negative strips; programs` | |
| `33433222333444` | `container` | `4` | `folder` | `Personnel files` | `Folder 4` | `reflective textual and graphic` | `loose paper` | | `No` |

The delivery contains `data/u001/`, `data/u002/`, and `data/u003/`; there is no `u004` because folder 4 was not digitized.

## 6. Implementation & Validation Rules

* **Root Filename Generation:** The `barcode` value (Column A) serves as the primary identifier for the physical asset and must form the root prefix for all generated digital files. In the JSON sidecar, the `referenceFilename` attribute must always begin with this string.
* **Unit Directory Naming:** For multi-unit items and container-level boxes, the integer in `unit_index` (Column N) names the unit's payload directory, zero-padded to three digits (e.g., `unit_index: 2` → `data/u002/`). Neither `unit_index` nor `unit_identifier` ever appears in filenames.
* **One Bag per Barcode:** Rows that share a barcode are delivered together in **one** BagIt bag, with one `u###` directory per unit marked for digitization. Image sequence numbers run continuously across all units of the barcode and never restart at a unit boundary.
* **Container-Level Rows:** Every row for a container-level box must have `packaging_level` = `container`, a `unit_index`, and a `unit_type`. Files follow the same naming rule as every delivery: a five-digit number, plus `_r` or `_v` after it for captures of one side of a flat object.
* **Internal Field Verification:** Prior to vendor distribution, the Vendor Digitization Services team is responsible for verifying and locking the `project_code` (Column C) and `funding_source` (Column D) fields for the entire batch.
* **Template Dropdown Enforcement:** The Excel template provided by the Library contains pre-configured data validation rules for columns F (`division_code`), I (`object_type`), J (`object_format`), M (`packaging_level`), O (`unit_type`), T (`[INFO] is_oversized`), U (`[INFO] needs_cataloging`), and W (`[INFO] digitize`). Staff must not overwrite or paste plain text over these cells to prevent validation failures during ingestion.