# Review queues for possible sheet jumps

## January 1 bend comparison

[Contour study](Contour/README.md) · [Download the offline desk](https://github.com/zetaforge00-hash/Threadline/raw/refs/heads/main/Review-tools/Contour/Desk.html) · [All review budgets](Contour/metrics.csv)

Contour brings 14 of 16 difficult links into the original review queue. At 720 cards it finds as many known disagreements as Span in 27 fewer link checks. It trails on the earlier 11 meshes when card capacity is held constant. The new six meshes have no known disagreements. The diagonal stress test uses artificial links. Keep Contour experimental.

## January 1 follow-up

[Span study and limitations](Span/README.md) · [Download the five-order desk](https://github.com/zetaforge00-hash/Threadline/raw/refs/heads/main/Review-tools/Span/Desk.html) · [All comparison budgets](Span/metrics.csv)

Span raised the hard-case count from eight to 13 of 16 on the original grid. It also improved the earlier 11-mesh comparison. Both datasets informed selection. On two additional mesh groups it lost one detection and tied, respectively. Use these alternatives experimentally. The desk still starts with Saddle.

[Open the review desk study](Relay/README.md) · [Grouping test](test_cards.py)

Use [Saddle](https://github.com/zetaforge00-hash/Threadline/releases/download/v0.2.0/threadline-saddle-v0.2.0.zip) first and [Passage](https://github.com/zetaforge00-hash/Threadline/releases/download/v0.2.0/threadline-passage-v0.2.0.zip) for optional extra reviews. Both rank existing links. A candidate surface and CT are required. Inference can run without an annotation map. Training used labels in other regions. Neither tool generates a surface from raw CT.

## What the counts measure

Among 85,545 links in 41 regions of Scroll 1 (EduceLab-Scrolls), 22,569 had two known endpoint IDs. There were 262 disagreements. Matching IDs can conceal errors, and distinct IDs can belong to one sheet. Unknowns have no usable reference. These counts cannot measure a true false-positive rate.

| Ordering | Reviews | Different IDs | Same IDs | Unknown | Hard subset found |
|---|---:|---:|---:|---:|---:|
| [Saddle](Saddle/queue.csv) | 1,375 | 109 | 874 | 392 | 6 / 16 |
| [Passage](Passage/review-queues.csv) | 1,375 | 109 | 873 | 393 | 7 / 16 |
| Saddle plus [58 extra](Passage/supplement.csv) | 1,433 | 111 | 911 | 411 | 7 / 16 |

Passage exchanges two known disagreements for two others. The remaining nine hard cases can each change reference status if one endpoint is sampled one voxel away. We kept the original labels and reported all nine misses. [Individual cases](Passage/case-review.csv) · [Nearby traces](Passage/surface-check.csv)

A separate gap-edge test on four papyri found 3,899 weak edges and 622 passing alerts in 4,521 reviews with Saddle. The previous score found 3,887 and 634 respectively. A mesh bootstrap gave a 95% range of −21 to +49 for net extra weak edges. This small gain is uncertain. The two tasks have different denominators and reference signals.

## Run a scorer

For the examples below extract the corresponding study ZIP and run from the extracted study directory. Each ZIP includes the inputs, scores, offline viewer and manifest. The Git checkout includes the scorers, trained parameters and result tables. Verification scripts use the larger arrays in the downloads.

~~~sh
python -m pip install -r source/requirements.txt
python -B source/verify.py
~~~

In Saddle, use one of the following commands.

~~~sh
python -B source/review.py seam seam.npz new-seams.csv
python -B source/review.py gap gap.npz new-gaps.csv
~~~

In Passage, the final number gives the primary review budget.

~~~sh
python -B source/review.py seam.npz new-order.csv 100
~~~

The seam crop holds an even-sized uint8 ZYX volume named **ct** and an N × 9 array named **tab** with local XYZ for both endpoints, row, column and horizontal flag. Give a complete region with unique link positions, spacing of 8–34 voxels and at least nine voxels of margin. Crop edges can affect rankings. Research scripts for training need the original scan caches. [Credits and terms](../DATA.md)
