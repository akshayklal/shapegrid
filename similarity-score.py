"""Interactive pairwise scatterplot comparison using ShapeGrid.

Run from the project root: python demo.py
"""
import math
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import Patch, Rectangle
from matplotlib.widgets import Button
import numpy as np
import pandas as pd

import shapegrid

DATA_DIR = Path(__file__).resolve().parent / 'data' / 'similarity'
X_COL, Y_COL = 'x', 'y'
GRAPH_WIDTH = GRAPH_HEIGHT = 6  # Nominal plot dimensions, in inches
MARKER_DIAMETER = 2 * 24 * 12 * math.tan(math.radians(1 / 60) / 2) * 72
MARKER_SIZE = MARKER_DIAMETER ** 2  # Matplotlib marker area in points squared
GRID_SIZE_FACTOR = 2
SCAN_TOLERANCE = 0.3  # Original adaptive scan preference
GRID_COLORS = [
    ('low', '#A7C7E7', 0.7, 'Low density'),
    ('mid', '#6495ED', 0.7, 'Medium density'),
    ('high', '#0047AB', 0.7, 'High density'),
    ('inner', '#008B8B', 0.5, 'Inner space'),
    ('outer', 'gray', 0.5, 'Outer space'),
]

COMPARISON_PAIRS = [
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


def load_data(name):
    data = pd.read_csv(DATA_DIR / f'{name}.csv')
    data = data[[X_COL, Y_COL]].apply(pd.to_numeric, errors='coerce')
    data = data.replace([np.inf, -np.inf], np.nan).dropna()
    if data.empty:
        raise ValueError(f'No valid x/y points in {name}.csv')
    return data


def common_limits(first, second, column):
    """Shared limits, without independently rescaling either dataset."""
    low = min(first[column].min(), second[column].min())
    high = max(first[column].max(), second[column].max())
    padding = 0.05 * (high - low) if high > low else 0.5
    return low - padding, high + padding


def draw_scatter(ax, data, title, x_limits, y_limits):
    ax.clear()
    ax.set_box_aspect(1)
    ax.scatter(data[X_COL], data[Y_COL], s=MARKER_SIZE,
               marker='o', color='#D2691E', alpha=0.5)
    ax.set(xlim=x_limits, ylim=y_limits, xlabel='X', ylabel='Y', title=title)
    ax.title.set_fontsize(16)
    ax.xaxis.label.set_fontsize(14)
    ax.yaxis.label.set_fontsize(14)
    ax.tick_params(axis='x', labelrotation=45)
    ax.grid(True)


def draw_grid(ax, grid, direction, title):
    ax.clear()
    ax.set_box_aspect(1)
    nx, ny = grid['occupied'].shape
    # Draw individual cells using the original research application's method.
    for category, color, alpha, _ in GRID_COLORS:
        key = f'{direction}_{category}' if category in ('inner', 'outer') else category
        for x, y in np.argwhere(grid[key]):
            ax.add_patch(Rectangle((x, y), 1, 1, color=color, alpha=alpha))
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
    ax.title.set_fontsize(16)
    ax.xaxis.label.set_fontsize(14)
    ax.yaxis.label.set_fontsize(14)


def main():
    data = {name: load_data(name) for name in {n for pair in COMPARISON_PAIRS for n in pair}}
    fig, axes = plt.subplots(2, 2, figsize=(2 * GRAPH_WIDTH, 2 * GRAPH_HEIGHT), dpi=80)
    fig.subplots_adjust(left=0.125, right=0.90, top=0.88, bottom=0.19,
                        wspace=0.20, hspace=0.30)
    fig.suptitle('Scatter plot comparison using ShapeGrid', fontsize=20, y=0.98)
    score_text = fig.text(0.5, 0.095, '', ha='center', fontsize=14)
    fig.legend(handles=[Patch(facecolor=color, alpha=alpha, label=label)
                        for _, color, alpha, label in GRID_COLORS],
               loc='lower center', bbox_to_anchor=(0.5, 0.050),
               ncol=5, fontsize=12, frameon=False)
    prev_button = Button(fig.add_axes([0.27, 0.008, 0.15, 0.035]), 'Previous')
    next_button = Button(fig.add_axes([0.58, 0.008, 0.15, 0.035]), 'Next')
    counter = fig.text(0.5, 0.025, '', ha='center', va='center')
    index = 0

    def display():
        first_name, second_name = COMPARISON_PAIRS[index]
        first, second = data[first_name], data[second_name]
        x_limits = common_limits(first, second, X_COL)
        y_limits = common_limits(first, second, Y_COL)
        draw_scatter(axes[0, 0], first, f'Reference: {first_name.replace("_", " ")}', x_limits, y_limits)
        draw_scatter(axes[0, 1], second, f'Comparison: {second_name.replace("_", " ")}', x_limits, y_limits)
        fig.canvas.draw()
        # Reproduce the original research demo's nominal-size grid resolution.
        cell_width = GRID_SIZE_FACTOR * MARKER_DIAMETER
        nx = int(GRAPH_WIDTH * 72 // cell_width)
        ny = int(GRAPH_HEIGHT * 72 // cell_width)
        grids = [shapegrid.create_shape_grid(shapegrid.bin_points(
            frame[X_COL].to_numpy(), frame[Y_COL].to_numpy(),
            nx, ny, x_limits, y_limits)) for frame in (first, second)]
        scores = shapegrid.compare_shape_grids(*grids, tolerance=SCAN_TOLERANCE)
        direction = scores['direction']
        draw_grid(axes[1, 0], grids[0], direction, 'Reference ShapeGrid')
        draw_grid(axes[1, 1], grids[1], direction, 'Comparison ShapeGrid')
        score_text.set_text('    '.join(
            rf'$S_{{{key}}}$: {scores[key]:.2f}%'
            for key in ('global', 'local', 'density')))
        counter.set_text(f'{index + 1} / {len(COMPARISON_PAIRS)}')
        fig.canvas.draw_idle()

    def navigate(step):
        nonlocal index
        index = (index + step) % len(COMPARISON_PAIRS)
        display()

    prev_button.on_clicked(lambda event: navigate(-1))
    next_button.on_clicked(lambda event: navigate(1))
    fig.canvas.mpl_connect('key_press_event', lambda event: (
        navigate(-1) if event.key == 'left' else navigate(1) if event.key == 'right' else None))
    display()
    plt.show()


if __name__ == '__main__':
    main()
