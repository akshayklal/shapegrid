# ShapeGrid Scatterplot Comparison

ShapeGrid is a visual representation and similarity metric for comparing scatterplots.
It enables users to quantify how similar two scatterplots are and visually identify
where they differ in shape, structure, and density.

ShapeGrid divides a scatterplot into equal-sized grid cells and classifies each cell
as occupied, inner space, or outer space. Occupied cells are further classified into
density levels. By comparing corresponding cells across two ShapeGrids, visual
similarity is quantified using three complementary scores:

| Score       | Description                                               |
|-------------|-----------------------------------------------------------|
| `S_global`  | Overall shape and structural similarity                   |
| `S_local`   | Fine-grained structural similarity, excluding outer space |
| `S_density` | Relative density distribution similarity                  |

ShapeGrid supports several practical applications:

- **Scatterplot similarity:** Quantifying visual similarity between scatterplots,
  enabling automated comparison, ranking, and retrieval of visually similar
  scatterplots.

- **Scatterplot differencing:** Visually highlighting similarities and differences
  between scatterplots, helping users identify changes in data distributions and
  locate regions where these changes occur. The biomedical example in this repository
  demonstrates how ShapeGrid can help identify disease-associated differences in
  blood cell distributions.

- **Progressive visualization:** Quantifying how much a scatterplot changes as
  additional data is incorporated, enabling users to assess visual convergence
  and establish perceptually grounded stopping criteria.

This repository includes interactive demonstrations of all three capabilities
using synthetic and real-world datasets.

ShapeGrid was presented at EuroVis 2026, where it received the Best Poster Award.
The [published paper](docs/shapegrid_paper.pdf) demonstrates that ShapeGrid is aligned
with human perception of scatterplot similarity. In a perceptual evaluation involving
193 participants and 24 scatterplot comparisons, ShapeGrid achieved a Spearman rank
correlation of 0.94 with human similarity judgments.

Further details are available in the [conference poster](docs/shapegrid_poster.pdf)
and [supplementary material](docs/shapegrid-supplementary.pdf). The publication is
available through the [Eurographics Digital Library](https://doi.org/10.2312/evpd.20261019).

The ShapeGrid software is released under the [MIT License](LICENSE). The included
research publications retain their respective copyright and licensing terms.
If you use ShapeGrid in your own work, please cite:

```bibtex
@inproceedings{10.2312:evpd.20261019,
booktitle = {EuroVis 2026 - Posters and Demos},
editor = {Elshealhy, Mai and Furmanova, Katarina and Garrison, Laura and Médoc, Nicolas},
title = {{ShapeGrid: A Color-Encoded Grid for Quantifying Scatter Plot Similarity}},
author = {Lal, Akshay and Wu, Eugene},
year = {2026},
publisher = {The Eurographics Association},
ISBN = {978-3-03868-305-6},
DOI = {10.2312/evpd.20261019}
}
```

## Installation and Usage

ShapeGrid requires Python 3.10 or later and can be installed from PyPI:

```bash
pip install shapegrid
```

To run the interactive demonstrations, clone the repository and install the required dependencies:
```bash
git clone https://github.com/akshayklal/shapegrid.git
cd shapegrid

# Create and activate a Python virtual environment
python3 -m venv .venv
source .venv/bin/activate

# Install dependencies
python -m pip install -r requirements.txt

# Scatterplot similarity Demo: compare ShapeGrids and similarity scores
python -m shapegrid.scoring synthetic
python -m shapegrid.scoring aml

# Scatterplot differencing Demo: visually identify similarities and differences
python -m shapegrid.differencing synthetic
python -m shapegrid.differencing aml

# Progressive visualization Demo: quantify visual convergence as data arrives
# Datasets are automatically downloaded on first use.
python -m shapegrid.progressive gaia                # Stellar distributions
python -m shapegrid.progressive ny-taxi-randomized  # Trip distance vs. fare
python -m shapegrid.progressive ny-taxi-timeseries  # Pickup date vs. fare
python -m shapegrid.progressive earthquakes         # Geographic earthquake distributions
```

## Datasets Used

The demonstrations use a combination of synthetic and real-world datasets
from biomedical research, astronomy, transportation, and seismology.

| Dataset                                              | Description                                                                                 | Measurements                         | Application                 |
|------------------------------------------------------|---------------------------------------------------------------------------------------------|--------------------------------------|-----------------------------|
| [Synthetic](data/similarity/synthetic/README.md)     | Geometric shapes and point distributions with varying structures and densities.             | X and Y coordinates                  | Similarity and differencing |
| [FlowCAP-II AML](data/similarity/aml/README.md)      | Flow cytometry measurements from individuals with and without acute myeloid leukemia (AML). | CD45 and CD34 protein markers        | Similarity and differencing |
| [Gaia](data/progressive/README.md)                   | Approximately 30 million stars from the Gaia astronomical catalog.                          | Stellar color and absolute magnitude | Progressive visualization   |
| [NYC Taxi (Randomized)](data/progressive/README.md)  | Approximately 41 million NYC yellow taxi trips from 2024, in randomized order.              | Trip distance and fare amount        | Progressive visualization   |
| [NYC Taxi (Time Series)](data/progressive/README.md) | The same NYC taxi dataset in chronological order.                                           | Pickup date and fare amount          | Progressive visualization   |
| [USGS Earthquakes](data/progressive/README.md)       | Approximately 4.8 million earthquake records from around the world.                         | Longitude and latitude               | Progressive visualization   |

Dataset are included in this repository. The progressive visualization datasets
are download on the first use due to large size.

## Scatterplot Similarity Score Demo

The application displays two scatterplots, their corresponding color-encoded ShapeGrids,
and their global, local, and density similarity scores. These scores quantify different
aspects of visual similarity between the scatterplots. Use the Previous and Next buttons
to navigate through the scatterplot comparisons.

![Scatterplot Similarity Score Demo](docs/scoring-demo.png)

## Scatterplot Progressive Visualization Demo

Progressive visualization allows users to explore large datasets while additional data
is being loaded and incorporated into a visualization. ShapeGrid quantifies how much
the visualization changes as more data becomes available, allowing users to assess
visual convergence and determine when progressive visualization can be stopped.

The application displays scatterplot as it evolves with more data, their corresponding
ShapeGrids, visual change rate, and consecutive-step similarity scores. As the
visualization stabilizes, similarity scores between successive scatterplots are
expected to remain high, while the visual change rate is expected to decrease.

![Progressive Visualization Demo](docs/progressive-demo.png)

## Scatterplot Differencing Demo: Synthetic Datasets

The application displays two scatterplots and two ShapeGrid views highlighting their
visual similarities and differences, along with their similarity scores. The occupancy-based
view (bottom left) highlights in red every grid cell that contains points in only one
scatterplot. The density-aware view (bottom right) highlights substantial density
differences in red. These occur when a grid cell is empty in one scatterplot and has
medium or high density in the other, or when it has low density in one and high density
in the other. In both views, the remaining cells show the reference scatterplot's
density in shades of blue, with empty cells shown in gray. This allows users to
visually locate differences between scatterplots rather than relying solely on numerical
similarity scores.

![Scatterplot Differencing Demo](docs/differencing-synthetic.png)

## Biomedical Application: Acute Myeloid Leukemia (AML)

This example explores whether ShapeGrid can help detect Acute Myeloid Leukemia (AML)
by comparing scatterplots of blood cell measurements from healthy individuals and
patients with AML. ShapeGrid enables both visual identification of differences
between individual samples and quantitative comparison across hundreds of samples.

### Visual Differencing

ShapeGrid highlights differences in grid cell occupancy (bottom left) and substantial
differences in point density (bottom right). Both views highlight a dense cluster in the
upper half of the AML scatterplot that is largely absent from the healthy scatterplot. The
similarity scores quantify differences in overall structure, local structure, and density.
The interactive demonstration includes six pairs of scatterplots: two comparing healthy
subjects with each other, two comparing healthy subjects with AML subjects, and two comparing
AML subjects with each other.

![AML Scatterplot Differencing Demo](docs/differencing-aml.png)

### Quantitative Similarity Analysis

Beyond the interactive demonstration, we conducted a large-scale similarity
analysis using the complete FlowCAP-II AML dataset to understand how cell
distributions vary within and between healthy and AML populations. The full
dataset and analysis script are not included in this repository. The methodology
and results are presented here for reference to illustrate ShapeGrid's potential
for large-scale scatterplot similarity analysis.

To understand how cell distributions vary within and between healthy and AML
populations, ShapeGrid was applied to all 359 subjects in the FlowCAP-II AML
dataset (316 non-AML and 43 AML). Each subject was represented by a scatterplot
of CD45 and CD34 measurements. Comparing every subject with every other subject
resulted in 64,261 unique pairwise comparisons.

All scatterplots were rendered using a marker size of 3 points squared, common
axis limits of 0–1023, and a resulting grid resolution of 72 × 72. Local and
density similarity scores were averaged across both comparison directions.

| Comparison group |  Pairs | Mean global similarity | Mean local similarity | Mean density similarity |
|------------------|-------:|-----------------------:|----------------------:|------------------------:|
| Healthy–Healthy  | 49,770 |                 79.06% |                59.42% |                  41.03% |
| Healthy–AML      | 13,588 |                 72.63% |                52.15% |                  29.04% |
| AML–AML          |    903 |                 70.30% |                51.47% |                  26.66% |

Healthy subjects exhibit the highest similarity across all three metrics,
indicating relatively consistent cell distributions. Healthy–AML comparisons
yield lower similarity scores, while AML–AML comparisons yield the lowest
scores, indicating greater variability among AML subjects.

These findings are consistent with
[previous research on the FlowCAP-II AML dataset](https://doi.org/10.3389/fonc.2016.00188),
which identified greater heterogeneity among AML subjects using cell clustering
and template-based analysis. ShapeGrid captures similar patterns without
domain-specific training, demonstrating its potential to support disease
detection through quantitative and visual comparison of cell distributions.

This example demonstrates exploratory visual analysis; clinical diagnostic
accuracy has not been evaluated.
