---
title: "Barcode Assignment and Application Recommendations"
linkTitle: "Barcode Recommendations"
weight: 40
toc_hide: false
description: "Draft recommendations for assigning, applying, recording, and validating barcodes for image-based vendor digitization projects."
---

# Barcode Assignment and Application Recommendations

> **Status:** Discussion draft — revised December 2026 for container-level digitization of archival boxes  
> **Purpose:** Establish a practical, scalable barcode framework for preparing image-based collection materials for vendor digitization.  
> **Scope:** Physical collection materials selected for outsourced image-based digitization, including bound volumes, manuscripts, photographs, negatives, transparencies, glass plates, microforms, oversized materials, and mixed archival collections.

## 1. Purpose

Reliable barcode assignment is a foundational requirement for vendor digitization. A barcode provides the persistent physical identifier that connects:

- the source collection object or enclosure;
- the Library’s inventory and descriptive systems;
- vendor shipment and production tracking;
- digital filenames and JSON sidecars;
- BagIt packaging and delivery manifests;
- quality-control and rework workflows; and
- the returned physical material and resulting digital assets.

Unlike Audio and Moving Image workflows, image-based collections do not currently follow one uniform institution-wide practice for determining which physical level should receive a barcode. The appropriate level may be obvious for a single bound volume or microfilm reel, but less obvious for a manuscript box containing many folders, a box of photographic prints, or a slide box containing hundreds of individual images.

Archival boxes are the hardest case. A single box may hold dozens of folders, and one folder may combine correspondence, programs, contact sheets, and strips of 35mm negatives. Barcoding every folder before shipment would require substantial preparation labor, add labels to archival housings, and create thousands of barcode records to maintain. This revision therefore recommends **container-level digitization** for archival boxes: the box barcode identifies one digital package, and each folder is delivered as a numbered unit inside it (Section 2.3).

This document proposes a consistent decision framework while recognizing that barcodes may be recorded in different systems depending on the collection and material type. It focuses primarily on:

1. what a barcode should identify;
2. which physical level should be barcoded;
3. where and how a barcode should be applied;
4. how parent containers and subordinate digitization units should relate;
5. how barcodes should support vendor production and digital delivery; and
6. the minimum information that must be recorded before materials leave the Library.

## 2. Executive Recommendation

The Library should distinguish between two barcode roles.

### 2.1 Container Barcode

A **container barcode** identifies a custody, storage, or transport container such as:

- an archival box;
- a microfilm box;
- a slide box;
- a negative box;
- a portfolio;
- a map folder;
- a tray; or
- another top-level housing.

The container barcode supports:

- location and movement control;
- shipment reconciliation;
- box-level counts;
- parent-child relationships;
- return verification; and
- top-container management in systems such as ArchivesSpace.

A container barcode does **not automatically become the identifier used for digital filenames or BagIt packaging**. It does so only when the project digitizes the container as a whole under container-level digitization (Section 2.3), which is the recommended default for archival boxes.

### 2.2 Digitization-Unit Barcode

A **digitization-unit barcode** identifies the physical unit that is treated as one independently controlled digitization object.

The digitization-unit barcode is the identifier used for:

- the vendor inventory record;
- digital filenames;
- JSON sidecars;
- BagIt root directories;
- quality-control reports;
- exception and rework tracking; and
- repository ingest.

Examples of digitization units include:

- one bound volume;
- one manuscript folder;
- one photographic print in an individual enclosure;
- one photograph album;
- one microfilm reel;
- one roll of film negatives;
- one glass plate;
- one map in an individual folder; or
- one physically coherent group intentionally digitized as a single object.

### 2.3 Container-Level Digitization (Default for Archival Boxes)

When an archival box is digitized in full, or in large part, the **box barcode serves as the digitization-unit barcode**. The folders inside the box are not barcoded. Instead, each folder, envelope, sleeve, or other physical grouping becomes a numbered **unit** inside the box's single BagIt bag:

```text
Box barcode: 33433111111111        → one BagIt bag, packagingLevel "container"
├── u001  Folder 1: Correspondence, 1947
├── u002  Folder 2: Production photographs
└── u003  Folder 3: Programs, contact sheets, and negatives
```

This reuses the multi-unit structure the Library already specifies for microfilm reels and bound volumes containing several works:

- each unit is a `data/u###/` directory inside the box's bag, numbered in physical order;
- each JSON sidecar records the unit in `source.sequence` (`unitIndex`, `unitType`, `unitTitle`, and, where available, `unitIdentifier` and `unitAspaceComponentId`);
- image sequence numbers run continuously across the whole box and never restart at a folder boundary; and
- filenames do not change: every file is still named from the box barcode.

Folders are identified through the vendor inventory (one row per folder), printed unit slips that travel with each folder during capture, and a capture of each folder's cover or label as the first image of the unit (Section 7.2).

### 2.4 Parent-Child Barcodes (Exception for Archival Boxes)

When a box contains units that must be controlled independently, both levels are barcoded:

```text
Container barcode: 33433111111111
├── Folder barcode: 33433222222222
├── Folder barcode: 33433333333333
└── Folder barcode: 33433444444444
```

The container barcode supports custody and location. Each child barcode identifies a separate digitization package.

For archival boxes, child barcodes are an exception reserved for the situations listed in Section 5, Step 5: for example, a folder with different access restrictions, a folder that will be stored or routed separately, or a box too large for one package. Containers that hold independently cataloged items, such as a box of separately cataloged volumes, continue to use child barcodes as their normal practice.

## 3. Core Policy Principles

### 3.1 Barcode the Stable Control Unit; Describe Smaller Units in the Package

The digitization-unit barcode should identify a physical unit that is:

- stable enough to handle independently;
- meaningful within the collection’s existing arrangement;
- practical to inventory and reconcile;
- expected to remain intact during vendor processing; and
- appropriate to represent as one digital package.

The smallest individual sheet, photograph, or frame should not automatically receive a barcode. Granularity should be driven by control, retrieval, arrangement, access, and production needs—not simply by the number of images created.

For archival boxes, the box is normally the stable control unit: it is already tracked as a top container, it travels and is stored as one unit, and its folders stay inside it. Folder-level structure is recorded in the inventory and the digital package rather than through additional barcodes (Section 3.8).

### 3.2 Do Not Barcode Every Digital Image

A barcode identifies a physical source unit, not every resulting digital file.

Pages, frames, rectos, versos, and derivatives are distinguished through:

- sequence numbers;
- side indicators;
- file-role codes (for negatives, the raw negative is the `pres` file and the inverted positive is the `prod` file of the same capture); and
- file-level JSON sidecars.

### 3.3 One Active Barcode Must Identify One Physical Control Unit

A barcode must not be reused for another item or container.

When an item is rehoused, the existing active barcode should normally remain associated with the same physical control unit. If a replacement barcode is required, the prior barcode must be retained in the record as inactive or superseded rather than silently reassigned.

### 3.4 Barcodes Must Not Encode Descriptive Meaning

The number should function as a persistent unique identifier. Collection, format, division, date, box, folder, and project meaning should be stored in metadata rather than inferred from the barcode number.

### 3.5 No Barcode Without a Record

Every barcode assigned for digitization must be logged before shipment.

At minimum, the barcode record must identify:

- what the barcode represents;
- the parent container, when applicable;
- the collection or catalog record;
- the material type;
- the responsible division;
- the current location; and
- the system or inventory in which the barcode is recorded.

### 3.6 Apply Barcodes to Housings, Not Collection Surfaces

The default practice should be to apply barcode labels to an appropriate enclosure rather than directly to original collection material.

Examples include:

- archival folders;
- envelopes;
- sleeves;
- four-flap enclosures;
- phase boxes;
- clamshell boxes;
- microfilm boxes;
- negative envelopes;
- backing cards; and
- protective wrappers.

Direct application to an original object should occur only when allowed by an established Library labeling policy and approved for that material category.

### 3.7 The Vendor Must Not Create or Reassign Library Barcodes

The Library must assign and record all authoritative barcodes before shipment.

A vendor may:

- scan and validate supplied barcodes;
- report missing, duplicated, damaged, or unreadable labels;
- use temporary internal production identifiers; and
- propose unit boundaries during a pilot.

A vendor must not:

- generate replacement Library identifiers;
- reassign a barcode;
- alter parent-child relationships;
- split or combine digitization units without authorization; or
- treat an internal vendor identifier as the Library’s authoritative barcode.

### 3.8 Folders Are Units, Not Barcodes

Under container-level digitization, folders and other subdivisions of a box are identified by their position in the box (`unitIndex`), their title, and, when available, their ArchivesSpace archival-object identifier. These identifiers live in the inventory and the JSON sidecars; they are not printed on permanent labels and are not new institutional barcodes.

Unit numbers are assigned by the Library on the inventory, in physical box order, before shipment. The vendor must not renumber, merge, split, or reorder units. If the vendor finds an unlisted folder, a folder out of order, or a folder that cannot be safely handled, it must stop work on that box and report the discrepancy so the Library can issue a corrected inventory.

## 4. Definitions

| Term | Definition |
|---|---|
| **Physical item** | A tangible source object or carrier, such as a volume, folder, print, negative, plate, reel, or fiche. |
| **Container** | A housing that holds one or more physical items or digitization units. |
| **Container barcode** | A barcode used primarily for custody, storage, transport, and location control. |
| **Digitization unit** | The physical unit treated as one independently inventoried and packaged digitization object. |
| **Digitization-unit barcode** | The barcode used in filenames, sidecars, BagIt packaging, QC, and ingest. |
| **Intellectual unit** | A distinct body of content based on arrangement or description, such as a pamphlet, folder, issue, or report. |
| **Parent barcode** | The barcode of the container that physically holds a subordinate digitization unit. |
| **Sequence** | The ordered series of pages, frames, sides, or images produced from one digitization unit. |
| **Multi-unit physical item** | One physical carrier containing multiple intellectual units, such as a microfilm reel containing several pamphlets. |
| **Container-level digitization** | Digitizing a container, normally an archival box, as one digital package under the container barcode, with each folder or other physical grouping delivered as a unit. Recorded as `packagingLevel: "container"`. |
| **Unit** | A numbered subdivision of one barcode-level package, delivered in a `data/u###/` directory. A unit is either an intellectual unit within one physical carrier or, under container-level digitization, a physical subunit such as a folder. |
| **Unit type** | The kind of unit: `folder`, `envelope`, `sleeve`, `packet`, `item` (a loose object housed directly in the container), `intellectual unit`, or `other`. |
| **Unit slip** | A temporary, non-adhesive paper slip printed from the inventory and placed in front of a folder to mark its boundary and identity during capture. Unit slips are removed before the box is returned. |

## 5. Decision Framework

Use the following questions in order.

### Step 1: Is the material already cataloged or retrieved as an independent item?

Examples:

- a cataloged book;
- a bound manuscript volume;
- an individually described map;
- an individual photograph;
- a microfilm reel;
- a glass plate.

**Recommendation:** Assign one digitization-unit barcode to the item or its dedicated enclosure.

### Step 2: Is the material an archival box of folders or similar groupings?

Examples:

- a manuscript box containing folders;
- a box of foldered photographic prints, contact sheets, or negatives;
- a mixed-format box of correspondence, programs, and photographs;
- a box of envelopes or sleeves that are not separately cataloged.

**Recommendation:** Use **container-level digitization**:

1. use the box barcode (or assign one, if the box has none) as the digitization-unit barcode;
2. list every folder or grouping on the inventory, one row per folder, in physical box order; and
3. deliver each folder as a unit (`u001`, `u002`, …) inside the box's single BagIt bag.

Then check Step 5 for situations that call for folder barcodes instead.

### Step 2a: Is the material a container of independently cataloged or retrieved items?

Examples:

- a box containing separately cataloged volumes;
- a box of individually described and retrieved photographs;
- a slide box whose slides are individually cataloged.

**Recommendation:** Assign:

1. one container barcode to the box or outer housing; and
2. separate digitization-unit barcodes to the cataloged items, each of which becomes an independent digital package.

### Step 3: Are the subordinate units too granular to barcode individually?

Examples:

- hundreds of individual sheets within one correspondence folder;
- individual pages in a volume;
- individual frames on one microfilm reel;
- individual exposures on one negative roll;
- individual slides that are not separately described or retrieved.

**Recommendation:** Barcode the enclosing stable unit and distinguish the subordinate images through sequence metadata.

### Step 4: Does one physical carrier contain multiple intellectual works?

Examples:

- one microfilm reel containing several pamphlets;
- one bound volume containing several separately titled works;
- one scrapbook containing multiple sections.

**Recommendation:** Retain one digitization-unit barcode for the physical carrier unless the contents are physically separated and independently controlled.

Represent internal intellectual divisions using:

- `unitIndex`;
- `unitTitle`;
- `u###` directories inside the BagIt `data/` directory; and
- an uninterrupted absolute sequence across the complete physical item.

### Step 5: Does container-level digitization fit this box?

Container-level digitization does not fit, and the affected folders should receive their own barcodes (Section 2.4), when:

- the box would exceed package limits: more than 999 folders or units, or more than 99,999 images;
- one or more folders carry different access restrictions or rights from the rest of the box;
- a folder will be stored, shipped, or returned separately from its box (for example, nitrate or cold-storage material);
- a folder will be sent to a different vendor or production line that cannot return it to the box before packaging;
- a folder is already cataloged or retrieved as an independent item; or
- the repository requires the folder to be a separate top-level digital object.

**Recommendation:** Barcode only the affected folders, record them as child digitization units of the box, and digitize the rest of the box at container level. A box should not be split into several container-level packages.

Mixed formats within a box or folder are **not** by themselves a reason to barcode folders. Each image's sidecar records the format actually captured (Section 7.7).

## 6. Recommended Barcode Levels by Material Type

| Material type | Container barcode | Default digitization-unit barcode | Generally do not barcode | Notes |
|---|---|---|---|---|
| Cataloged book or bound volume | Optional housing barcode | Each volume | Individual pages | Multi-volume works receive one barcode per physical volume. |
| Manuscript box with correspondence or records | Box | Box (container-level; each folder is a unit) | Individual folders or sheets | Folder barcodes only for the exceptions in Section 5, Step 5. |
| Single loose manuscript item | Folder or enclosure | Individual item or dedicated enclosure | Recto and verso separately | Use one barcode; the item is number `00001`, with `_r` and `_v` for its sides. |
| Scrapbook or album | Optional housing barcode | Each bound scrapbook or album | Individual leaves, photographs, or inserts | Sequence all component images under the volume barcode. |
| Box of individually described photographic prints | Box | Each individually enclosed print | Front and back separately | Each print is number `00001` under its own barcode, with `_r` and `_v` for front and back. |
| Box of grouped photographic prints | Box | Box (container-level; each folder, envelope, or packet is a unit) | Each print unless independently described | One number per print across the box, with `_r` and `_v` for front and back. |
| Mounted photograph, cabinet card, or carte de visite | Box or folder | Each individually enclosed object | Front, back, and mount separately | Associated views share the same barcode. |
| Photograph album | Optional housing barcode | Each album | Individual photographs | Sequence pages and details beneath the album barcode. |
| Sheet-film negative | Box | Each individually enclosed negative | Raw-negative and inverted-positive files separately | Two-file deliverable: `pres` (raw negative) and `prod` (inverted positive) share one barcode and sequence number. |
| Glass plate negative | Box | Each plate enclosure | The glass surface | Never place the barcode directly on the glass or emulsion. |
| Roll-film negative | Can, box, or roll enclosure | Each physical roll; strips foldered in an archival box follow the box (container-level) | Individual strips or exposures | Frames remain in absolute sequence. |
| Mounted slide | Slide box or page | Project-specific: individual slide, slide page, tray, or coherent group | Individual slide when not separately described | Granularity must be determined during project planning. |
| Color transparency | Box or enclosure | Each individually controlled transparency or coherent sheet/packet | Individual files of one capture | Two-file deliverable (`pres`, `prod`) with no inversion; same filename structure as all other materials. |
| Microfilm reel | Reel box | Each reel | Individual frames or internal works | Internal works may use `u###` directories under the reel barcode. |
| Microfiche | Fiche box | Each fiche or explicitly approved fiche set | Individual frames | Project scope must define whether a set is treated together. |
| Aperture cards | Box or tray | Each card when independently controlled; otherwise approved tray or batch unit | Image area separately | Large homogeneous sets may require a documented batch exception. |
| Map, poster, broadside, or oversized sheet | Drawer, portfolio, or folder | Each individually enclosed object | Recto and verso separately | Apply label to the folder, sleeve, or portfolio. |
| Rolled item | Tube or outer container | Each independently controlled roll or item enclosure | Sections created during capture | Rehousing may be required before labeling. |
| Framed or mounted work | Shipping case or wrapper | Frame backing, protective wrapper, or dedicated enclosure | Image or decorative mount surface | Placement requires collection-management or conservation approval. |
| Mixed-format archival box | Box | Box (container-level; each folder or enclosure is a unit) | Individual folders, sheets, or strips | Each image records its own format; see Section 7.7. |

## 7. Detailed Recommendations for Common Scenarios

### 7.1 Bound Books and Volumes

Assign one digitization-unit barcode per physical volume.

The barcode should be applied according to the following preference order:

1. a dedicated preservation enclosure;
2. a removable barcode flag, wrapper, or book band;
3. an approved location on a modern or general-collection binding; or
4. another location approved by Collection Management or Conservation.

Do not:

- place a barcode over original labels, inscriptions, stamps, or decorative elements;
- treat separate pages as separate barcode units;
- use one barcode for an entire multi-volume set; or
- apply an adhesive label directly to a rare or vulnerable binding without approval.

For a multi-volume work:

```text
Volume 1 → one barcode and one BagIt bag
Volume 2 → one barcode and one BagIt bag
Volume 3 → one barcode and one BagIt bag
```

### 7.2 Boxes of Correspondence and Other Foldered Records

The recommended default is **container-level digitization**:

- the box barcode is the digitization-unit barcode and names the BagIt bag;
- every folder in the box is listed on the inventory, one row per folder, in physical order; and
- each folder is delivered as a unit directory (`u001`, `u002`, …) inside the box's bag.

Folders are not barcoded. Do not barcode every letter or sheet unless the collection is already arranged, described, and retrieved at item level or the project explicitly requires item-level digital objects.

Example:

```text
Box barcode: 33433111111111  (Box 12)
├── u001  Folder 1: Correspondence, 1947     → images 00001–00126
├── u002  Folder 2: Correspondence, 1948     → images 00127–00209
└── u003  Folder 3: Financial records        → images 00210–00420
```

Image sequence numbers continue across folders and never restart at `00001` for a later folder. If all files are later gathered from every unit directory and sorted by filename, they remain in the physical order of the box.

#### Keeping folder boundaries reliable

Because folders carry no permanent barcode, the greatest risk is an image landing in the wrong folder. The following controls apply to every container-level box:

1. **Unit slips:** the Library (or the vendor, from the locked inventory) prints a non-adhesive unit slip for each folder showing the box barcode, unit number, folder title, and a scannable code. The slip sits in front of its folder and travels with it to any capture station (Section 8.4).
2. **Folder cover capture:** unless the project plan says otherwise, the first image of each unit is the folder's front cover or label, so the folder identity is visible in the images themselves. This image is recorded with a `sequenceLabel` such as `"Folder cover"`.
3. **Boundary QC:** the vendor verifies the first and last image of every unit against the physical folder before packaging (Section 12.3).
4. **No reordering:** folders and their contents are captured in the order in which they are found. Staff and vendors must not reorganize folders, or move items between folders, to simplify capture.

#### Folders that are not digitized

Every folder in the box is listed on the inventory, including empty, restricted, or too-fragile folders, so the full box can be reconciled on return. Folders that will not be captured are marked `No` in the inventory's `[INFO] digitize` column and keep their unit number; no directory is created for them in the bag. A gap in the unit directories (for example, no `u004`) is therefore expected when the inventory says the folder was not digitized.

#### When to barcode folders instead

A folder receives its own barcode, and is packaged separately as a child digitization unit of the box, only in the situations listed in Section 5, Step 5: for example, different access restrictions, separate storage or routing, independent cataloging, or a box exceeding package limits. The decision is made by the Library when preparing the inventory. Digitization staff or vendors should not independently reorganize archival folders solely to reduce image counts.

### 7.3 Photographic Prints

For individually described or independently retrieved photographs, assign one barcode per photograph and apply it to the photograph’s enclosure.

One barcode may govern multiple captures of the same object, including:

- recto;
- verso;
- mount;
- sleeve;
- enclosure;
- caption;
- label; and
- associated detail views.

For photographic groups that are not item-level described, digitize the box at container level and treat each folder, envelope, or packet as a unit.

Every print, under its own barcode or inside a box, follows one filename rule: the print receives one five-digit number, and each capture adds `_r` (recto) or `_v` (verso) after that number. The side is also recorded in the JSON sidecar (`source.sequence.side`):

```text
33433123456789_00001_r_pres.tif               ← single print under its own barcode, recto
33433123456789_00001_v_pres.tif               ← same print, verso

data/u002/33433111111111_00127_r_pres.tif     ← print 127 in a box, recto
data/u002/33433111111111_00127_v_pres.tif     ← print 127, verso
data/u002/33433111111111_00128_r_pres.tif     ← print 128, recto
```

Because the number comes before the side, files sort in physical order and the two sides of each print stay together.

The project plan should state whether access and repository objects will be created:

- per photograph;
- per folder;
- per packet; or
- per box.

### 7.4 Negatives, Transparencies, and Slides

#### Sheet-film and glass negatives

Assign one barcode per individually controlled negative or plate enclosure.

The same barcode governs every file made from the negative. Under the two-file transmissive model (Digital Asset Specifications, Section 5.2), one capture produces:

```text
[barcode]_00001_pres.tif     ← preservation file: raw, un-inverted negative
[barcode]_00001_prod.jph     ← production file: inverted positive
```

Do not assign separate barcodes to the negative and positive renderings. They are digital representations of the same physical source and share one sequence number. Filenames carry no `negative` or `positive` component; the role code identifies the rendering.

#### Roll film

Assign one barcode per physical roll or stable strip unit defined by the project.

Individual exposures are represented through sequence numbers rather than barcodes.

Cut strips housed in folders or sleeves inside an archival box follow the box under container-level digitization. Unless the project plan specifies whole-strip captures, each frame is captured separately and receives its own sequence number, in the order of the strips within the sleeve and the frames along each strip (following edge numbers where present). The `sequenceLabel` records the position, for example `"Strip 2, frame 4"` or `"Edge no. 14A"`.

#### Slides and transparencies

Natively positive slides and transparencies follow the same two-file deliverable (`pres`, `prod`), without inversion, and the same filename structure as all other materials.

For large slide collections, the digitization unit may be:

- an individual slide;
- a slide page;
- a tray;
- a box;
- a photographer-defined group; or
- another stable arrangement unit.

The project must define the selected level before barcoding begins. Item-level barcoding should be used when individual slides are already described, retrieved, or expected to become separate repository objects. Group-level barcoding may be more practical for large, minimally processed collections.

### 7.5 Microfilm

Assign one digitization-unit barcode per physical microfilm reel.

Do not assign new physical barcodes to pamphlets, issues, volumes, or other intellectual units contained within the same reel unless they are physically separated carriers.

When a reel contains several intellectual works:

```text
33433555554444/
└── data/
    ├── u001/
    ├── u002/
    └── u003/
```

The reel retains one barcode and one BagIt bag.

Internal unit membership is represented through:

- `unitIndex`;
- `unitTitle`;
- `u###` directories; and
- absolute sequence numbers that never reset across the reel.

### 7.6 Oversized and Flat Materials

Assign one digitization-unit barcode per independently controlled map, poster, broadside, drawing, or other oversized object.

Apply the barcode to:

- the object’s folder;
- a polyester sleeve;
- a portfolio;
- a wrapper; or
- another approved enclosure.

A flat-file drawer, portfolio, or transport folder may also receive a separate container barcode.

Do not apply the barcode directly to the image surface, verso, mount, or backing unless specifically approved.

### 7.7 Mixed-Format Boxes and Folders

Mixed-format boxes are digitized at container level like any other archival box. A single folder may hold, for example, a theater program, a contact sheet, and strips of 35mm negatives from the same shoot. The folder remains **one unit**; the formats are distinguished image by image.

#### One folder, many formats

Each image's JSON sidecar records the physical object that image actually shows in `source.object`, not the box or the folder. Typical mappings:

| Content found in the folder | `source.object.type` | `source.object.format` | Notes |
|---|---|---|---|
| Letters, loose programs, flyers, clippings | `reflective textual and graphic` | `loose paper` | One number per sheet, with `_r` and `_v` for its sides; capture the verso when it carries content. |
| Stapled or sewn programs and pamphlets | `reflective textual and graphic` | `bound volume` | Capture as page openings in reading order. |
| Prints, contact sheets, proof sheets | `reflective photographic` | `photographic print` | Capture the verso when it carries stamps, captions, or annotations. |
| 35mm or other roll-film negative strips | `transmissive photographic` | `black-and-white negative` or `color negative` | One capture per frame unless the project plan specifies whole-strip captures; two-file deliverable. |
| Slides or transparencies | `transmissive photographic` | `mounted slide` or `color transparency` | Two-file deliverable. |
| Sheet-film negatives in sleeves | `transmissive photographic` | `black-and-white negative` or `color negative` | One capture per sheet. |
| Folder cover or label | `reflective textual and graphic` | `loose paper` | Normally the first image of the unit. |

Each image follows the technical specification for its own format in the Digital Asset Specifications (resolution, bit depth, color, and file set). A folder can therefore contain both two-sided reflective captures and two-file transmissive captures.

#### Capture order and sequence numbers

- Content is captured in the order in which it lies in the folder. Related items, such as a contact sheet and the negatives it was printed from, are not regrouped.
- Sequence numbers record that physical order across the whole box. A vendor may capture a folder's negatives at a film station and its paper at a copy stand, but final sequence numbers are assigned at packaging so that, sorted by filename, the images follow the folder's physical order.
- The `sequenceLabel` identifies each image in plain language, for example `"Program, page 3"`, `"Contact sheet 1, verso"`, or `"Strip 2, frame 4"`.

#### Calibration targets for mixed folders

Targets are captured as separate images per session, per batch for each material type/format, and whenever the capture setup changes; they are never captured inline with collection images unless the project SOW requires it (Digital Asset Specifications, Section 2.5). A mixed folder captured at a copy stand and a film station therefore draws on more than one target. Each image's sidecar names the target for its own setup in `digitizationProcess.calibrationTarget`, and the batch target log lists the box barcode under every target used for it.

#### Loose material in the box

Material lying directly in the box rather than in a folder (for example, a single oversized print or a bundled set of programs) is listed as its own unit in its physical position, with `unit_type` `item` or `packet`.

#### Routing inside the vendor facility

When part of a folder must go to another capture station, its unit slip travels with it, and the material is returned to the same folder, in the same order, before the box is packaged. If material cannot be returned to its folder before packaging (for example, nitrate negatives that must be stored separately), it must be barcoded and packaged separately (Section 5, Step 5).

### 7.8 Packaging an Archival Box

An archival box digitized at container level is delivered as one BagIt bag named by the box barcode:

```text
33433222333444/                                 <-- Box barcode
├── bagit.txt
├── bag-info.txt
├── manifest-md5.txt                            <-- Covers every file in every unit directory
└── data/
    ├── u001/                                   <-- Folder 1: Correspondence, 1948
    │   ├── 33433222333444_00001_pres.tif       <-- Folder cover
    │   ├── 33433222333444_00001_pres.json
    │   └── ...
    ├── u002/                                   <-- Folder 2: Programs, 1948
    │   └── ...
    └── u003/                                   <-- Folder 3: Photographs and negatives
        ├── 33433222333444_00127_r_pres.tif     <-- Contact sheet 1, recto
        ├── 33433222333444_00127_v_pres.tif     <-- Contact sheet 1, verso (same number)
        ├── 33433222333444_00141_pres.tif       <-- Strip 2, frame 4: raw negative
        ├── 33433222333444_00141_prod.jph       <-- Strip 2, frame 4: inverted positive
        └── ...                                 <-- One JSON sidecar per file, as above
```

Every JSON sidecar in the bag includes:

| Sidecar field | Value |
|---|---|
| `identifiers.barcode` | The box barcode |
| `source.packagingLevel` | `container` |
| `source.sequence.unitIndex` | The folder's unit number from the inventory (matches the `u###` directory) |
| `source.sequence.unitType` | `folder`, `envelope`, `sleeve`, `packet`, `item`, or `other` |
| `source.sequence.unitTitle` | The folder title from the inventory |
| `source.sequence.unitIdentifier` | The division's own number for the folder or item (for example, the finding-aid folder number or a negative number), when the inventory supplies one |
| `source.sequence.unitAspaceComponentId` | The folder's ArchivesSpace archival-object identifier, when the inventory supplies one |
| `source.sequence.sequenceNumber` | The number in the filename: the image's position in the box for pages and frames, or the object's number for flat objects |
| `source.sequence.side` | `r` or `v`, matching the filename, when the image shows one side of a flat object |
| `source.object` | The format of the object shown in this image (Section 7.7) |

Sample sidecars: [negative frame in a folder](/digital-imaging-resources/templates/sample_archival_box_negative_sidecar.json) and [contact sheet verso in a folder](/digital-imaging-resources/templates/sample_archival_box_contact_sheet_sidecar.json).

Calibration target images are not placed in the box's bag. They are delivered once per delivery batch in the separate target bag (`[project_code]_[batch_id]_targets/`), and each sidecar's `calibrationTarget` names the target image for its capture setup (Digital Asset Specifications, Section 7.6).

Package limits are 999 units and 99,999 images per box. Boxes that would exceed either limit are handled under Section 5, Step 5.

## 8. Barcode Placement and Labeling

### 8.1 General Placement Rules

Barcode labels should:

- remain visible without disturbing the collection object;
- be placed consistently across a project;
- include the human-readable 14-digit number;
- avoid seams, folds, fasteners, edges, and curved surfaces;
- avoid existing descriptive labels and annotations;
- remain scannable when the unit is packed normally;
- be applied to the enclosure body rather than a removable lid when practical; and
- be tested with the intended scanner after application.

### 8.2 Recommended Placement Zones

These zones are proposed starting points and require confirmation from Collection Management and Conservation.

| Housing | Recommended placement |
|---|---|
| Archival record box | Short end of box body, upper-right area, clear of existing box label |
| Manuscript folder | Exterior front, upper-right area, below or beside the descriptive label |
| Envelope | Exterior front, upper-right area |
| Four-flap enclosure | Exterior front panel, away from folds |
| Photograph sleeve | On a separate backing card, envelope, or approved label area—not over the image |
| Book box or phase box | Exterior front or spine-facing panel |
| Microfilm box | Exterior face visible during normal handling |
| Glass-plate enclosure | Exterior of four-flap enclosure or box |
| Map folder or portfolio | Exterior upper-right area, clear of title and call-number information |
| Slide page or tray | Stable label area on the page, tray, or associated divider |

### 8.3 Label Materials

The Library should adopt approved label stock for at least three application categories:

1. folders and box-board;
2. approved book covers or book enclosures; and
3. plastic, metal, or other non-paper housings.

One adhesive and label stock should not be assumed safe or effective for every surface.

Final material specifications should be reviewed by Conservation and Collection Management before implementation.

### 8.4 Temporary Barcode Control Sheets

For vendor digitization, each digitization unit should also receive a removable **barcode control sheet** or lead card when practical.

The control sheet may include:

- scannable barcode;
- human-readable barcode;
- collection title;
- box and folder number;
- item or unit title;
- expected sides or sequence;
- special handling notes;
- restriction flags; and
- project code.

The control sheet should be placed at the beginning of the digitization unit and used by the vendor to initialize production tracking.

Unless specifically required as documentation, the control sheet should not be delivered as a preservation or production image.

#### Unit slips for container-level boxes

Under container-level digitization, each folder or other unit receives a **unit slip** in addition to the box's control sheet. A unit slip:

- is printed on non-adhesive, chemically stable paper approved by Conservation, in a color or layout that stands out from collection material;
- shows the box barcode, unit number (for example, `u003`), unit type, and folder title, with a scannable code encoding the box barcode and unit number;
- is placed in front of its folder and travels with the folder to any capture station; and
- is removed, and every slip accounted for, before the box is returned.

Unit slips are generated from the locked inventory, either by the Library before shipment or by the vendor at intake. They are not permanent labels and must never be adhered to a folder.

## 9. Recording Barcodes and System Responsibilities

The final institution-wide system of record may vary by collection type. This policy should therefore establish a minimum cross-system model without requiring one application to solve every use case immediately.

### 9.1 Cataloged Items in Sierra

For cataloged books and other item-level materials, the digitization-unit barcode should be recorded in the applicable Sierra item record when Sierra is the authoritative physical-item system.

The project inventory should also include:

- Sierra bibliographic identifier;
- item record identifier, where available;
- call number;
- division;
- title; and
- current location.

### 9.2 Archival Containers in ArchivesSpace

ArchivesSpace should be used for top-container barcodes where boxes, reels, trays, portfolios, or similar containers are represented as top containers.

Under container-level digitization, the digitization-unit barcode is the box's top-container barcode, which ArchivesSpace already records. Folders are linked through their archival-object identifiers on the inventory and in each sidecar (`unitAspaceComponentId`), without new barcode records.

A local decision is still required for recording folder-level or item-level digitization barcodes when those units do not correspond to ArchivesSpace top containers, for example folders barcoded as exceptions.

Possible implementation options for review include:

- a local structured field;
- a user-defined field;
- an external identifier;
- a linked digital-preparation record;
- a controlled project registry keyed to the ArchivesSpace component URI; or
- a future collections-management integration.

### 9.3 SPEC

Because SPEC is expected to be deprecated, new barcode policy should not depend on SPEC as the sole authoritative system.

Existing SPEC identifiers and records may be retained and crosswalked where needed, but the future workflow should remain functional without new SPEC development.

### 9.4 Interim Barcode Registry

Until a durable institution-wide system is selected, the Library should maintain a controlled barcode registry for image digitization.

The registry may initially be a governed table, database, or standardized project spreadsheet, provided that:

- barcode issuance is controlled;
- duplicate values are prevented;
- changes are auditable;
- parent-child relationships are retained;
- system record identifiers are included; and
- the registry can export the vendor inventory format.

The project inventory sent to the vendor is a production manifest, not necessarily the permanent system of record.

## 10. Minimum Barcode Metadata

Each barcode record should include the following fields.

| Field | Requirement | Description |
|---|---|---|
| `barcode` | Required | Unique 14-digit Library barcode |
| `barcodeRole` | Required | `container`, `digitizationUnit`, or `containerDigitizationUnit` (a box digitized at container level) |
| `parentBarcode` | Conditional | Barcode of the containing box, tray, portfolio, or other parent |
| `divisionCode` | Required | Responsible Library division |
| `collectionId` | When available | Collection-level identifier |
| `bnumber` | When applicable | Sierra bibliographic identifier |
| `classmark` | When applicable | Call number or classmark |
| `aspaceComponentId` | When applicable | ArchivesSpace component or record identifier |
| `title` | Required | Human-readable title or unit description |
| `containerType` | Required for containers | Box, tray, portfolio, reel box, etc. |
| `unitType` | Required for digitization units | Volume, folder, print, reel, negative, plate, fiche, etc. |
| `boxNumber` | When applicable | Existing collection box number |
| `folderNumber` | When applicable | Existing folder number (for barcoded folders; for container-level boxes, folder numbers are recorded per unit on the inventory) |
| `location` | Required | Current physical location |
| `systemOfRecord` | Required | Sierra, ArchivesSpace, SPEC, barcode registry, or approved alternative |
| `systemRecordId` | When available | Persistent system identifier or URI |
| `projectCode` | Required for project work | Digitization project identifier |
| `barcodeStatus` | Required | Active, replaced, missing, damaged, cancelled, or other controlled status |
| `dateAssigned` | Required | Date barcode was assigned |
| `assignedBy` | Required | Staff member or unit responsible |
| `notes` | Optional | Exceptions, restrictions, condition, or handling notes |

Folders digitized as units of a container-level box are not barcode records. Their identity (unit number, unit type, title, and ArchivesSpace archival-object identifier) is recorded on the vendor inventory, one row per folder, and carried into each JSON sidecar.

## 11. Vendor Inventory Requirements

Before shipment, the Library must provide the vendor with an inventory that:

- includes every digitization-unit barcode;
- identifies parent container barcodes;
- distinguishes container records from digitization-unit records;
- states the expected digitization granularity;
- records box, folder, volume, reel, or item designations;
- provides titles and collection identifiers;
- identifies known multi-unit physical items;
- for container-level boxes, lists every folder or other unit in physical order, one row per unit, with its unit number, unit type, title, ArchivesSpace identifier where available, the formats it contains, and whether it is to be digitized;
- flags restricted or fragile materials;
- identifies expected file roles;
- defines expected sequence behavior; and
- includes any approved exceptions.

The vendor must reconcile the physical shipment against the inventory before production begins.

## 12. Quality-Control Requirements

### 12.1 Pre-Shipment QC

The Library should verify 100% of assigned barcodes for:

- uniqueness;
- correct number length and format;
- scan readability;
- correct placement;
- correct physical association;
- correct barcode role;
- parent-child relationship;
- system or registry entry;
- inventory inclusion;
- consistency between human-readable and encoded values; and
- absence of duplicate or conflicting active barcodes.

### 12.2 Vendor Intake QC

At intake, the vendor should verify:

- every expected container was received;
- every expected digitization unit was received;
- each barcode scans successfully;
- barcode values match the inventory;
- parent-child relationships match the physical packing;
- no unit contains an unexpected duplicate barcode;
- no expected barcode is missing; and
- any discrepancy is reported before production.

### 12.3 Production QC

The vendor should validate that:

- filenames begin with the digitization-unit barcode;
- the barcode in each JSON sidecar matches the source unit;
- file roles and naming structures are correct;
- unit boundaries have not caused sequence resets;
- for container-level boxes, every unit marked for digitization has a matching `u###` directory, no unit directory exists for a folder marked not to digitize, and the first and last image of every unit match the physical folder;
- each image's `source.object` records the format actually captured;
- no container barcode was mistakenly used in place of a child digitization barcode;
- no temporary vendor identifier appears as the Library barcode; and
- all assets remain associated with the correct physical unit.

### 12.4 Return QC

Upon return, the Library should confirm:

- all containers and digitization units were returned;
- the physical hierarchy matches the outgoing inventory;
- for container-level boxes, every folder listed on the inventory, including folders marked not to digitize, is present in its original order, and all unit slips have been removed;
- barcode labels remain present and legible;
- no barcodes were altered or replaced without authorization;
- rehousing or unit changes are documented;
- the digital packages correspond to the expected digitization-unit barcodes; and
- all exceptions and rework items are resolved or tracked.

## 13. Exceptions

Any departure from these recommendations should be documented in the project scope or barcode plan.

Common exceptions may include:

- extremely high-volume slide or aperture-card collections;
- unprocessed collections lacking stable folder structure;
- materials that cannot safely receive or retain an enclosure;
- objects with pre-existing identifiers that cannot be replaced;
- externally owned or borrowed materials;
- items requiring conservation before labeling;
- one physical carrier containing unusually complex intellectual structure;
- folders within a container-level box that must be barcoded and packaged separately (Section 5, Step 5); and
- projects where repository constraints require a different digital-object level.

An exception record should state:

- the affected collection or project;
- the standard rule being modified;
- the approved alternative;
- the responsible approver;
- the metadata and packaging implications; and
- the duration of the exception.

## 14. Roles and Responsibilities

| Role | Proposed responsibility |
|---|---|
| Curatorial or collection owner | Confirms intellectual units, titles, restrictions, and access expectations |
| Archival processing or cataloging | Confirms descriptive hierarchy and system-record relationships |
| Collection Management | Approves housing, physical handling, and label placement |
| Conservation | Approves label stock, adhesives, direct application, and fragile-material procedures |
| Digitization program | Defines digitization units, file/package implications, inventory requirements, and vendor instructions |
| Barcode assignment staff | Issues, applies, scans, and records barcodes |
| Metadata or systems staff | Defines registry fields, system mappings, validation rules, and exports |
| Vendor | Reconciles barcodes at intake and preserves identity throughout production |
| Repository or DAMS staff | Confirms barcode use supports ingest and digital-object relationships |

## 15. Required Project-Level Barcode Plan

Every image-digitization project should complete a barcode plan before large-scale preparation begins.

The plan should identify:

1. the physical material types included;
2. the proposed container level;
3. the proposed digitization-unit level, including which boxes will be digitized at container level;
4. whether any child barcodes are required;
5. where each barcode role will be recorded;
6. who will issue, apply, and quality-check the labels;
7. the approved label stock and placement;
8. any material requiring Conservation review;
9. the expected relationship between barcodes and digital packages;
10. treatment of internal intellectual units and of folders within container-level boxes, including whether folder covers are captured and whether negative strips are captured frame by frame or whole;
11. expected shipment and return reconciliation;
12. known exceptions; and
13. the pilot sample used to test the approach.

## 16. Pilot and Approval Process

Before barcoding an entire collection, the project team should test the proposed model on a representative sample.

The pilot should include, where applicable:

- one simple item, such as a bound volume;
- one foldered archival box digitized at container level, including at least one folder marked not to digitize;
- one photographic group;
- one negative or transparency format;
- one multi-unit microfilm reel;
- one oversized or fragile object; and
- one mixed-format box at container level, with at least one folder that combines paper, photographic prints, and roll-film negatives.

The pilot should test:

- barcode level;
- label placement;
- scan readability;
- inventory structure;
- parent-child relationships;
- vendor intake;
- filename and BagIt generation;
- JSON-sidecar mapping, including unit fields and per-image formats in container-level bags;
- folder-boundary accuracy and unit-slip handling;
- QC reporting; and
- physical return reconciliation.

The barcode plan should be revised after the pilot and approved before full production.

## 17. Implementation Roadmap

### Phase 1: Policy Review

Circulate this draft to:

- Collection Management;
- Conservation;
- Archival  Processing;
- Cataloging;
- Sierra stakeholders;
- ArchivesSpace stakeholders;
- Digital Imaging Services;
- Metadata Services Unit;
- curatorial divisions; and
- Procurement or vendor-management staff.

The review should focus on gaps, unacceptable risks, system constraints, and format-specific exceptions.

### Phase 2: Establish Barcode Governance

Define:

- who controls barcode issuance;
- which barcode ranges are approved;
- whether container and digitization-unit barcodes use the same number pool;
- how duplicate prevention is enforced;
- how replacements are handled;
- how cancelled numbers are retained; and
- who owns the interim registry.

### Phase 3: Define System Mappings

Document how the minimum barcode metadata maps to:

- Sierra;
- ArchivesSpace;
- SPEC during transition;
- the interim barcode registry;
- the vendor inventory spreadsheet;
- the JSON sidecar; and
- the preservation or access repository.

### Phase 4: Approve Physical Application Standards

Conservation and Collection Management should approve:

- label stock;
- adhesives;
- label dimensions;
- print quality;
- placement zones;
- direct-application exceptions;
- barcode-control sheets; and
- rehousing requirements.

### Phase 5: Pilot

Select one or more representative projects and test the full workflow from barcode assignment through digital delivery and physical return.

### Phase 6: Publish Operational Instructions

Convert the approved policy into:

- a concise staff decision tree;
- illustrated placement instructions;
- a barcode-registry data dictionary;
- a pre-shipment QC checklist;
- a vendor intake checklist; and
- project-specific barcode-plan templates.

## 18. Questions Requiring Institutional Decision

The following issues should be resolved during stakeholder review.

1. **System of record:** Where should folder-level and item-level digitization barcodes be permanently recorded when Sierra and ArchivesSpace do not provide a natural item record?
2. **Barcode issuance:** Which team owns the barcode number pool and prevents duplication?
3. **Container-level scope:** Should container-level digitization be the default for all archival boxes, including those digitized in-house, or only for vendor projects?
4. **Pre-existing barcodes:** When may an existing container or item barcode be reused as the digitization-unit barcode?
5. **ArchivesSpace representation:** How should the relationship between a container-level digital package, its units, and ArchivesSpace archival objects be recorded, and should digital objects be linked at box or folder level?
6. **Repository object level:** Can the future DAMS or repository present each unit of a container-level package (for example, each folder) as its own object or sub-object?
7. **High-volume exceptions:** What is the threshold at which individual barcoding becomes impractical for slides, aperture cards, photographs, or negatives?
8. **Label application:** Which surfaces and label materials are approved by Conservation?
9. **Staffing:** Which staff group will barcode, scan, record, and quality-check materials before shipment?
10. **Backlog:** Will this policy apply only to new vendor projects or also guide retrospective normalization?
11. **Barcode control sheets:** Should lead sheets be mandatory for every digitization unit or only for selected formats?
12. **Vendor discovery:** What should happen when a vendor finds previously unidentified intellectual units or physical subdivisions?
13. **Mixed-format routing:** Are there formats (for example, nitrate film) that must always leave their folder and be barcoded separately, rather than being returned to the folder before packaging?
14. **Restricted content:** Can one barcode package contain both restricted and unrestricted content, or must those units be separated?
15. **Replacement policy:** How should missing, damaged, or duplicated barcode labels be replaced and documented?
16. **Unprocessed boxes:** For boxes without folder-level description, who assigns unit numbers and titles from the physical folders, and how are they updated when the collection is later processed?
17. **Folder covers:** Should a capture of each folder's cover or label be required for every container-level box, or only when the folder carries annotations?

## 19. Proposed Default Rules for Initial Adoption

Pending broader review, the following rules are recommended as an initial institutional baseline:

1. Use one digitization-unit barcode per physical volume, reel, individually enclosed photograph, negative, plate, map, or comparable stable unit.
2. Digitize archival boxes at container level: the box barcode is the digitization-unit barcode, and each folder is delivered as a `u###` unit inside the box's single bag.
3. Do not barcode folders, sheets, or strips within a container-level box; list every folder on the inventory in physical order instead. Barcode a folder only for the exceptions in Section 5, Step 5.
4. Use the digitization-unit barcode for filenames, JSON sidecars, BagIt roots, QC, and ingest. For barcoded children, this is the child barcode, not the parent container barcode.
5. Maintain parent-child relationships in the barcode registry and vendor inventory, and folder-to-unit relationships on the inventory.
6. Apply labels to housings rather than directly to original materials.
7. Do not create separate barcodes for rectos, versos, pages, frames, derivatives, or the raw-negative and inverted-positive files of one capture.
8. Retain one barcode for a multi-unit physical carrier such as a microfilm reel; express internal units through metadata and subdirectories.
9. Require all authoritative barcodes to be assigned and recorded by the Library before shipment.
10. Record the format actually captured in each image's sidecar, so mixed-format folders need no special packaging.
11. Pilot and document exceptions before large-scale production.

## 20. Recommended Supporting Documents

This policy should ultimately be accompanied by:

- **Barcode Decision Tree:** One-page staff guide for choosing the barcode level.
- **Barcode Placement Guide:** Illustrated format-by-format placement instructions.
- **Barcode Registry Data Dictionary:** Required fields, controlled values, and validation rules.
- **Project Barcode Plan Template:** Project-level decisions, responsibilities, and exceptions.
- **Unit Slip Template:** Printable slips generated from the inventory for container-level boxes.
- **Pre-Shipment Barcode QC Checklist:** 100% validation steps before packing.
- **Vendor Barcode Intake Checklist:** Reconciliation and discrepancy-reporting requirements.
- **Replacement and Exception Procedure:** Rules for damaged, missing, duplicate, or superseded labels.
- **System Mapping Appendix:** Sierra, ArchivesSpace, SPEC, registry, inventory, and repository crosswalks.
