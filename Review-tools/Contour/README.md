# Threadline Contour

**At the same 720 review cards on the main grid, Contour surfaces 116 known ID disagreements in 1,348 link checks. Span surfaces 116 in 1,375.** They find different links. On the earlier 11 meshes, Contour falls behind by three disagreements at equal card capacity. Keep Saddle as the default. Use Contour for a second view of sharp bends.

[Offline review desk](Desk.html) · [18 case comparisons](index.html) · [All budgets](metrics.csv) · [Case data](cases.csv) · [Attribution](../Relay/DATA.md)

This January 1 follow-up leaves the December release intact. Download the HTML files and open them locally. Start with the desk to hide the reference. Choose **Contour (1,348 links)** to try the shorter queue. Save decisions as CSV before closing the tab. The separate case viewer reveals the reference and shows how it changes with a small displacement. No surface edits are made.

## What changed

Contour looks for a link whose direction differs from nearby parallel steps. It compares the bend and predicted visibility with a three-step neighborhood on the same mesh, penalizes stretching and adds a small local contrast adjustment to Span. Large, well-supported bends can move into review even when Span ranked them low. Grid geometry and CT predictions suffice at inference. The score has no absolute probability interpretation.

The original 16 cases were selected because earlier methods missed them. Span recovered 13. Contour keeps those 13 and moves the downward link at row 232, column 48,539 from rank 8,579 to 1,011. Two horizontal links remain outside at ranks 14,255 and 10,284. These 16 were used during development. Across the entire main grid, Contour still misses 145 of 262 known disagreements at 1,375 reviews. The two new detections displace one previous detection.

## Results at the same number of links

Each result lists different IDs / same IDs / unknown. IDs refer to the nearest annotated voxels at the endpoints. An ID difference suggests a possible jump. A match is an imperfect proxy for a false alarm. Unknown links are unscored. This comparison has no independent physical adjudication.

| Scroll 1 comparison | Eligible links | Reviews | Span | Contour |
|---|---:|---:|---:|---:|
| Main grid | 85,545 | 1,375 | 116 / 868 / 391 | 117 / 862 / 396 |
| Earlier 11 meshes | 51,498 | 828 | 48 / 545 / 235 | 48 / 540 / 240 |
| Earlier seven meshes | 4,641 | 75 | 18 / 38 / 19 | 18 / 38 / 19 |
| Calibration | 15,982 | 257 | 24 / 187 / 46 | 24 / 187 / 46 |
| Nine meshes | 24,224 | 389 | 31 / 247 / 111 | 31 / 245 / 113 |
| Further seven meshes | 6,254 | 101 | 3 / 77 / 21 | 4 / 77 / 20 |
| Six extra meshes | 1,107 | 18 | 0 / 13 / 5 | 0 / 13 / 5 |
| Artificial diagonals | 17,288 | 278 | 26 / 178 / 74 | 27 / 176 / 75 |

The first six comparisons informed development across many candidate formulas and weights. One extra hit on the main grid accompanies six fewer matching alerts and five additional unknowns. At just 428 reviews Contour trails Span 45 to 46. On the 11 meshes it gains one and loses one at 828 reviews. Never pool these overlapping grids as independent observations.

For the last two rows we saved the predictions and [plan](Plan.md) before looking up the new link answers. The [local hashes](seal.json) record the files and have no independent timestamp. Both sets reuse familiar regions and annotations. We required more than five native voxels between candidate midpoints and earlier comparison positions, retaining the full grid for context. This permits shared endpoints and overlapping CT footprints.

* The six extra meshes cover 13 regions with 373 known matches and 734 unknowns. The lack of known differences rules out a recall estimate.
* The diagonal stress test uses real endpoints on the previous 11 meshes but connects opposite corners of complete cells. This changes spacing and direction. Of 72 known differences, Passage found 28, Saddle and Contour 27 each, and Span and Relay 26 each. These data cannot establish performance on a new scroll.

## Review effort

A card groups selected links that meet at a single vertex using a minimum vertex cover. One still makes a decision per link. Span uses 720 cards for 1,375 links and Contour uses 733. With the same 720-card limit Contour reviews 1,348 links, retaining 14 difficult cases with 116 differences, 845 matches and 387 unknowns. Two disagreements enter and two leave relative to Span. The earliest 116th detection comes at 1,370 links for Span versus 1,348 for Contour. The corresponding card counts are 717 and 720. Neither count measures actual time.

The earlier 11 meshes illustrate the cost of dispersed alerts. At 451 cards Span reaches 48 disagreements and Contour 45. The same-card analysis was added after seeing the results. Each method uses the longest ranked prefix within the card limit set by Span at the primary link budget. The equal-hits analysis stops at the same number of differences as Span at the primary budget, omitting grids with zero hits. Both comparisons measure gains and losses relative to that primary Span selection.

## How sensitive are the answers?

After scoring, we compared the eight corner voxels around each endpoint. We integrated exact volumes for uniform translations up to half a voxel in each axis, first shifting the pair together, then shifting each endpoint independently. The verifier compares the exact integrals against 200,000 simulated shifts per case and mode for the three original Span misses. It also reconstructs every nearest-voxel answer. Only within-link equality codes are preserved in the corner files. The 49 discrete comparisons in the viewer use a separate one-voxel neighborhood.

| Row and column | Rank in Contour | Same | Different | Unknown |
|---|---:|---:|---:|---:|
| 232, 48539 | 1,011 | 2.85% | 97.15% | 0% |
| 231, 66844 | 14,255 | 34.73% | 65.27% | 0% |
| 222, 66073 | 10,284 | 21.80% | 69.83% | 8.37% |

These percentages measure the volume of shared shifts producing each label. They do not estimate the probability of a real defect. Both misses remain counted. The no-match field in the metrics includes cases with some unknown shifts. Expected counts sum the different-ID fractions across all selected links, including those initially unscored.

## Run locally

Keep the adjacent Span and Relay directories. Use fresh output names and a new Python environment.

~~~sh
python -m pip install -r ../Relay/source/requirements.txt
python -B verify.py
python -B review.py ../Relay/seam.npz new.html new.csv 100 --short 90
~~~

The verifier replays archived CT features, reruns the two new rankings against the saved scores, checks the local seal and reconstructs the metrics. The review command runs CT inference and exports ranks for all links. The optional shorter queue shares the Contour ranks. Use a single rectangular grid per input. Supply an NPZ containing an even-sized native uint8 ZYX crop named ct and an N by 9 table named tab with local XYZ endpoints, grid row, column and a horizontal flag (0 down, 1 across). Use unique links, 8–34 voxel spacing and a nine-voxel margin. Crop boundaries and normalization across eligible links can affect rankings.

Research scripts document sample construction and require the original caches and development paths. Source code uses the [MIT license](../Relay/source/LICENSE). Modified EduceLab-Scrolls data, copyright EduceLab / University of Kentucky, are used for noncommercial research with separate [data terms and full citations](../Relay/DATA.md). Changes include sampling, reslicing, transformed grid coordinates, within-link recoding and score generation. OpenAI Codex assisted with development, testing and documentation.
