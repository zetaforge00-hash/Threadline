# Threadline Guard

Research build · December 23, 2026

[Download the complete library](https://github.com/zetaforge00-hash/Threadline/releases/download/v0.2.0/threadline-guard-v0.2.0.zip) · [Inspect B36](https://github.com/zetaforge00-hash/Threadline/releases/download/v0.2.0/Guard-B36.html) · [Evaluation plan](Protocol.md) · [Results](summary.csv) · [Export checks](exports.csv)

**The original tool could cross an apparent void even when the mesh geometry looked acceptable. Guard leaves unsupported parts open.** It keeps the original candidate coordinates wherever it proposes a point. Its contribution is selective repair. It does not solve wrong-sheet identification.

## Inspect a case

Unzip the full library and open `index.html` locally in Chrome or Edge. Start with B36-01 on PHerc0814. The old surface passed through a region where two acquisitions had weak signal. Guard withholds 105 of 150 proposals there, including vertex 113. All 29 low-signal points from the second acquisition fall among the withheld points. This example informed development.

Switch the left panel between the old proposal, thin plate and native VC3D Inpaint. Both panels show the same XY section above and the flattened surface below. Move the slider and inspect several levels. Amber marks proposed geometry and cyan marks measured geometry. Red areas stay open. A gap may be an intentional omission, a tracking failure, a physical break or some combination. Leave it open when a continuous sheet cannot be followed.

Only explicitly included points can be exported. Decisions last for the current tab. Export makes a separate ZIP with XYZ TIFFs, a change mask, metadata and a review log. Keep the original and any extra channels or application metadata. These are experimental working copies. No choices have been made on behalf of a human reviewer.

## The main test

Of the original 367 geometry-qualified gaps, 75 were used in the earlier raw CT study. All 292 remaining gaps were checked. One, J03-12, had 12 zero-valued peak readings inside the gap and seven on the rim. The fifth percentile of its reference rim was zero. The case was excluded from scores and blocked from export. All 291 other gaps had usable second-scan probes, totaling 14,591 candidate points across 33 source meshes. The scans and meshes were familiar, and prior m7 surface scores existed for some of the same gaps. These are new raw signal measurements, with no independent human labels.

A weak point has a lower local maximum CT intensity than the fifth percentile of the observed rim, calculated separately in each acquisition. This measure is sensitive to local contrast, compression and registration. It can flag real material and miss a jump to a bright neighboring sheet. It does not establish that a point is physically incorrect.

| First-scan rule | Retained | Weak on rescan among retained | Weak fraction | Fully closed / partial / open gaps |
|---|---:|---:|---:|---:|
| Original proposal | 14,591 | 1,301 | 8.92% | 291 / 0 / 0 |
| Point warning alone | 13,260 | 403 | 3.04% | 41 / 250 / 0 |
| Guard | 7,805 | 80 | 1.02% | 7 / 278 / 6 |
| Keep only entire passing gaps | 234 | 0 | 0% | 7 / 0 / 284 |

Guard withheld 1,221 of the 1,301 points with weak rescan signal (93.9%). **The cost was 46.5% of all proposed points**, including 5,565 that did not test weak. Selecting the same number per gap uniformly at random would retain 543.49 weak points in expectation. The exact calculation sums retained count times the original weak fraction over gaps. Guard retained 80. This comparison controls for how many points the rule retained in each gap.

| Papyrus | Scored gaps | Points before / kept | Weak before / kept |
|---|---:|---:|---:|
| PHerc0814 | 154 | 9,348 / 4,927 | 874 / 45 |
| PHerc0500P2 | 64 | 1,032 / 542 | 108 / 3 |
| PHerc0009B | 73 | 4,211 / 2,336 | 319 / 32 |

Resampling source meshes within scrolls 20,000 times gave central 95% ranges of 51.2–55.9% for retention, 91.8–95.9% for the share of weak points withheld and 0.70–1.32% for the weak fraction among retained points. Equal weighting of the 32 source meshes with some points retained changed the weak fraction from 11.10% to 0.62%. Shared scan history limits interpretation.

On the 212 remaining cases with a matched m7 volume and some points kept, within-gap surface agreement at the same retained vertex indices averaged 61.64% for VC3D, 66.85% for thin plate and 66.90% for Threadline. Across all 276 eligible cases including development cases, thin plate slightly led Threadline, 63.52% versus 63.34%. Guard selects points using Threadline, so selection can favor that method. **There is no demonstrated general lead in surface accuracy over thin plate.** The defensible result is that weak-signal regions can be withheld while preserving useful coverage.

## What changed after testing

The frozen first-scan masks, rule and protocol were hashed before scoring the 292 gaps. The reported scores above are unchanged. In the archived workbooks an additional review step removes 98 residual weak points across all 366 scorable cases, including the 75 earlier cases. It also removes 92 newly disconnected points. J03-12 contributes another 33 withheld points because of missing reference support. This leaves 10,238 proposals on the three original papyri. The final copies use rescan information. Do not score those copies on that same evidence as a fresh validation.

[Per-gap results](results.csv) · [Identical-index comparison](same-points.csv) · [Overlapping reasons](reasons.csv) · [Final decisions](export-policy.csv) · [Frozen hashes](frozen.json)

## Additional papyri and limits

The public inventory contained 59 PHerc prefixes, 19 with segment folders. Outside the original three papyri, 249 segment folders were surveyed. Of these, 18 lacked a matched standard mesh, 102 had only matched volumes outside the 7–10 µm physical scale used here, 108 had no qualifying gaps and 21 had eligible gaps. The search uses one matched standard mesh per segment, with compatible 0.05 mesh scale. It does not cover every historical scan or every type of damage.

| Additional papyrus | Gaps | Eligible gaps / retained points | Evidence |
|---|---:|---:|---|
| PHerc0139 | 2 | 2 / 12 | Separate 2.399 µm scan. All 40 registration distances reproduced. One of 18 original points tested weak and was withheld. Too small to generalize. |
| PHerc0172 | 122 | 84 / 1,473 | 36 geometry failures and two fully withheld gaps. The alternate volume has an identity transform and highly similar signal. Treat the 131 of 131 warnings withheld on that check as a consistency result only. |
| PHerc1447 | 103 | 54 / 883 | 36 incomplete crops, five out of bounds, eight fully withheld. Only a same-acquisition m7 comparison was available. Among 62 scored gaps, agreement averaged 49.0% for VC3D, 55.4% for plate and 56.6% for Threadline. |

Across all six papyri the survey examined 638 gaps. The workbooks allow review of 12,606 points in 497 gaps. The 59 files cover 61 meshes with two inventory-only records. Two workbooks have no exportable points. All 57 other workbooks passed an automated test selecting every allowed proposal. The upstream vesuvius 0.2.4 reader verified coordinates, masks, bounds and counts, including preservation of 7,070,721 measured coordinate triples. These checks do not include a full desktop VC3D import or expert review.

[Public inventory](coverage.csv) · [Segment disposition](additional-folders.csv) · [Workbooks](workbooks.csv) · [PHerc0139](PHerc0139.csv) · [PHerc0172](PHerc0172.csv) · [PHerc1447](PHerc1447.csv)

## Reproduce locally

From the `Guard/source` directory with Python and the listed dependencies, run the commands below. The workbooks need only a browser.

    python -m pip install -r requirements.txt
    python -m unittest -v test_guard
    python replay.py
    python build.py "input.tifxyz" "matching.zarr/1" "new-review.html" --scan "volume ID"

The replay checks the frozen files, saved masks, held-out intensity peaks and post-test exclusions. It does not download raw scans or rerun native VC3D. The generator runs the first-scan method and shows the original proposal and thin plate. The prebuilt workbooks also include recorded VC3D results. The generator expects the correct registered level-one Zarr v2 volume, 128-cube C-order uint8 chunks, uncompressed or Blosc, at factor two with half-voxel offset. Use --extra only for another chunk folder from that volume. Confirm coordinate system and orientation separately.

For each missing component of 9–160 points with a two-cell rim, the original solver proposes float32 coordinates. Guard checks 33 samples within four original voxels of each point. It checks three interior positions along each incident grid edge, enforces 8–34 voxel edge lengths and compares candidate face normals with baseline normals. Only points participating in complete quads connected by edges to measured quads survive. Codes in the saved masks are additive. Weak point, weak edge, length, orientation, connectivity, invalid rim and post-test veto use 1, 2, 4, 8, 16, 32 and 64 respectively.

Derived from Angelotti et al., [Vesuvius Challenge CT scans, meshes and predictions](https://scrollprize.org/data), with source-specific terms including [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/) where applicable. Processing includes coordinate transforms, interpolation, CT crops, surface rendering and masks. [Published VC3D algorithm](https://github.com/ScrollPrize/villa/blob/ee9198c85fc05b42505f98edf6a9703457fcb5d7/volume-cartographer/core/src/InpaintSurface.cpp) · [Second-scan object hashes](rescan-files.csv). The [MIT license](source/LICENSE) covers original code only. OpenAI Codex assisted implementation, testing and documentation. No organizer endorsement or independent human verification is claimed.

[Data credits, reuse and archive notes](../DATA.md)
