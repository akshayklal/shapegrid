# Synthetic Scatterplot Datasets

This directory contains nine synthetic datasets representing geometric shapes and
linear point distributions. These datasets are used to demonstrate how ShapeGrid
quantifies visual similarities between scatterplots and highlights where they differ.
The shapes allow comparisons of overall structure, inner space, orientation, and
point density. Each CSV file contains the X and Y coordinates of the points in a
scatterplot, along with metadata describing the shape and point counts.

| Dataset | Description | Points |
|---------|-------------|-------:|
| `arc.csv` | Arc-shaped point distribution | 500 |
| `circle.csv` | Filled circular distribution | 1,000 |
| `dense_line.csv` | Densely sampled linear distribution | 963 |
| `ellipse.csv` | Filled elliptical distribution | 1,000 |
| `hollow_circle.csv` | Circular ring with an empty center | 1,000 |
| `hollow_ellipse.csv` | Elliptical ring with an empty center | 1,000 |
| `medium_line.csv` | Moderately sampled linear distribution | 476 |
| `sparse_line.csv` | Sparsely sampled linear distribution | 100 |
| `spiral.csv` | Spiral-shaped point distribution | 987 |
| **Total** | | **7,026** |

The point counts above reflect the actual number of data rows in each CSV file,
excluding the header. The requested and actual point counts differ for some
datasets. The CSV files contain the following columns:

| Column | Description |
|--------|-------------|
| `x` | X coordinate of the point |
| `y` | Y coordinate of the point |
| `shape_family` | Shape family (`circular` or `line`) |
| `shape` | Name of the synthetic shape |
| `requested_points` | Requested number of points during generation |
| `actual_points` | Actual number of points in the dataset |

The synthetic datasets are included directly in the repository and do not require
any additional downloads. The scoring and differencing demos use the `x` and `y`
columns to construct scatterplots and ShapeGrids.
