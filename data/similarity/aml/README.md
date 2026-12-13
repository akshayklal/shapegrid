# FlowCAP-II AML Flow Cytometry Dataset

Acute Myeloid Leukemia (AML) is a cancer of the blood and bone marrow that affects the development of blood cells.
The FlowCAP-II AML dataset was created to evaluate automated methods for distinguishing individuals with AML from
those without AML. It contains samples from 359 subjects: 316 non-AML (healthy-labeled) subjects and 43 AML subjects.

The dataset contains measurements obtained using flow cytometry, a laboratory technique that measures the
characteristics of individual cells. Among these characteristics are the levels of specific proteins, known as
markers. Each sample contains measurements of multiple markers across thousands of cells. By plotting the measurements
of two markers against each other, researchers can visualize different cell populations as clusters in a scatterplot.
Differences in the location, shape, spread, and density of these clusters can help researchers distinguish between
healthy individuals and patients with AML.

We use the AML subset of [CytoDNNEnsemble Data](https://doi.org/10.5281/zenodo.22895968), a publically available
version of the FlowCAP-II AML dataset. This directory contains data from ten selected subjects (five non-AML and five
AML), with one CSV file per subject. We extracted measurements of two protein markers:

| CSV column | Marker channel | Description                                                                                                               |
|------------|----------------|---------------------------------------------------------------------------------------------------------------------------|
| `x`        | CD45-ECD-6     | CD45 is a protein found on most white blood cells. Its levels vary across different cell types and stages of development. |
| `y`        | CD34-PC5       | CD34 is a protein commonly found on immature blood cells and many, but not all, leukemic cells.                           |

Each row in a CSV file contains the measured fluorescence intensities of CD45 and CD34, typically for an individual
cell. These measurements form the X and Y coordinates of a scatterplot. All valid measurements within the range of
0–1023 were retained without additional transformation or downsampling.

## References and License

- Aghaeepour, N., et al. (2013). *Critical assessment of automated flow cytometry data analysis techniques*. Nature Methods, 10, 228–238. [https://doi.org/10.1038/nmeth.2365](https://doi.org/10.1038/nmeth.2365).
- Gniazdowski, Tomasz, and Markowska-Kaczmar, Urszula (2026). *CytoDNNEnsemble Data*. Zenodo. [https://doi.org/10.5281/zenodo.22895968](https://doi.org/10.5281/zenodo.22895968).

The source dataset is licensed under [Creative Commons Attribution 4.0 International (CC BY 4.0)](https://creativecommons.org/licenses/by/4.0/). The included CSV files are derived subsets of that dataset, modified by selecting subjects, extracting two marker channels, and excluding invalid or out-of-range measurements. The data retain the CC BY 4.0 license; the ShapeGrid software is separately licensed under MIT.
