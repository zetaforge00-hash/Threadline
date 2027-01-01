# Data, methods and reuse

Threadline is an independent research project. OpenAI Codex assisted with implementation, testing and documentation. No organizer endorsement or independent human certification is implied.

## Sources

Giorgio Angelotti, Stephen Parsons, Sean Johnson, Elian Rafael Dal Prà, Johannes Rudolph, Paul Tafforeau, Alessandro Mirone, Paul Henderson, Hendrik Schilling, Forrest McDonald, David Josey, Youssef Nader, C. Seth Parker, W. Brent Seales. **Vesuvius Challenge – CT Scans of Herculaneum Papyri.** Vesuvius Challenge. [Dataset and citation](https://scrollprize.org/data).

Legacy Scroll 1 data used in this study were obtained from EduceLab-Scrolls, copyright EduceLab / The University of Kentucky. Parsons, S., Parker, C. S., Chapman, C., Hayashida, M., & Seales, W. B. (2023). [EduceLab-Scrolls: Verifiable Recovery of Text from Herculaneum Papyri using X-ray CT](https://doi.org/10.48550/arXiv.2304.02084).

See the [data browser](https://scrollprize.org/data) and the [Scroll 1 instance label documentation](https://dl.ash2txt.org/full-scrolls/Scroll1/PHercParis4.volpkg/volumetric-instance-labels/README.txt). Published traces, registrations, instance labels, predictions and scans remain credited to their providers. The comparison uses [VC3D Inpaint](https://github.com/ScrollPrize/villa/blob/ee9198c85fc05b42505f98edf6a9703457fcb5d7/volume-cartographer/core/src/InpaintSurface.cpp).

## Scope

The MIT license covers original Threadline code only. Data, adapted samples, visualizations, model parameters and numerical derivatives are provided for noncommercial research under [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/) subject to any asset-specific upstream terms. Preserve attribution and indicate changes. Third-party software retains its own licenses. Changes include subsetting, cropping, coordinate transformations, interpolation, rendering, feature extraction, training, scoring and masking.

## Archive notes

These are successive December 2026 experiments on overlapping material. Read the results as a development history. Historical labels about local builds, previous releases or submission status refer to the time of each experiment. The research scripts record development and can depend on external volumes and local workspace layouts. Use each package's documented offline commands for replay. Source measurements are never replaced by an automatic decision. Review any proposed repair against CT before use.
