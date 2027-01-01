# Threadline Relay

**Start with [Desk.html](Desk.html)** after downloading the folder. It works offline. Keep Saddle as the default. Relay is an experimental ordering that found one extra difficult link on the original grid and lost one reference disagreement on the separate mesh test.

[Inspect 22 cases with reference labels](index.html) · [All budgets](metrics.csv) · [Cases](cases.csv) · [Transfer plan](Protocol.md) · [Data and credits](DATA.md)

## Grouping nearby alerts

The desk shows every flagged link exactly once within an ordering. Each card has one shared grid vertex. Cyan and amber brackets mark the endpoints. The large view is a central section through a link with two parallel views on either side. Mark each link independently. Decisions persist across ordering changes in the same tab. Save a CSV before closing. No geometry is modified. Open the case viewer separately if you want to see the reference labels.

| Sample | Links per queue | Saddle cards | Passage cards | Relay cards |
|---|---:|---:|---:|---:|
| Main grid | 1,375 | 738 | 751 | 708 |
| Transfer | 828 | 468 | 477 | 458 |

The grid connects vertices of opposite row-plus-column parity. A maximum bipartite matching and alternating paths yield a minimum vertex cover. Each link is assigned to a selected endpoint. The cover size equals the number of matched links, so no smaller set of shared-vertex cards covers all alerts. This changes navigation only. Reviewer time and accuracy have not been measured. The CSV of cards uses zero-based positions in each evaluated subset.

## What changed

The new detector extracts 128 CT features at each endpoint, including rounded and interpolated intensity, oriented density profiles and local structure. Training used labels in 31 other regions. One model estimates the chance that a vertex touches an ID disagreement and another estimates reference coverage. The coverage model can favor regions that resemble annotated areas. A third model for local boundaries was tested but excluded from the final score. Grid coordinates join neighbors. No identity map, case list, absolute position feature or reference trace enters inference.

Relay raises or lowers the Passage score by 15% of the clipped difference to the strongest neighboring link. A second term can raise priority when the incident model and both coverage estimates support it. See source/relay.py. The geometry stays fixed. No raw-volume surface extraction or proof of physical sheet identity is implied.

| Evaluation | Reviews | Passage changes / matches / unknown | Relay changes / matches / unknown |
|---|---:|---:|---:|
| Eight calibration regions | 257 | 24 / 189 / 44 | 26 / 185 / 46 |
| Main grid, 85,545 links | 1,375 | 109 / 873 / 393 | 110 / 872 / 393 |
| Seven previously examined meshes | 75 | 18 / 39 / 18 | 19 / 37 / 19 |
| Locked transfer, 51,498 links | 828 | 43 / 553 / 232 | 42 / 550 / 236 |

A change means that two known endpoint instance IDs disagree. Matching IDs are a proxy for false alarms. Unknown links cannot be scored. Of 262 known disagreements on the main grid, 152 remain outside the Relay queue. The group of 16 difficult cases is a narrower diagnostic. Passage caught seven and Relay caught eight. One extra case moved from rank 2,736 to 1,234 at row 225, column 66082, down one row. Its reference switches after a one-voxel change. All eight unresolved cases retain their original labels. In the full queue Relay added four disagreements and displaced three. At 109 hits Relay needed 1,365 reviews with 869 matches, versus Passage at 1,372 with 872.

**Selection matters.** The first model chosen using calibration alone found only 95 changes on the main grid. We rejected it, then compared many formulas on the familiar main, calibration and seven-mesh samples, including after viewing difficult cases. These results are retrospective. Stronger endpoint promotion reached 10 of 16 while reducing total hits to 98 and increasing matches to 915. We rejected that tradeoff.

## Separate mesh check

The transfer rule and sample were hashed locally before the scoring run. Original records and geometry are included. A local hash is an integrity check, not a third-party timestamp. CT samples and some mesh geometry had been used before. This test checks new link rankings within the same Scroll 1 regions and cannot establish generalization to another scroll.

For each of 41 cubes we chose the mesh with the most qualifying positions. Of 73,458 links on 11 meshes used for context, 51,498 had midpoints more than five native voxels from any previously scored midpoint in the two specified grids. This filter does not exclude shared voxels, coincident endpoints or common tracing histories. We fixed the predictions before loading endpoint IDs for this comparison. Of 170 changes, Relay detected 42 and Passage 43. At 43 hits Relay required 835 reviews with 555 matches, versus 823 reviews with 549 matches for Passage. The three fewer matching alerts at 828 reviews came with four additional unknowns and a lost hit.

As a follow-up, adding the 101 Relay-only alerts to Passage recovered four changes on the main grid, versus two for the next 101 Passage rows. On transfer, the 50 additional alerts included 36 matches and 14 unknowns. Neither extension found another change there. No supplemental queue is recommended for routine use.

## Run locally

Use a fresh Python environment and run from this folder. The example has 2,149 links with CT and candidate geometry only. The review command and desk command require new output names.

~~~sh
python -m pip install -r source/requirements.txt
python -B source/verify.py
python -B source/relay.py seam.npz priorities.csv 100
python -B source/desk.py seam.npz review.html 100
~~~

Use an even-sized uint8 ZYX volume named ct and an N by 9 array named tab in a single NPZ. The first six columns are local XYZ at the two endpoints. Supply row, column and horizontal flag, where zero is down and one is across. Provide unique links on a single complete mesh region, 8–34 voxels of spacing and nine voxels of margin. Cross-crop ranking can change when neighborhoods are incomplete.

The verifier checks the manifest, comparison lock and predictions, recomputes scores and reproduces the sample. It uses saved CT features for larger tables. main-review.csv and transfer-review.csv include reference values added after scoring. Their row indices refer to the original arrays before filtering. Research scripts preserve the development record and can require original workspace caches, upstream CT and earlier studies. The source folder contains the standalone tools.

Derived from EduceLab-Scrolls. See DATA.md for sources, attribution, changes and noncommercial terms. The MIT license covers original code. OpenAI Codex assisted implementation, testing and documentation.
