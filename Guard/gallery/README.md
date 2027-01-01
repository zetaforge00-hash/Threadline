# Seven gaps across three papyri

[Download the read-only viewer](https://github.com/zetaforge00-hash/Threadline/releases/download/v0.2.0/Compare.html) and open it locally. The first-scan view uses the locked decision flags. The screenshots below show the **later review copies** after applying the separate rescan. Switch to the first-scan view in the download to see the original decisions.

The top pair shows the same XY section. The lower pair shows flattened surfaces with the current section in white. Each screenshot compares the full alternative on the left with Guard on the right. Amber shows proposed surface, cyan shows measured mesh and dark red marks cells touching a withheld point. Missing mesh coordinates need not correspond to missing papyrus.

After the development example, each papyrus contributes the middle gap ordered by first-scan retention fraction and the gap with the most remaining warnings. Ties use ascending gap ID. For 64 gaps we use the upper middle value. This is a retrospective illustration.

## B36-01 · PHerc0814

Development example. The locked rule retained 45 of 150 points. It left 0 of 29 rescan warnings in place. The later review copy contains 45 points for inspection.

[VC3D Inpaint](B36-01-vc3d.png) · [Thin plate](B36-01-plate.png) · [Threadline before](B36-01-original.png)

![VC3D Inpaint and Guard at B36-01](B36-01-vc3d.png)

## J03-17 · PHerc0009B

Median retention. The locked rule retained 23 of 39 points. It left 0 of 1 rescan warnings in place. The later review copy contains 23 points for inspection.

[VC3D Inpaint](J03-17-vc3d.png) · [Thin plate](J03-17-plate.png) · [Threadline before](J03-17-original.png)

![VC3D Inpaint and Guard at J03-17](J03-17-vc3d.png)

## J03-07 · PHerc0009B

Largest residual count. The locked rule retained 75 of 108 points. It left 7 of 7 rescan warnings in place. The later review copy contains 63 points for inspection.

[VC3D Inpaint](J03-07-vc3d.png) · [Thin plate](J03-07-plate.png) · [Threadline before](J03-07-original.png)

![VC3D Inpaint and Guard at J03-07](J03-07-vc3d.png)

## D05-11 · PHerc0500P2

Median retention. The locked rule retained 15 of 27 points. It left 0 of 0 rescan warnings in place. The later review copy contains 15 points for inspection.

[VC3D Inpaint](D05-11-vc3d.png) · [Thin plate](D05-11-plate.png) · [Threadline before](D05-11-original.png)

![VC3D Inpaint and Guard at D05-11](D05-11-vc3d.png)

## D05-05 · PHerc0500P2

Largest residual count. The locked rule retained 45 of 60 points. It left 1 of 4 rescan warnings in place. The later review copy contains 44 points for inspection.

[VC3D Inpaint](D05-05-vc3d.png) · [Thin plate](D05-05-plate.png) · [Threadline before](D05-05-original.png)

![VC3D Inpaint and Guard at D05-05](D05-05-vc3d.png)

## B34-21 · PHerc0814

Median retention. The locked rule retained 24 of 45 points. It left 0 of 3 rescan warnings in place. The later review copy contains 24 points for inspection.

[VC3D Inpaint](B34-21-vc3d.png) · [Thin plate](B34-21-plate.png) · [Threadline before](B34-21-original.png)

![VC3D Inpaint and Guard at B34-21](B34-21-vc3d.png)

## B35-24 · PHerc0814

Largest residual count. The locked rule retained 13 of 28 points. It left 3 of 7 rescan warnings in place. The later review copy contains 9 points for inspection.

[VC3D Inpaint](B35-24-vc3d.png) · [Thin plate](B35-24-plate.png) · [Threadline before](B35-24-original.png)

![VC3D Inpaint and Guard at B35-24](B35-24-vc3d.png)

## Rebuild the viewer

From the repository root, give the unpacked Guard study directory to the script. The output path must be new. The script checks that grid slots, final masks and first-scan counts match the replay evidence.

~~~sh
python -B Guard/compare.py "Threadline Guard" new-comparison.html
~~~

[Data and attribution](../../DATA.md) · [Study protocol](../Protocol.md) · [Per-gap results](../results.csv)
