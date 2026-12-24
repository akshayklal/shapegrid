"""Interactive scatterplot differencing using ShapeGrid.

The bottom row shows all occupancy differences on the left and substantial
density differences on the right. Scores use the original grids.

Run from the project root: python -m shapegrid.differencing [synthetic|aml]
"""
import argparse
import math
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import Patch
from matplotlib.widgets import Button
import numpy as np
import pandas as pd

import shapegrid

DATA_DIR = Path(__file__).resolve().parent.parent / "data" / "similarity"
X_COL, Y_COL = 'x', 'y'
GRAPH_WIDTH = GRAPH_HEIGHT = 6  # Nominal plot dimensions, in inches
MARKER_DIAMETER = 2 * 24 * 12 * math.tan(math.radians(1 / 60) / 2) * 72
MARKER_SIZE = MARKER_DIAMETER ** 2  # Matplotlib marker area in points squared
GRID_SIZE_FACTOR = 2
SCAN_TOLERANCE = 0.3  # Original adaptive scan preference

SYNTHETIC_PAIRS = [
    ('hollow_circle', 'hollow_ellipse'),
    ('hollow_circle', 'circle'),
    ('hollow_circle', 'arc'),
    ('hollow_circle', 'spiral'),
    ('circle', 'circle'),
    ('circle', 'ellipse'),
    ('circle', 'arc'),
    ('circle', 'spiral'),
    ('dense_line', 'dense_line'),
    ('dense_line', 'medium_line'),
    ('dense_line', 'sparse_line'),
]


AML_PAIRS = [
    ('healthy-0001', 'healthy-0164'),
    ('healthy-0001', 'healthy-0179'),
    ('healthy-0030', 'aml-0174'),
    ('healthy-0035', 'aml-0165'),
    ('aml-0067', 'aml-0174'),
    ('aml-0151', 'aml-0205'),
]
AML_LIMITS = (0, 1023)
AML_MARKER_SIZE = 3


def load_data(name, dataset):
    data = pd.read_csv(DATA_DIR / dataset / f'{name}.csv')
    data = data[[X_COL, Y_COL]].apply(pd.to_numeric, errors='coerce')
    data = data.replace([np.inf, -np.inf], np.nan).dropna()
    if dataset == 'aml':
        data = data[data[X_COL].between(*AML_LIMITS) & data[Y_COL].between(*AML_LIMITS)]
    if data.empty:
        raise ValueError(f'No valid x/y points in {name}.csv')
    return data


def common_limits(first, second, column):
    """Shared limits, without independently rescaling either dataset."""
    low = min(first[column].min(), second[column].min())
    high = max(first[column].max(), second[column].max())
    padding = 0.05 * (high - low) if high > low else 0.5
    return low - padding, high + padding


def draw_scatter(ax, data, title, x_limits, y_limits, dataset):
    ax.clear()
    ax.set_box_aspect(1)
    ax.scatter(data[X_COL], data[Y_COL], s=AML_MARKER_SIZE if dataset == 'aml' else MARKER_SIZE,
               marker='o', color='#D2691E', alpha=0.5,
               **({'linewidths': 0} if dataset == 'aml' else {}))
    ax.set(xlim=x_limits, ylim=y_limits, xlabel='CD45-ECD-6' if dataset == 'aml' else 'X',
           ylabel='CD34-PC5' if dataset == 'aml' else 'Y', title=title)
    ax.title.set_fontsize(13)
    ax.xaxis.label.set_fontsize(14)
    ax.yaxis.label.set_fontsize(14)
    if dataset == 'aml':
        ax.grid(alpha=0.25)
    else:
        ax.tick_params(axis='x', labelrotation=45)
        ax.grid(True)


def draw_difference(ax, first, second, direction, dataset, *, density_aware=False):
    ax.clear()
    ax.set_box_aspect(1)
    nx, ny = first['occupied'].shape
    title = ('(d) Density-aware differences' if density_aware
             else '(c) Occupancy-based differences')
    image = shapegrid.shape_grid_difference_image(
        first, second, direction, density_aware=density_aware
    )
    if dataset == 'aml':
        ax.imshow(image, origin='lower', extent=(*AML_LIMITS, *AML_LIMITS),
                  interpolation='nearest', aspect='auto')
        ax.set(xlim=AML_LIMITS, ylim=AML_LIMITS, title=title,
               xlabel='CD45-ECD-6', ylabel='CD34-PC5')
        ax.title.set_fontsize(13)
        ax.xaxis.label.set_fontsize(14)
        ax.yaxis.label.set_fontsize(14)
        return
    ax.imshow(image, origin='lower', extent=(0, nx, 0, ny),
              interpolation='nearest', aspect='auto')
    ax.set_xlim(0, nx)
    ax.set_ylim(0, ny)
    ax.set_xticks(np.arange(0, nx + 1, 5))
    ax.set_yticks(np.arange(0, ny + 1, 5))
    ax.set_xticks(np.arange(nx + 1), minor=True)
    ax.set_yticks(np.arange(ny + 1), minor=True)
    ax.grid(False, which='both')

    for x in range(nx + 1):
        ax.axvline(x, color='gray', linewidth=0.5, alpha=0.7, zorder=3)

    for y in range(ny + 1):
        ax.axhline(y, color='gray', linewidth=0.5, alpha=0.7, zorder=3)

    ax.tick_params(which='minor', bottom=False, left=False)
    ax.set(title=title, xlabel='X Grid Cells', ylabel='Y Grid Cells')
    ax.title.set_fontsize(13)
    ax.xaxis.label.set_fontsize(14)
    ax.yaxis.label.set_fontsize(14)


def sample_label(name):
    """Format sample names for display without changing CSV identifiers."""
    if name.startswith('aml-'):
        return 'AML-' + name[4:]
    return name.replace('_', ' ').capitalize()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('dataset', nargs='?', choices=('synthetic', 'aml'),
                        default='synthetic')
    dataset = parser.parse_args().dataset
    pairs = AML_PAIRS if dataset == 'aml' else SYNTHETIC_PAIRS
    try:
        data = {name: load_data(name, dataset) for name in {n for pair in pairs for n in pair}}
    except (OSError, ValueError, KeyError) as exc:
        parser.error(str(exc))
    # Narrow the canvas while keeping panel height (and AML grid resolution) unchanged.
    fig, axes = plt.subplots(2, 2, figsize=(10.2, 2 * GRAPH_HEIGHT), dpi=80)
    fig.subplots_adjust(left=0.11, right=0.97, top=0.915, bottom=0.175,
                        wspace=0.25, hspace=0.36)
    fig.suptitle('Scatter plot differencing using ShapeGrid', fontsize=20, y=0.98)
    if dataset == 'aml':
        fig.suptitle('ShapeGrid differencing using FlowCAP-II AML dataset', fontsize=20, y=0.98)
    score_text = fig.text(0.5, 0.105, '', ha='center', fontsize=14)
    fig.legend(handles=[Patch(facecolor=color, alpha=alpha,
                              label='Empty space' if category == 'outer' else label)
                        for category, color, alpha, label in shapegrid.GRID_COLORS
                        if category != 'inner'] +
               [Patch(facecolor=shapegrid.DIFFERENCE_COLOR[0],
                      alpha=shapegrid.DIFFERENCE_COLOR[1], label="Differences")],
               loc='lower center', bbox_to_anchor=(0.5, 0.050),
               ncol=5, fontsize=11, columnspacing=1.3, handlelength=1.5, frameon=False)
    prev_button = Button(fig.add_axes([0.27, 0.008, 0.15, 0.035]), 'Previous')
    next_button = Button(fig.add_axes([0.58, 0.008, 0.15, 0.035]), 'Next')
    # Matplotlib holds weak references to widget callbacks. Keep both buttons
    # alive for the figure's lifetime even when show() returns immediately.
    fig._shapegrid_buttons = (prev_button, next_button)
    counter = fig.text(0.5, 0.025, '', ha='center', va='center')
    index = 0

    def display():
        first_name, second_name = pairs[index]
        first, second = data[first_name], data[second_name]
        x_limits = AML_LIMITS if dataset == 'aml' else common_limits(first, second, X_COL)
        y_limits = AML_LIMITS if dataset == 'aml' else common_limits(first, second, Y_COL)
        draw_scatter(axes[0, 0], first, f'(a) Reference ({sample_label(first_name)})', x_limits, y_limits, dataset)
        draw_scatter(axes[0, 1], second, f'(b) Comparison ({sample_label(second_name)})', x_limits, y_limits, dataset)
        fig.canvas.draw()
        if dataset == 'aml':
            nx, ny = shapegrid.grid_dimensions(axes[0, 0], AML_MARKER_SIZE, GRID_SIZE_FACTOR)
        else:
            # Preserve the original synthetic demo's nominal-size grid resolution.
            cell_width = GRID_SIZE_FACTOR * MARKER_DIAMETER
            nx = int(GRAPH_WIDTH * 72 // cell_width)
            ny = int(GRAPH_HEIGHT * 72 // cell_width)
        grids = [shapegrid.create_shape_grid(shapegrid.bin_points(
            frame[X_COL].to_numpy(), frame[Y_COL].to_numpy(),
            nx, ny, x_limits, y_limits)) for frame in (first, second)]
        scores = shapegrid.compare_shape_grids(*grids, tolerance=SCAN_TOLERANCE)
        direction = scores['direction']
        draw_difference(axes[1, 0], *grids, direction, dataset)
        draw_difference(axes[1, 1], *grids, direction, dataset, density_aware=True)
        score_text.set_text('    '.join(
            rf'$S_{{{key}}}$: {scores[key]:.2f}%'
            for key in ('global', 'local', 'density')))
        counter.set_text(f'{index + 1} / {len(pairs)}')
        fig.canvas.draw_idle()

    def navigate(step):
        nonlocal index
        index = (index + step) % len(pairs)
        display()

    prev_button.on_clicked(lambda event: navigate(-1))
    next_button.on_clicked(lambda event: navigate(1))
    fig.canvas.mpl_connect('key_press_event', lambda event: (
        navigate(-1) if event.key == 'left' else navigate(1) if event.key == 'right' else None))
    display()
    plt.show()


if __name__ == '__main__':
    main()
