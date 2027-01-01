# Threadline

**CPU-based proposals for small holes in papyrus surface meshes.** Reconstruct the missing vertices of a single TIFXYZ grid from its edge geometry and the local orientation of a micro-CT scan. The source mesh is never overwritten. This is an experimental research tool and all natural-gap proposals require human review.

## Guard · leave unsupported areas open

[Download the seven-case viewer · 1.9 MB](https://github.com/zetaforge00-hash/Threadline/releases/download/v0.2.0/Compare.html) · [View static comparisons](Guard/gallery/README.md)

Open **Compare.html** locally. Switch between VC3D Inpaint, thin plate and Threadline. In the right panel, switch between the first-scan rule and the later review copy. Try J03-07 to see where the first scan missed all seven warnings.

![B36-01 development example. The continuous proposal on the left crosses a low-signal area. Guard withholds the dark red area on the right.](Guard/gallery/B36-01-original.png)

[Download the editable example](https://github.com/zetaforge00-hash/Threadline/releases/download/v0.2.0/Guard-B36.html) · [Full release](https://github.com/zetaforge00-hash/Threadline/releases/tag/v0.2.0) · [Replay the test](Guard/README.md) · [All 17 studies](STUDIES.md)

Open **Guard-B36.html** locally in Chrome or Edge. Start at **B36-01** on PHerc0814. Compare the original proposal with the red regions that Guard leaves open, then move through successive CT slices. Guard withholds 105 of 150 proposals in this development example, including all 29 warnings from the second acquisition. The example helped shape the method. It is outside the test below.

Guard checks the CT signal at each proposed point and along incident edges. It rejects implausible shapes and disconnected quads. A reviewer can accept part of a gap and export a separate TIFXYZ copy. **The rule never moves a retained point.**

### Test on existing gaps in three papyri

The first-scan decisions were locked before scoring with a registered second scan. Of 367 geometry-qualified gaps, 75 had already been explored. One of the remaining 292 had an unusable second scan and was blocked. The other 291 came from 33 meshes. A warning means that even the local peak on the second scan falls below the fifth percentile of the measured rim. This test measures signal support. It cannot establish which sheet a point belongs to.

| Rule | Points retained | Weak on second scan | Weak share of retained | Fully / partly / never filled |
|---|---:|---:|---:|---:|
| Original | 14,591 | 1,301 | 8.92% | 291 / 0 / 0 |
| Point check alone | 13,260 | 403 | 3.04% | 41 / 250 / 0 |
| **Guard** | **7,805** | **80** | **1.02%** | **7 / 278 / 6** |
| Require every point to pass | 234 | 0 | 0% | 7 / 0 / 284 |

Guard withheld 1,221 of 1,301 warnings at the cost of withholding 5,565 other points. Keeping the same count at random within each gap would leave about 543 warnings in expectation. **53 of 285 gaps with retained points still had a warning.** The largest residual was J03-07 with seven of 75 retained points flagged. Review is essential.

[Protocol](Guard/Protocol.md) · [All gaps](Guard/results.csv) · [Per-scroll results](Guard/summary.csv) · [Residuals](Guard/residuals.py) · [Code and data credits](DATA.md)

### Reproduce from this checkout

Use Python with the dependencies listed below in a fresh environment. The replay verifies the locked masks, rule and protocol against saved hashes and recalculates the signal counts from saved probes. It requires no scan download.

~~~sh
python -m pip install -r Guard/source/requirements.txt
python -B Guard/source/test_guard.py
python -B Guard/source/replay.py
python -B Guard/residuals.py
~~~

To use a local mesh, run the command below with a new output path. Use an unmasked TIFXYZ grid at scale 0.05 with positive float32 XYZ triples and missing triples set to −1. The matching volume must be registered, half-resolution, C-order uint8 Zarr v2 with 128³ chunks. [Full input requirements](Guard/README.md).

~~~sh
python -B Guard/source/build.py "input.tifxyz" "matching.zarr/1" "new-review.html" --scan "volume ID"
~~~

[The full library](https://github.com/zetaforge00-hash/Threadline/releases/download/v0.2.0/threadline-guard-v0.2.0.zip) covers six papyri. Prebuilt workbooks apply additional vetoes using second-scan evidence where available. The table uses only the locked first-scan decisions. Some sources were familiar from earlier studies, and independent human verification remains open.

### Offline review desk

[Download the desk](https://github.com/zetaforge00-hash/Threadline/raw/refs/heads/main/Review-tools/Relay/Desk.html) · [Study and instructions](Review-tools/Relay/README.md) · [Four benchmarks](Review-tools/Relay/metrics.csv)

Open **Desk.html** locally to compare CT strips around each shared vertex and export decisions. The default Saddle queue groups all 1,375 flagged links into **738 cards**. Each link still needs a decision. Grouping changes navigation only.

Relay, an experimental alternative, caught eight of 16 difficult disagreements on the original grid, one more than Passage. In a separate 51,498-link comparison across 11 meshes on the same scroll, it found 42 disagreements in 828 reviews versus 43 for Passage. We kept Saddle as the default. The transfer sample uses previously studied CT regions. [Source data and reuse](DATA.md)

### How to investigate possible sheet jumps

[Review tools](Review-tools/README.md) rank suspect links using a candidate mesh and CT at inference. The label sensitivity study explains why a one-voxel shift can reverse the reference judgment. The ranking experiments leave the original geometry unchanged.

## Earlier blind review

**Independent tracers wanted.** [Download the blind review](https://github.com/zetaforge00-hash/Threadline/releases/download/v0.1.1/Blind-review.html) before reading the results. Open the file locally, compare nine gaps and export your judgments. You can reject every proposal or mark a case uncertain. The file sends no responses automatically.

## Existing gaps in three scrolls

Of 411 enclosed mesh gaps with 9 to 160 missing vertices, 81 had a second published trace that met the overlap criteria. Threadline was closer to that trace than VC3D Inpaint at 69 gaps and thin plate at 53. Mean absolute discrepancy was **1.656 voxels** for Threadline, **1.841** for thin plate and **3.419** for VC3D. Four proposals failed the geometry checks and remain in the raw results. Other traces can share errors. Independent human review is pending.

[Methods, selection bias and failures](Threadline-audit/README.md) · [All 81 cases](Threadline-audit/real.csv) · [Largest gain and loss](Threadline-audit/comparison.png)

![XY comparisons at one middle-ranked case per scroll. Dashed lines show a separate public trace.](Threadline-audit/three-scrolls.png)

## Controlled tests on withheld vertices

**On 59 held-out patches, mean normal error was 0.969 voxels for Threadline, 1.219 for thin-plate interpolation and 2.010 for the upstream VC3D Inpaint function.** An additional 45 irregular masks at new locations gave 1.365, 1.688 and 2.632 voxels respectively. Threadline gets CT data in addition to the mesh. Both tests hide known vertices. Neither establishes that a genuine tear should be filled.

[Native comparison and reproduction](NATIVE.md) · [Download the offline viewer](https://github.com/zetaforge00-hash/Threadline/releases/download/v0.1.0/Review.html) · [Inspect the irregular cases](stress.csv)

![Three CT slices through one natural gap before and after a suggested bridge. No verified reference is available.](natural-gap.png)

Open **Review.html** directly for all 83 examples. No server or network is needed for the viewer. The white overlay is a withheld published trace, gold is the smooth baseline and cyan is the proposed surface. The full CT inputs remain in the public data repository. The viewer contains derived visualizations.

## Evidence

Mean absolute distance along the withheld surface normal, full-resolution voxels, lower is better. Disc radius three grid cells. The first two scrolls were used to choose the weight. The remaining five were evaluated using fixed settings.

| Scroll | Patches | Harmonic | Thin plate | Threadline | Improved vs plate |
|---|---:|---:|---:|---:|---:|
| PHerc0139 · development | 12 | 2.342 | 0.974 | 0.787 | 8 |
| PHerc0814 · development | 12 | 2.668 | 0.856 | 0.605 | 11 |
| PHerc0500P2 | 12 | 1.299 | 0.863 | 0.688 | 10 |
| PHerc0211 | 11 | 2.552 | 0.681 | 0.602 | 7 |
| PHerc0841 | 12 | 4.408 | 1.471 | 1.192 | 11 |
| PHerc0343 | 12 | 3.758 | 1.856 | 1.459 | 12 |
| PHerc0009B | 12 | 1.871 | 1.180 | 0.872 | 10 |
| **Validation** | **59** | **2.781** | **1.219** | **0.969** | **50** |

There were 1,711 hidden validation vertices. Deviations greater than four voxels fell from 83 to 56 versus the thin plate. Mean 3D Euclidean error fell from 1.450 to 1.216. See disk.csv and protocol.md. Voxels differ in physical size by scan. Vertices within a patch are dependent, and the 59 patches share only five validation scrolls.

**Follow-up checks.** A 7 × 5 rectangle on the same validation sites gave 1.450 versus 1.159 normal error (box.csv). Rotating each CT block 90 degrees in XY with geometry fixed gave 1.219 and 88 errors above four (control.csv). This supports the importance of local alignment. These are not new independent samples. A separate fit to the [grid spacing and straightness objective](https://github.com/ScrollPrize/villa/blob/main/volume-cartographer/core/src/InpaintSurface.cpp) gave 2.021 voxels on the discs with 59/59 optimizer completions (geometry.csv). This uses SciPy Levenberg–Marquardt with analytic derivatives and a harmonic seed. It is not a native VC3D or Ceres run.

## Method

1. Select a valid 11 × 11 neighborhood. Replace its 29 central disc vertices with the invalid sentinel. Use only observed values for fitting.
2. Solve a discrete thin-plate problem with squared row and column second differences and twice the mixed difference energy. Also solve a four-neighbor harmonic baseline.
3. Estimate a structure tensor from the CT gradients. Sample its dominant direction midway along each mesh edge touching a missing vertex. Where the local direction is coherent and agrees with the patch normal, penalize the part of the edge that points through the sheet.
4. Solve for a scalar displacement along the initial normal at each missing vertex, regularized by bending and a small ridge penalty. Recompute the field samples once. Limit displacements to ten full-resolution voxels. All given vertices stay fixed.
5. For scoring only, calculate normals using the intact reference. The CT crop is chosen using the intact center before masking. Patches favor well-covered CT regions. No method receives hidden coordinates during fitting.

The CT assumption is factor-two downsampling with a half-voxel center offset for level 1. Registration, mixed fibers and adjacent layers remain potential sources of error. A smaller error against a trace is not proof of readability or correct sheet identity. Do not bridge tears or missing material automatically. [Independent examples of dangerous holes](https://github.com/ScrollPrize/villa/issues/2144) explain why.

## Reproduce

Tested on Windows with Python 3.14.3. Use a fresh virtual environment with the pinned versions in requirements.txt. Run from this folder. The included sites.json and result files preserve the original experiment. Run in a copy to keep those files unchanged. Downloads use the public [S3 data](https://scrollprize.org/data), about 166 MiB for the 83 CT chunks plus meshes and metadata, about 90 MiB extra for stress.py, and optionally extra chunks for natural gaps. The default cache is ./cache. Set THREADLINE_CACHE to change it.

    python -m pip install -r requirements.txt
    python -m unittest -v
    python sources.py
    python evaluate.py
    python evaluate.py --shape box
    python compare.py
    python stress.py
    python validation.py
    python control.py
    python evidence.py
    python build.py

Each scan has up to twelve sites. sites.json records scan ID, mesh row and column, and ZYX chunk index. sources.py contains exact segment and volume identifiers. E has eleven qualifying sites. The public bucket can change. Compare input hashes with inputs.sha256 before relying on identical results. build.py checks the published sample count, win count and summary values. It will stop if the reproduction differs materially. The viewer portrays the original experiment.

## Try one natural gap

    python propose.py B 51 831 candidate-B
    python inspect_gap.py candidate-B

The command downloads missing public chunks and writes a fresh directory with x.tif, y.tif, z.tif, meta.json, a proposed.tif binary mask and review.json. Seed coordinates are zero based. The other source IDs from sources.py also work within these constraints. No existing directory is overwritten. The test case produced 39 candidate vertices. All 90,591 measured points were unchanged after reloading. Maximum movement from the thin plate was 1.031 voxels rounded up. Physical correctness has not been independently verified. Inspect the proposal across multiple adjacent CT slices before accepting any part.

Only small enclosed components with a two-cell valid rim, limited CT bounds and basic geometric checks are supported. Rejection does not imply a true tear. Passing the checks does not prove that the proposal lies on the correct layer. The exporter is a research preview. The native baseline has been tested. Import of our exported surface in the full desktop application and independent user testing are pending.

## Provenance

[Data sources, EduceLab-Scrolls citation and terms of reuse](DATA.md)

Giorgio Angelotti, Stephen Parsons, Sean Johnson, Elian Rafael Dal Prà, Johannes Rudolph, Paul Tafforeau, Alessandro Mirone, Paul Henderson, Hendrik Schilling, Forrest McDonald, David Josey, Youssef Nader, C. Seth Parker, W. Brent Seales. **Vesuvius Challenge – CT Scans of Herculaneum Papyri.** Vesuvius Challenge. [Dataset and citation](https://scrollprize.org/data).

Derived data, visualizations and resampled CT panels respect [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/) and any asset-specific terms. No rights in the source data are claimed. The research is independent. No endorsement by Scroll Prize is implied. Code, experiments and writing were prepared with OpenAI Codex assistance. Original code is licensed under MIT. The MIT license excludes third-party material, CT-derived previews, data and measurements. The raw CT inputs are fetched separately.

[Open research problems](https://scrollprize.org/2026_open_problems) · [Existing work using overlapping surfaces](https://github.com/ScrollPrize/villa/pull/3008) · [Existing snapped labels](https://huggingface.co/datasets/SharpMeow/vesuvius-snapped-labels).
