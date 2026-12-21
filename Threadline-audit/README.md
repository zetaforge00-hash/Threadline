# Threadline on 81 existing gaps

**December 20, 2026 · Reproducible comparison against other public meshes. Independent human review pending.**

Threadline agreed more closely with a second trace than native VC3D Inpaint at 69 of 81 gaps and thin plate at 53 of 81. On the largest group, PHerc0500P2, the mean advantage over thin plate was just 0.041 voxels. Performance varied substantially. These gaps already existed in the published meshes. They can reflect a tracing failure, an ambiguous layer, a physical tear or an intentional omission. No one has established which should be closed.

[Side-by-side XY sections](three-scrolls.png) · [All 81 cases](real.csv) · [All 111 eligible pairings](all-refs.csv) · [Nine blind cases](Blind-review.html) · [Source release](https://github.com/zetaforge00-hash/Threadline/releases/tag/v0.1.0)

## How closely did each proposal follow the other trace?

Each gap counts once. Values are mean absolute discrepancies along thin-plate normals, in full-resolution voxels. Lower is better. The CT method receives additional data. The other two methods use only the mesh.

| Scroll | Gaps | Native VC3D | Thin plate | Threadline | Better than VC3D | Better than plate |
|---|---:|---:|---:|---:|---:|---:|
| PHerc0814 | 20 | 3.5360 | 2.2923 | 1.8673 | 20 | 16 |
| PHerc0009B | 7 | 4.3519 | 2.4242 | 1.8052 | 6 | 7 |
| PHerc0500P2 | 54 | 3.2540 | 1.5986 | 1.5580 | 43 | 30 |
| **All raw predictions** | **81** | **3.4185** | **1.8412** | **1.6558** | **69** | **53** |
| Passing geometry checks | 77 | 3.3862 | 1.8000 | 1.6190 | 65 | 50 |

![A central-ranked example from each scan](three-scrolls.png)

The 2,961 missing vertices produced 1,013 discrepancies over four voxels for native Inpaint, 516 for thin plate and 297 for Threadline. Vertices from a gap are dependent. Cases 12, 33, 56 and 75 failed the original export checks. Keep those four gaps open. Even a passing geometry check cannot certify physical continuity.

![Largest reduction, middle change and largest increase versus thin plate](comparison.png)

The strongest reduction against thin plate was case 19, from 3.449 to 1.051. Case 13 worsened from 0.676 to 1.523. Case 43 was worse than native Inpaint by 2.589 voxels. The figure above ranks all gaps by their signed improvement over thin plate. Its three examples happen to come from PHerc0814. The first figure uses the upper middle rank within each scroll. Both use the slice closest to the median predicted thin-plate z. The dashed line shows nearby sections of the second mesh. Read the full gap scores separately from each illustrated slice.

## Where the evidence is weak

Only **81 of 411** suitably sized, enclosed gaps had a qualifying overlap. A second mesh is more likely to exist where a sheet was traceable. Performance on hard gaps without a second trace remains unknown. Automated segmentations may share upstream methods, source traces, CT artifacts or inpainting. The files predate this test, but independent authorship and accurate layer identity cannot be inferred. All three scans appeared in earlier experiments. PHerc0814 was a development scan. The original demonstration at row 51, column 831 in segment 20250925161630 did not qualify. This study provides no validation for that specific repair.

This is an exploratory comparison. No model parameter changed. The screening choices were developed while inspecting availability of overlaps. It was not a registered trial. No claim of restored text or improvement in ink detection is made.

## Sensitivity checks

| Rule | Gaps | Native | Plate | CT |
|---|---:|---:|---:|---:|
| Exclude the three crops touching absent chunks | 78 | 3.4385 | 1.8712 | 1.6787 |
| Greedily keep centers at least 300 voxels apart within a scan | 53 | 3.3073 | 1.9450 | 1.7271 |
| At least 300 voxels away from prior disk and irregular test centers | 55 | 3.2700 | 1.9509 | 1.7660 |
| Rim 90th percentile at most two voxels | 38 | 2.9048 | 1.4248 | 1.2342 |
| Neither filename contains “inp” | 27 | 3.5919 | 2.1496 | 1.7586 |
| Average every qualifying reference per gap | 81 | 3.4556 | 1.8781 | 1.6863 |
| Recast rays at native vertices when possible | 80 | 3.3479 | 1.8019 | 1.6259 |

The filename filter is a rough sensitivity check. It cannot rule out prior inpainting. The first six rows use the same distance measure as the primary comparison. The last row accounts for tangential motion in native VC3D by casting a parallel ray from its displaced vertex. One case lacked complete intersections there.

## Evaluation protocol

1. Query the [Vesuvius Challenge public bucket](https://scrollprize.org/data) for PHerc0814, PHerc0009B and PHerc0500P2. Use same-volume meshes with standard names. Exclude a file labeled copy and a segment with only intermediate files. The remaining 82 meshes contain 1,389 enclosed components with 1–160 missing vertices and a complete two-cell rectangular rim. Retain 9–160 vertices for this comparison. No extra holes are cut.
2. A candidate reference must be a different segment in the same coordinate system. Each immediate eight-neighbor rim point needs a reference vertex within 26 voxels. Reject near duplicates with median nearest distance below 0.1. Intersect lines along the thin-plate normals with nearby reference triangles. Split cells on their main diagonal. Require absolute normal agreement above 0.8, diagonal length under 60 and the first corner within 40 voxels. Use the nearest absolute crossing. Require complete rim and gap coverage, rim 90th percentile discrepancy at most five voxels and maximum at most ten.
3. When several references qualify, use the smallest rim 90th percentile. The model never receives reference vertices. Reference coverage is a selection criterion, so the result is conditional on that coverage. Score each estimate by subtracting the signed crossing distance from the estimate’s displacement along the fixed normal and taking the absolute value. Average within each gap, then across gaps. This metric is anchored to thin plate. It cannot detect every wrong-layer jump.
4. Run unchanged v0.1.0 with weight 1, two rounds and the original safety checks. Run the pinned C++ VC3D Inpaint defaults on identical local meshes. Verify the repaired count, unchanged source vertices and finite output. In comparisons, include raw estimates for all 81 even if the exporter would decline.
5. PHerc0500P2 level 1 lacks chunks 25/7/7 through 25/7/9. For those three keys alone, confirm NoSuchKey and the declared zero fill under the [Zarr v2 specification](https://zarr-specs.readthedocs.io/en/latest/v2/v2.0.html). Never replace network errors with zeros. Cases 40, 47 and 66 touch these chunks. The hashes cover 648 actual files. The released download helper alone would stop at the absent chunks.

## Reproduction

Use the original [v0.1.0 files](https://github.com/zetaforge00-hash/Threadline/tree/v0.1.0) alongside this folder. Set PYTHONPATH to the absolute directory containing threadline.py and sources.py. Install that release's requirements. Set THREADLINE_CACHE to a dedicated absolute cache directory. Run in a disposable copy of this audit folder. This evaluation uses several hundred MiB of public data. No credentials are required.

    python -m unittest -v test_audit
    python summarize.py

For a complete rerun, build vc-native from the [original native instructions](https://github.com/zetaforge00-hash/Threadline/blob/v0.1.0/NATIVE.md) and place it in this folder. Run the binary on Linux x86-64. The other steps support Python on Windows or Linux.

    python survey.py
    python cross.py B J D
    python prepare.py
    ./vc-native < real.bin > filled.bin
    python score.py
    python summarize.py
    python sensitivity.py
    python comparisons.py
    python check_inputs.py

Survey may log the expected missing mesh for 20250910185200. Check all other failures. Compare the regenerated manifest with the supplied inputs.sha256. The public bucket can change. Run the offline unit tests again after reproduction.

## Human review protocol

Share **only Blind-review.html** with a reviewer who has not seen the labeled comparisons. The packet contains three cases per scroll at rounded 25th, 50th and 90th percentile ranks by gap size, with ties in discovery order. Selection preceded scoring. Each case randomly assigns three methods to A, B and C. The answer key stays separate. Original CT and surface views have identical display scaling across methods within a case. A reviewer can reject all candidates, abstain or record a tie. Do not circulate the labeled images to a prospective reviewer before their answers are recorded.

Ask each experienced tracer to work alone, cite z positions for suspected jumps and export the JSON before closing. Obtain permission before publishing responses or quotes. Aim for two independent reviewers. Retain disagreements and report how many chose each method, tie, leave open or uncertain. A preference does not certify correctness. Keep abstentions separate. No reviewer has returned judgments yet.

To create a fresh packet run python packet.py in a copy. It writes a new key in THREADLINE_CACHE. Preserve each key and its matching HTML. Decode a completed file locally with python decode.py response.json. The grader validates packet and case IDs. Never include the private answer key in a reviewer download.

## Credit

Data and derived panels use [Angelotti et al., Vesuvius Challenge – CT Scans of Herculaneum Papyri](https://scrollprize.org/data), [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/) unless an asset specifies otherwise. See the [full citation and original software license](https://github.com/zetaforge00-hash/Threadline/tree/v0.1.0). Original audit code is MIT licensed. This excludes third-party assets and derived data. OpenAI Codex assisted with implementation, testing, analysis and writing. No organizer endorsement is implied.
