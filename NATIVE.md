# Native comparison

Threadline and VC3D see the same missing coordinates. VC3D Inpaint uses the mesh alone. Threadline also uses CT data. This tests whether adding CT and changing the method helps reconstruct a held-out trace. It does not test whether the GUI or a human operator would do better.

| Mask | Sites | VC3D mean error | Thin plate | Threadline | Better than VC3D | Better than plate |
|---|---:|---:|---:|---:|---:|---:|
| Disk, 29 vertices | 59 | 2.010 | 1.219 | 0.969 | 51 | 50 |
| Irregular, 39 vertices | 45 | 2.632 | 1.688 | 1.365 | 36 | 33 |

Absolute normal displacement in full-resolution voxels. Above four voxels, the disk counts are 242, 83 and 56 out of 1,711. Irregular counts are 332, 171 and 123 out of 1,755. Mean improvements over native Inpaint are 51.8% and 48.1%, respectively. Relative to the stronger thin-plate comparator the improvements are 20.5% and 19.2%. All counts include losses. Run `python validation.py` without downloading data to verify the tables.

The irregular mask is the outline of the natural gap at row 51 column 831 of sample B. For scoring, we transferred the outline onto intact regions of five other scans. We used up to ten sites per scan and fixed settings from the original test. Candidate centers stayed more than 300 full-resolution voxels from original evaluation centers and at least 300 from each other within each scan. We required intact surroundings and enough margin inside a single CT chunk. These are different locations on the same validation scrolls. The site list, selection rules and individual rows are in stress-sites.json, stress.py and stress.csv. This exploratory follow-up is separate from the original protocol. It does not tell us whether the natural gap should be closed.

## Reproduce the official solver

On Linux x86-64, use Python with the project dependencies, GCC, Eigen, OpenCV core and imgproc, Ceres, glog and gflags. The comparison used GCC 14, Ceres 2.2 and OpenCV 4.10 from Debian. Use a fresh working copy. Run sources.py first, then stress.py to reproduce the irregular cases (about 90 MiB of extra CT downloads). The native run needs the original mesh and disk inputs plus the irregular site list.

The driver calls [the published function](https://github.com/ScrollPrize/villa/blob/ee9198c85fc05b42505f98edf6a9703457fcb5d7/volume-cartographer/core/src/InpaintSurface.cpp) with default parameters. It uses the exact pinned source and header. We did not compile the full desktop application or use an overlapping reference surface.

```bash
set -eu
base=https://raw.githubusercontent.com/ScrollPrize/villa/ee9198c85fc05b42505f98edf6a9703457fcb5d7/volume-cartographer/core
mkdir -p vc/core/util
curl -fLsS "$base/src/InpaintSurface.cpp" -o official.cpp
curl -fLsS "$base/include/vc/core/util/InpaintSurface.hpp" -o vc/core/util/InpaintSurface.hpp
echo '098cc3f740eb9da327713fb226d2ed8e5c61ebf0100f875e3db165b587b7e376  official.cpp' | sha256sum -c -
echo 'cd3e9812d0858eb04b46f1b2bbcb4a02f0a917bad30994c12c24695253dcc008  vc/core/util/InpaintSurface.hpp' | sha256sum -c -
g++ -std=c++17 -O2 -I. -I/usr/include/eigen3 -I/usr/include/opencv4 -DGLOG_USE_GLOG_EXPORT native.cpp official.cpp -lceres -lopencv_imgproc -lopencv_core -lglog -lgflags -o vc-native
python native_eval.py prepare patches.bin
./vc-native < patches.bin > results.bin
python native_eval.py score results.bin
python validation.py
```

All 128 masks were accepted, including the 24 development regions. The scoring script verifies the count of restored vertices, finite output and exact preservation of the rim before evaluating. CSV values may vary slightly by build or numerical library. No upstream C++ source or binary is redistributed.
