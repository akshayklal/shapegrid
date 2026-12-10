# ShapeGrid

A Color-Encoded Grid for Quantifying Scatter Plot Similarity

**Best Poster Award — EuroVis 2026**

## Overview

ShapeGrid is a color-encoded grid representation for computing similarity scores aligned with human perception of scatter plot similarity.

ShapeGrid divides a scatter plot into equal-sized grid cells and classifies them as occupied, inner space, or outer space. Occupied cells are further classified into density levels. Corresponding cells across two ShapeGrids are compared to quantify visual similarity.

Potential applications include:

- Perceptual convergence in progressive visualization.
- Retrieval of visually similar scatter plots.
- Evaluation of sampling techniques.
- Quantification of visual differences between scatter plots.

![ShapeGrid Demo](docs/shapegrid-demo.png)

## Similarity Scores

ShapeGrid provides multiple similarity scores:

| Score | Description |
|---|---|
| `S_global` | Overall shape and structural similarity |
| `S_local` | Fine-grained structural similarity, excluding outer space |
| `S_density` | Relative density distribution similarity |
| `S_sampling` | Similarity score designed for sampling comparisons |

`S_sampling` is an extension beyond the three similarity scores documented in the EuroVis 2026 publication.

## Installation

Clone the repository:

```bash
git clone https://github.com/akshayklal/shapegrid.git
cd shapegrid
```

Create and activate a Python virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Install the required dependencies:

```bash
python -m pip install -r requirements.txt
```

## Demo

Run the interactive scatter plot comparison application:

```bash
python demo.py
```

The application displays two scatter plots, their corresponding color-encoded ShapeGrids, and their similarity scores. Use the Previous and Next buttons to navigate through predefined comparisons.

The example datasets are included in the `data/` directory.

## Publication

ShapeGrid was presented at EuroVis 2026, where it received the **Best Poster Award**.

In the published perceptual evaluation involving 193 participants and 24 scatter plot comparisons, ShapeGrid achieved a Spearman rank correlation of 0.94 with human similarity judgments.

- [Published Paper](docs/shapegrid_paper.pdf)
- [Conference Poster](docs/shapegrid_poster.pdf)
- [Supplementary Material](docs/shapegrid-supplementary.pdf)
- [Eurographics Digital Library](https://doi.org/10.2312/evpd.20261019)

## Citation

If you use ShapeGrid in your research, please cite:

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

## License

The ShapeGrid software is released under the [MIT License](LICENSE). The included research publications retain their respective copyright and licensing terms.
