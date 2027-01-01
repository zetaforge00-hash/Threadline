# Threadline Span

**Five of the eight previously missed links entered the review queue on the original grid. Three remain outside.** The improvement did not carry over consistently to two additional groups of meshes. Keep Saddle as the desk default. Span and Bounded are optional comparisons.

[Open the offline desk](Desk.html) · [Inspect all 25 cases](index.html) · [Review counts](metrics.csv) · [Data and licensing](../Relay/DATA.md)

This January 1 follow-up uses Scroll 1 (EduceLab-Scrolls) and the [Relay models](../Relay/). It leaves the December release unchanged. Open the downloaded HTML locally. Desk.html shows CT only and lets you mark individual links. The separate case viewer shows endpoint labels for analysis. Nothing is sent from the desk. Decisions are held in memory within the tab and can be saved as a CSV.

## How the comparisons came out

Each cell gives the number of reference disagreements, matching-ID alerts and unknown links in that order. All methods have the same number of reviews within each row.

| Dataset | Links | Reviews | Relay | Span | Bounded |
|---|---:|---:|---:|---:|---:|
| Main grid | 85,545 | 1,375 | 110 / 872 / 393 | **116 / 868 / 391** | 111 / 863 / 401 |
| Previous 11 meshes | 51,498 | 828 | 42 / 550 / 236 | **48 / 545 / 235** | 45 / 545 / 238 |
| Previous seven meshes | 4,641 | 75 | 19 / 37 / 19 | 18 / 38 / 19 | 19 / 37 / 19 |
| Eight calibration regions | 15,982 | 257 | 26 / 185 / 46 | 24 / 187 / 46 | 26 / 184 / 47 |
| Additional nine meshes | 24,224 | 389 | 32 / 247 / 110 | 31 / 247 / 111 | 32 / 247 / 110 |
| Further seven meshes | 6,254 | 101 | 3 / 80 / 18 | 3 / 77 / 21 | 3 / 78 / 20 |

A disagreement means the two nearest labeled endpoint voxels belong to different instances. Matching IDs are only a proxy for a false alarm, and unknowns cannot be scored. These labels can disagree with the physical sheet. No independent reader has verified the connections. The methods change the review order only. They require an existing mesh and CT, and make no claim to reconstructing an untraced scroll.

## Gains and losses

Span kept all eight previously recovered hard cases and moved five more into the first 1,375 inspections. Three share a grid vertex. Those three links are correlated observations. In the full queue, 10 disagreements entered and four were displaced. It found 116 of 262 known changes, leaving 146 outside, including the three listed below. Reaching 110 hits retrospectively took 1,260 reviews with 798 matching IDs for Span versus 1,370 with 871 for Relay. Those are different sets of links. The count-based cutoff would not be available during real-world scoring.

| Remaining link | Direction | Relay rank | Span rank |
|---|---|---:|---:|
| Row 232, column 48539 | Down | 8,990 | 8,579 |
| Row 231, column 66844 | Across | 13,935 | 14,341 |
| Row 222, column 66073 | Across | 9,999 | 10,512 |

Keep all three as misses. A one-voxel change in how an endpoint is sampled can switch each reference to a match. That ambiguity is separate from the evaluation. [Case table](cases.csv) · [Original grid](main-review.csv) · [11 meshes](transfer-review.csv)

## How much carries over

The first four rows informed design. I explored hundreds of candidate formulas, inspected difficult cases, and selected a version with gains on the original grid and the earlier 11 meshes. Treat all four rows as development results. They do not provide an unbiased measure of future performance.

For the [nine-mesh comparison](Plan.md), scores were frozen before evaluating the corresponding endpoint pairs. Span gained two changes and lost three. Matching IDs remained at 247. For the same 32 hits, Span needed 409 reviews versus 381 for Relay. The secondary [seven-mesh check](research/second-Plan.md) followed the first transfer result. Span found three changes, gaining one and losing one. The reduction in matching-ID alerts was offset by more unknowns. At three hits, Span needed 96 reviews and Relay needed 88. These tests do not establish a general false-alarm reduction.

The Bounded alternative was chosen after seeing the nine-mesh comparison. It limits score changes to ±0.05. On the further seven meshes, Bounded kept the same three hits as Relay. There were only 18 known changes on that grid. The apparent gain of two fewer matches was offset by two extra unknowns.

Both new groups used additional meshes over familiar CT regions on the same physical scroll. Grid selection excluded earlier test meshes and candidate midpoints within five voxels of previously used positions. The second round also excluded all positions from the first new group. This does not exclude all shared endpoints, correlated voxel neighborhoods or common tracing histories. One mesh per region was selected by eligible count. Scoring used all available links on a mesh for neighborhood context, then evaluated only the qualifying links. Both comparisons use the review fraction from the main grid, rounded to a whole link. Local SHA-256 records preserve the experimental files without providing third-party timestamps.

[Nine-mesh queue](locked-review.csv) · [Further seven-mesh queue](second-review.csv) · [All budgets](metrics.csv)

## Method and replay

The input to Span includes Relay scores, CT features and candidate mesh connectivity. No evaluation labels or hard-case lists enter inference. Earlier supervised models used labeled training regions. Span adjusts priority using endpoint intensity contrast in a three-step grid neighborhood and differences in nearby coverage scores. It also checks for paired density drops at a vertex, corroboration from the opposite side of a vertex and an isolated density dip on an otherwise smooth segment. The largest score wins. The Bounded option adds half the Span adjustment after clipping it to ±0.10.

Run from this directory with the adjacent Relay directory intact. Use a fresh Python environment. Supply new output filenames.

~~~sh
python -m pip install -r ../Relay/source/requirements.txt
python -B verify.py
python -B review.py ../Relay/seam.npz new-desk.html new-ranks.csv 100
~~~

Use an even-sized native uint8 ZYX array named ct and an N by 9 table named tab in one NPZ. Supply local XYZ endpoints followed by grid row, column and horizontal flag. Zero means down and one means across. Use a single complete grid with unique links, 8–34 voxel spacing and nine voxels of margin. The command compares five orderings and uses one decision per link. The CSV lists all links. The desk uses the requested budget. Rankings near crop boundaries can differ from the larger benchmark.

The verifier checks file seals, recomputes six comparisons from archived components, and runs 2,149 CT-only sample predictions. The study scripts under research record development and can require external caches and earlier local workspace paths. Original code uses the MIT license in [Relay/source](../Relay/source/LICENSE). The data and model terms are separate. [Credits and reuse](../Relay/DATA.md). OpenAI Codex assisted with implementation, testing and documentation.
