"""Minimal ShapeGrid construction and comparison functions."""

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.colors import to_rgb
from pathlib import Path


GRID_SIZE_FACTOR = 2
DIFFERENCE_COLOR = ("red", 0.5)

GRID_COLORS = [
    ('low', '#A7C7E7', 0.7, 'Low density'),
    ('mid', '#6495ED', 0.7, 'Medium density'),
    ('high', '#0047AB', 0.7, 'High density'),
    ('inner', '#008B8B', 0.5, 'Inner space'),
    ('outer', 'gray', 0.5, 'Outer space'),
]


def grid_dimensions(ax, marker_size, grid_size_factor=GRID_SIZE_FACTOR):
    """Calculate x/y cell counts from axes size, using cells twice the marker diameter."""
    marker_diameter_points = np.sqrt(marker_size)
    cell_size_points = grid_size_factor * marker_diameter_points
    bounds = ax.get_window_extent()
    return (
        max(1, int(bounds.width * 72 / ax.figure.dpi / cell_size_points)),
        max(1, int(bounds.height * 72 / ax.figure.dpi / cell_size_points)),
    )


def grid_edges(limits, num_cells, shift=0.0):
    """Fixed plot edges with shifted, uniformly spaced interior boundaries.

    ``shift`` is a fraction of a nominal cell width in [0, 1). Positive
    shifts move interior boundaries toward the lower axis limit, just as in
    the original 24-plot grid-shift experiment. The interior cell width and
    cell count remain constant; only the clipped edge cells change width.
    """
    if not np.isfinite(shift) or not 0 <= shift < 1:
        raise ValueError("Grid shift must be a finite fraction in [0, 1)")
    low, high = limits
    cell_width = (high - low) / num_cells
    internal_edges = low + (np.arange(1, num_cells) - shift) * cell_width
    return np.concatenate(([low], internal_edges, [high]))


def bin_points(x, y, num_x, num_y, x_limits, y_limits,
               shift_x=0.0, shift_y=0.0):
    """Bin visible points; optionally shift interior grid boundaries.

    Zero shift uses the original binning implementation unchanged. A shift
    moves grid lines, not points, and preserves the original number of cells.
    """
    x_min, x_max = x_limits
    y_min, y_max = y_limits
    visible = (x >= x_min) & (x <= x_max) & (y >= y_min) & (y <= y_max)
    x = x[visible]
    y = y[visible]

    if shift_x == 0.0:
        x_bins = ((x - x_min) * num_x / (x_max - x_min)).astype(np.int32)
    else:
        x_bins = (np.searchsorted(grid_edges(x_limits, num_x, shift_x),
                                  x, side="right") - 1).astype(np.int32)

    if shift_y == 0.0:
        y_bins = ((y - y_min) * num_y / (y_max - y_min)).astype(np.int32)
    else:
        y_bins = (np.searchsorted(grid_edges(y_limits, num_y, shift_y),
                                  y, side="right") - 1).astype(np.int32)

    np.clip(x_bins, 0, num_x - 1, out=x_bins)
    np.clip(y_bins, 0, num_y - 1, out=y_bins)
    flat_bins = x_bins.astype(np.int64) * num_y + y_bins
    return np.bincount(flat_bins, minlength=num_x * num_y).reshape(num_x, num_y)


def create_shape_grid(counts):
    """Label cell densities and inner/outer empty cells for both scan directions."""
    occupied = counts > 0
    nonzero = counts[occupied]
    q33, q66 = np.percentile(nonzero, [33, 66]) if nonzero.size else (0, 0)

    grid = {
        "occupied": occupied,
        "low": occupied & (counts <= q33),
        "mid": (counts > q33) & (counts <= q66),
        "high": counts > q66,
    }

    vertical_inner = np.zeros_like(occupied)
    for x in range(occupied.shape[0]):
        cells = np.flatnonzero(occupied[x])
        if cells.size:
            vertical_inner[x, cells[0] : cells[-1] + 1] = ~occupied[x, cells[0] : cells[-1] + 1]

    horizontal_inner = np.zeros_like(occupied)
    for y in range(occupied.shape[1]):
        cells = np.flatnonzero(occupied[:, y])
        if cells.size:
            horizontal_inner[cells[0] : cells[-1] + 1, y] = ~occupied[cells[0] : cells[-1] + 1, y]

    grid["vertical_inner"] = vertical_inner
    grid["horizontal_inner"] = horizontal_inner
    grid["vertical_outer"] = ~(occupied | vertical_inner)
    grid["horizontal_outer"] = ~(occupied | horizontal_inner)
    return grid



def _select_scan_direction(delta_vertical, delta_horizontal, tolerance):
    """Choose greater directional change; vertical wins ties and near-ties.

    A tolerance of 0.0 disables the near-tie preference entirely.
    A tolerance of 0.3 reproduces the original ShapeGrid preference.
    """
    if not np.isfinite(tolerance) or not 0 <= tolerance < 1:
        raise ValueError("tolerance must be a finite fraction in [0, 1)")
    larger = max(delta_vertical, delta_horizontal)
    if larger == 0 or delta_vertical >= delta_horizontal:
        return "vertical"
    if (delta_horizontal - delta_vertical) < tolerance * larger:
        return "vertical"
    return "horizontal"


def compare_shape_grids(first, second, tolerance=0.0, scan_mode="adaptive"):
    """Compare grids using fixed scans or three structural-change selectors.

    Selection modes (all use the same optional tolerance and vertical tie-break):
      adaptive: original per-column/per-row occupied-count differences.
      inner_change: symmetric differences between directional inner-cell masks.
      inner_occupied_change: per-column/per-row count differences in occupied
          plus directional inner-space cells (outer cells excluded).

    Default tolerance=0.0 disables the original 30% near-tie preference for
    the ablation. Pass tolerance=0.3 to restore the original selection rule.
    The original four scores are unchanged. Two additional global scores
    use the same total-cell denominator:
      global_strict: exact structural and density classification.
      global_relaxed: exact or adjacent classification in the ordered
          sequence inner, low, mid, high. Outer cells match only outer.
    """
    valid_modes = (
        "vertical", "horizontal", "adaptive",
        "inner_change", "inner_occupied_change",
    )
    if scan_mode not in valid_modes:
        raise ValueError(f"scan_mode must be one of {valid_modes!r}")

    if scan_mode == "adaptive":
        # Original structural-change definition: occupied counts per column/row.
        delta_vertical = np.abs(
            first["occupied"].sum(1) - second["occupied"].sum(1)
        ).sum()
        delta_horizontal = np.abs(
            first["occupied"].sum(0) - second["occupied"].sum(0)
        ).sum()
    elif scan_mode == "inner_change":
        # First inner-space experiment: direct positional disagreement between
        # vertical versus horizontal inner masks. Occupied cells are excluded.
        delta_vertical = np.count_nonzero(
            first["vertical_inner"] ^ second["vertical_inner"]
        )
        delta_horizontal = np.count_nonzero(
            first["horizontal_inner"] ^ second["horizontal_inner"]
        )
    elif scan_mode == "inner_occupied_change":
        # Second experiment: use occupied + inner-space cells along each
        # scanline, keeping the original column/row change definition.
        vertical_1 = first["occupied"] | first["vertical_inner"]
        vertical_2 = second["occupied"] | second["vertical_inner"]
        horizontal_1 = first["occupied"] | first["horizontal_inner"]
        horizontal_2 = second["occupied"] | second["horizontal_inner"]

        # Arrays are (num_columns, num_rows). Summing axis=1 counts
        # within columns; summing axis=0 counts within rows.
        delta_vertical = np.abs(vertical_1.sum(1) - vertical_2.sum(1)).sum()
        delta_horizontal = np.abs(horizontal_1.sum(0) - horizontal_2.sum(0)).sum()

    if scan_mode in ("vertical", "horizontal"):
        direction = scan_mode
    else:
        direction = _select_scan_direction(
            delta_vertical, delta_horizontal, tolerance
        )

    inner_1 = first[f"{direction}_inner"]
    inner_2 = second[f"{direction}_inner"]
    outer_1 = first[f"{direction}_outer"]
    outer_2 = second[f"{direction}_outer"]
    occupied_1 = first["occupied"]
    occupied_2 = second["occupied"]

    total = occupied_1.size

    O1 = np.count_nonzero(occupied_1)
    O2 = np.count_nonzero(occupied_2)

    M_occupied = np.count_nonzero(occupied_1 & occupied_2)
    M_inner = np.count_nonzero(inner_1 & inner_2)
    M_outer = np.count_nonzero(outer_1 & outer_2)

    global_matches = M_occupied + M_inner + M_outer
    local_total = O1 + np.count_nonzero(inner_1)
    density_levels = ("low", "mid", "high")
    density_matches = sum(
        np.count_nonzero(first[level] & second[level])
        for level in density_levels
    )

    # Strict: all classifications must match exactly.
    strict_matches = M_inner + M_outer + density_matches

    # Relaxed: additionally match adjacent classifications at the same
    # grid position. Outer cells are excluded from the adjacency sequence.
    first_levels = (inner_1,) + tuple(first[level] for level in density_levels)
    second_levels = (inner_2,) + tuple(second[level] for level in density_levels)
    relaxed_matches = strict_matches
    for i in range(len(first_levels) - 1):
        relaxed_matches += np.count_nonzero(
            (first_levels[i] & second_levels[i + 1])
            | (first_levels[i + 1] & second_levels[i])
        )

    s_global = 100 * global_matches / total if total else 0
    occupancy_ratio = min(O1, O2) / max(O1, O2) if max(O1, O2) else 1.0

    return {
        "global": s_global,
        "local": 100 * (M_occupied + M_inner) / local_total if local_total else 0,
        "density": 100 * density_matches / O1 if O1 else 0,
        "extent": s_global * occupancy_ratio,
        "direction": direction,
        "global_strict": 100 * strict_matches / total if total else 0,
        "global_relaxed": 100 * relaxed_matches / total if total else 0,
    }



def shapegrid_similarity(reference_data, comparison_data, ax, x_col, y_col, marker_size,
                         reference_id=None, comparison_id=None, output_dir=None,
                         grid_size_factor=GRID_SIZE_FACTOR,
                         grid_shift_x=0.0, grid_shift_y=0.0,
                         grid_shift_mode="shared", scan_mode="adaptive",
                         scan_tolerance=0.0):
    """Build and compare grids for two dataframes using the same axes and marker size.

    Call after drawing the final layout so the axes dimensions are accurate.
    Provide plot IDs and an output directory to save scatterplots beside their grids.

    Grid-shift experiments (fractions of one nominal cell width):
      * ``grid_shift_mode="comparison_only"``: reference grid stays at (0, 0),
        comparison grid moves. Use identical input data to reproduce the
        original fixed-reference MAUP shift stress test.
      * ``grid_shift_mode="shared"``: both grids move together. Use different
        input plots to measure sensitivity to a shared, arbitrary grid origin.

    Scan-direction ablation:
      * ``scan_mode="adaptive"`` (default): original occupied-count selector.
      * ``scan_mode="vertical"``: fixed vertical classification.
      * ``scan_mode="horizontal"``: fixed horizontal classification.
      * ``scan_mode="inner_change"``: select using directional inner-cell
        mask disagreement (symmetric difference between the two plots).
      * ``scan_mode="inner_occupied_change"``: select using directional
        count differences for occupied + inner cells; outer space excluded.

    ``scan_tolerance=0.0`` (default) disables the original near-tie margin;
    ties still select vertical. Use ``scan_tolerance=0.3`` to reproduce the
    original adaptive selection threshold. This parameter does not change
    either fixed scanning mode or the similarity formulas.

    With the default (0, 0) shift, adaptive scan, and scan_tolerance=0.3,
    behavior matches the original module. Interior cell sizes and cell
    counts do not change with
    shift; the outer plot limits remain fixed, producing clipped edge cells.
    """
    if grid_shift_mode not in ("comparison_only", "shared"):
        raise ValueError("grid_shift_mode must be 'comparison_only' or 'shared'")
    for shift in (grid_shift_x, grid_shift_y):
        if not np.isfinite(shift) or not 0 <= shift < 1:
            raise ValueError("Grid shifts must be finite fractions in [0, 1)")

    num_x, num_y = grid_dimensions(ax, marker_size, grid_size_factor)
    reference_shift_x = grid_shift_x if grid_shift_mode == "shared" else 0.0
    reference_shift_y = grid_shift_y if grid_shift_mode == "shared" else 0.0

    reference_grid = create_shape_grid(bin_points(
        reference_data[x_col].to_numpy(), reference_data[y_col].to_numpy(),
        num_x, num_y, ax.get_xlim(), ax.get_ylim(),
        shift_x=reference_shift_x, shift_y=reference_shift_y,
    ))
    comparison_grid = create_shape_grid(bin_points(
        comparison_data[x_col].to_numpy(), comparison_data[y_col].to_numpy(),
        num_x, num_y, ax.get_xlim(), ax.get_ylim(),
        shift_x=grid_shift_x, shift_y=grid_shift_y,
    ))
    scores = compare_shape_grids(
        reference_grid, comparison_grid, scan_mode=scan_mode,
        tolerance=scan_tolerance,
    )
    if output_dir is not None:
        if reference_id is None or comparison_id is None:
            raise ValueError("Both plot IDs are required when saving ShapeGrid images")
        output_dir = Path(output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)
        direction = scores["direction"]
        # Preserve the original axes' physical size and marker size in the export.
        bounds = ax.get_window_extent()
        width, height = bounds.width / ax.figure.dpi, bounds.height / ax.figure.dpi
        fig_width, fig_height = 2 * width + 2, 2 * height + 2.5
        figure = plt.figure(figsize=(fig_width, fig_height))
        for row, (data, grid, plot_id, shift_x, shift_y) in enumerate((
            (reference_data, reference_grid, reference_id,
             reference_shift_x, reference_shift_y),
            (comparison_data, comparison_grid, comparison_id,
             grid_shift_x, grid_shift_y),
        )):
            bottom = (0.7 + (1 - row) * (height + 0.8)) / fig_height
            scatter_ax = figure.add_axes([0.7 / fig_width, bottom,
                                          width / fig_width, height / fig_height])
            grid_ax = figure.add_axes([(width + 1.5) / fig_width, bottom,
                                       width / fig_width, height / fig_height])
            scatter_ax.scatter(data[x_col], data[y_col], s=marker_size,
                               color=ax.collections[0].get_facecolors(),
                               alpha=ax.collections[0].get_alpha())
            scatter_ax.set_title(f"{plot_id} — Scatterplot")
            if shift_x == 0.0 and shift_y == 0.0:
                # Preserve the original unshifted visualization.
                grid_ax.imshow(shape_grid_image(grid, direction), origin="lower",
                               interpolation="nearest", aspect="auto",
                               extent=(*ax.get_xlim(), *ax.get_ylim()))
            else:
                # Draw the actual shifted cell boundaries, including partial
                # boundary cells (imshow would incorrectly make all equal).
                grid_ax.pcolormesh(
                    grid_edges(ax.get_xlim(), num_x, shift_x),
                    grid_edges(ax.get_ylim(), num_y, shift_y),
                    shape_grid_image(grid, direction), shading="flat",
                )
            grid_ax.set_title(f"{plot_id} — ShapeGrid ({direction})")
            for panel in (scatter_ax, grid_ax):
                panel.set_xlim(ax.get_xlim())
                panel.set_ylim(ax.get_ylim())
                panel.set_xlabel(x_col)
                panel.set_ylabel(y_col)
        figure.suptitle(
            f"Global: {scores['global']:.2f}   "
            f"Local: {scores['local']:.2f}   "
            f"Density: {scores['density']:.2f}   "
        )
        file_name = f"{reference_id}_vs_{comparison_id}_shapegrid"
        if grid_shift_x != 0.0 or grid_shift_y != 0.0:
            # Avoid overwriting exports from other shift configurations.
            file_name += (f"_{grid_shift_mode}"
                          f"_x{grid_shift_x:g}_y{grid_shift_y:g}")
        if scan_mode != "adaptive":
            # Keep default filenames unchanged, but distinguish ablation outputs.
            file_name += f"_scan_{scan_mode}"
        figure.savefig(output_dir / f"{file_name}.png", dpi=150)
        plt.close(figure)
    return scores


def shape_grid_image(grid, direction):
    """Return an RGB grid image with palette opacity composited over white."""
    image = np.empty((*grid["occupied"].shape, 3))
    for category, color, alpha, _ in GRID_COLORS:
        key = f"{direction}_{category}" if category in ("inner", "outer") else category
        image[grid[key]] = alpha * np.asarray(to_rgb(color)) + (1 - alpha)
    return image.transpose(1, 0, 2)


def shape_grid_difference_mask(first, second, direction, density_aware=False):
    """Return a Boolean (num_x, num_y) mask of differences.

    Use aligned grids and the scan direction from compare_shape_grids.
    By default, highlight cells occupied in exactly one grid.
    With density_aware=True, highlight only empty vs. medium/high
    and low vs. high, in either order, using each grid's density classes.
    """
    if direction not in ("vertical", "horizontal"):
        raise ValueError("direction must be 'vertical' or 'horizontal'")
    if first["occupied"].shape != second["occupied"].shape:
        raise ValueError("ShapeGrids must have identical dimensions")
    differences = first["occupied"] ^ second["occupied"]
    if density_aware:
        differences &= ~(first["low"] | second["low"])
        differences |= (first["low"] & second["high"]) | (first["high"] & second["low"])
    return differences


def shape_grid_difference_image(first, second, direction, density_aware=False):
    """Return an RGB (num_y, num_x, 3) image of similarities and differences.

    Red marks occupancy differences by default or substantial density
    differences with density_aware=True. Unmarked cells show reference
    density in blue or empty space in gray, regardless of scan direction.
    Neither mode changes similarity scores.
    """
    differences = shape_grid_difference_mask(
        first, second, direction, density_aware=density_aware
    )
    # Use the outer-space color for all empty cells in this view only.
    reference = first.copy()
    reference[f"{direction}_inner"] = np.zeros_like(first["occupied"])
    reference[f"{direction}_outer"] = ~first["occupied"]
    image = shape_grid_image(reference, direction)
    color, alpha = DIFFERENCE_COLOR
    image[differences.T] = alpha * np.asarray(to_rgb(color)) + (1 - alpha)
    return image
