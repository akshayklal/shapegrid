#!/usr/bin/env python3
"""Demonstrate perceptual convergence during progressive scatterplot visualization.

Run: python -m shapegrid.progressive [dataset] [--batch-size N]
Missing datasets are downloaded automatically into data/progressive/.
Similarity scores are saved to progressive-<dataset-name>.md in the working directory.
"""

import argparse
import re
import shutil
import tempfile
import ssl
import certifi
from urllib.request import urlopen
from zipfile import ZipFile, BadZipFile
from pathlib import Path

import matplotlib.dates as mdates
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
from matplotlib.ticker import AutoLocator, MaxNLocator
import numpy as np
import pandas as pd

import shapegrid

DATA_DIR = Path(__file__).resolve().parent.parent / "data" / "progressive"
SCAN_TOLERANCE = 0.3

# Common settings; individual datasets override only what differs.
DEFAULTS = dict(marker_size=0.2, chunk_size_initial=1_000_000,
                increment_size=1_000_000, dtypes="float32")

DATASETS = {
    "gaia": dict(
        title="Gaia Hertzsprung-Russell Diagram", items="stars",
        directory="gaia", pattern="stars-result-*.csv",
        url="https://github.com/akshayklal/shapegrid/releases/download/shapegrid-progressive-datasets-v1/gaia.zip",
        x_label=r"Gaia color $G_{BP} - G_{RP}$", y_label=r"Absolute $G$ magnitude",
        x_limits=(-1, 6), y_limits=(-10, 20), invert_y=True,
        total_rows=30_000_000,
        columns=["bp_rp", "phot_g_mean_mag", "parallax"],
        prepare=lambda rows: (
            rows["bp_rp"].to_numpy(),
            rows["phot_g_mean_mag"].to_numpy()
            + 5 * np.log10(rows["parallax"].to_numpy()) - 10,
        ),
    ),
    "ny-taxi-randomized": dict(
        title="NYC Yellow Taxi Trips (2024, Randomized)", items="trips",
        directory="ny-taxi-randomized", pattern="ny-taxi-randomized-*.csv",
        url="https://github.com/akshayklal/shapegrid/releases/download/shapegrid-progressive-datasets-v1/ny-taxi-randomized.zip",
        x_label="Trip distance (miles)", y_label="Fare amount (USD)",
        x_limits=(0, 30), y_limits=(0, 100), total_rows=41_169_720,
        columns=["trip_distance", "fare_amount"],
    ),
    "ny-taxi-timeseries": dict(
        title="NYC Yellow Taxi Trips over Time (2024)", items="trips",
        directory="ny-taxi", pattern="yellow_tripdata_2024-*.csv",
        url="https://github.com/akshayklal/shapegrid/releases/download/shapegrid-progressive-datasets-v1/ny-taxi.zip",
        x_label="Pickup date", y_label="Fare amount (USD)",
        x_limits=tuple(mdates.date2num(pd.Timestamp(d))
                       for d in ("2024-01-01", "2025-01-01")),
        y_limits=(0, 100), date_x_axis=True, total_rows=41_169_720,
        columns=["tpep_pickup_datetime", "fare_amount"],
        dtypes={"fare_amount": "float32"},
        prepare=lambda rows: (
            mdates.date2num(pd.to_datetime(rows["tpep_pickup_datetime"],
                                          format="ISO8601", errors="coerce")),
            rows["fare_amount"].to_numpy(),
        ),
    ),
    "earthquakes": dict(
        title="USGS Global Earthquakes — Progressive Visualization", items="earthquakes",
        directory="earthquakes", pattern="earthquakes.csv",
        url="https://github.com/akshayklal/shapegrid/releases/download/shapegrid-progressive-datasets-v1/earthquakes.zip",
        x_label="Longitude (degrees)", y_label="Latitude (degrees)",
        x_limits=(-180, 180), y_limits=(-90, 90), total_rows=4_785_969,
        columns=["longitude", "latitude"], marker_size=1.0,
        chunk_size_initial=250_000, increment_size=50_000,
    ),
}


def natural_sort_key(path):
    return [
        int(part) if part.isdigit() else part
        for part in re.split(r"(\d+)", path.name)
    ]


def ensure_dataset_available(dataset_name, dataset):
    """Download and extract the selected dataset if its CSV files are missing."""
    data_dir = DATA_DIR / dataset["directory"]
    if any(path.is_file() for path in data_dir.glob(dataset["pattern"])):
        return

    DATA_DIR.mkdir(parents=True, exist_ok=True)
    print(f"Dataset '{dataset_name}' is being downloaded for the demo.", flush=True)

    # Stage the download and extraction so an interrupted download is not reused.
    # The temporary ZIP is automatically deleted when the context exits.
    with tempfile.TemporaryDirectory(dir=DATA_DIR) as temp_dir:
        temp_path = Path(temp_dir)
        archive = temp_path / f"{dataset['directory']}.zip"
        ssl_context = ssl.create_default_context(cafile=certifi.where())
        with urlopen(dataset["url"], context=ssl_context) as response:
            total_size = int(response.headers.get("Content-Length") or 0)
            downloaded = 0

            with archive.open("wb") as output:
                while chunk := response.read(1024 * 1024):
                    output.write(chunk)
                    downloaded += len(chunk)

                    if total_size:
                        percentage = 100 * downloaded / total_size
                        print(
                            f"\rDownloading: {downloaded / 1024 ** 2:.1f} / "
                            f"{total_size / 1024 ** 2:.1f} MiB ({percentage:.1f}%)",
                            end="", flush=True
                        )
                    else:
                        print(
                            f"\rDownloading: {downloaded / 1024 ** 2:.1f} MiB",
                            end="", flush=True
                        )
            print()

        print("Extracting dataset...", flush=True)
        with ZipFile(archive) as zip_file:
            zip_file.extractall(temp_path)

        extracted = temp_path / dataset["directory"]
        if not any(path.is_file() for path in extracted.glob(dataset["pattern"])):
            raise ValueError(f"No {dataset['pattern']} files found in the downloaded archive.")

        if data_dir.exists():
            shutil.copytree(extracted, data_dir, dirs_exist_ok=True)
        else:
            extracted.rename(data_dir)


def read_chunks(dataset):
    """Read fixed-size batches across CSV boundaries, including the final partial batch."""
    initial = dataset["chunk_size_initial"]
    increment = dataset["increment_size"]
    if initial <= 0 or increment <= 0:
        raise ValueError("Chunk and increment sizes must be positive.")

    data_dir = DATA_DIR / dataset["directory"]
    files = sorted(data_dir.glob(dataset["pattern"]), key=natural_sort_key)
    if not files:
        raise FileNotFoundError(f"No {dataset['pattern']} files found in {data_dir}")

    def prepare(rows):
        if "prepare" in dataset:
            return dataset["prepare"](rows)
        x_col, y_col = dataset["columns"]
        return rows[x_col].to_numpy(), rows[y_col].to_numpy()

    remaining = initial
    frames = []
    for path in files:
        with pd.read_csv(path, usecols=dataset["columns"],
                         dtype=dataset["dtypes"], chunksize=initial) as reader:
            while True:
                try:
                    frame = reader.get_chunk(remaining)
                except StopIteration:
                    break
                if frame.empty:
                    break
                frames.append(frame)
                remaining -= len(frame)
                if remaining == 0:
                    rows = frames[0] if len(frames) == 1 else pd.concat(frames, ignore_index=True)
                    yield prepare(rows)
                    frames = []
                    remaining = increment
    if frames:
        rows = frames[0] if len(frames) == 1 else pd.concat(frames, ignore_index=True)
        yield prepare(rows)


def draw_points(ax, x, y, marker_size):
    ax.scatter(x, y, s=marker_size, marker="o", color="#e8751a", linewidths=0)


class SimilarityLocator(AutoLocator):
    """Keep the original automatic ticks whenever they are already whole numbers."""

    def tick_values(self, vmin, vmax):
        ticks = super().tick_values(vmin, vmax)
        if np.allclose(ticks, np.rint(ticks), rtol=0, atol=1e-9):
            return ticks
        return MaxNLocator(nbins=6, integer=True).tick_values(vmin, vmax)


def create_figure(dataset):
    fig, axes = plt.subplots(3, 2, figsize=(12, 12))
    fig.subplots_adjust(
        left=0.07, right=0.98, bottom=0.13, top=0.91, wspace=0.18, hspace=0.38
    )
    fig.suptitle(dataset["title"], fontsize=16)

    displayed_y_limits = (
        dataset["y_limits"][::-1]
        if dataset.get("invert_y")
        else dataset["y_limits"]
    )
    for ax in axes[0]:
        ax.set(xlim=dataset["x_limits"], ylim=displayed_y_limits,
               xlabel=dataset["x_label"], ylabel=dataset["y_label"])
        ax.grid(alpha=0.2, linewidth=0.5)
        if dataset.get("date_x_axis"):
            ax.xaxis.set_major_locator(mdates.MonthLocator(interval=2))
            ax.xaxis.set_major_formatter(mdates.DateFormatter("%b"))

    total_rows_millions = dataset["total_rows"] / 1_000_000
    rate_ax, similarity_ax = axes[2]
    rate_ax.set(
        ylabel="Visual change rate (percentage points / million rows)",
        title=r"Visual change rate: $v = (100 - S) / \Delta N$",
    )
    rate_ax.axhline(0, color="gray", linewidth=1, alpha=0.7)
    similarity_ax.set(
        ylabel="Step similarity (%)",
        title="ShapeGrid similarity",
    )
    similarity_ax.yaxis.set_major_locator(SimilarityLocator())
    for ax in axes[2]:
        ax.set(xlim=(0, total_rows_millions), xlabel="Cumulative rows loaded (million rows)")
        ax.grid(True, alpha=0.3)

    return fig, axes, fig.text(0.02, 0.025, "", fontsize=9)


def render_shape_grid(ax, grid, direction, origin, title):
    ax.clear()
    image = shapegrid.shape_grid_image(grid, direction)
    ax.imshow(image, origin=origin, aspect="auto")
    ax.set_xticks(np.arange(-0.5, image.shape[1], 1), minor=True)
    ax.set_yticks(np.arange(-0.5, image.shape[0], 1), minor=True)
    ax.grid(which="minor", color="black", alpha=0.20, linewidth=0.25)
    ax.tick_params(which="minor", bottom=False, left=False)
    ax.set(title=title, xlabel="X grid cells", ylabel="Y grid cells")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dataset", nargs="?", choices=DATASETS, default="gaia")
    parser.add_argument("--batch-size", type=int,
                        help="Override both initial and subsequent batch sizes")
    args = parser.parse_args()
    dataset = {**DEFAULTS, **DATASETS[args.dataset]}
    if args.batch_size is not None:
        if args.batch_size <= 0:
            parser.error("--batch-size must be positive")
        dataset.update(chunk_size_initial=args.batch_size,
                       increment_size=args.batch_size)

    try:
        ensure_dataset_available(args.dataset, dataset)
    except (OSError, ValueError, BadZipFile) as exc:
        parser.error(f"Unable to prepare dataset: {exc}")

    marker_size = dataset["marker_size"]
    x_limits, y_limits = dataset["x_limits"], dataset["y_limits"]
    fig, axes, status = create_figure(dataset)
    previous_ax, current_ax = axes[0]
    previous_grid_ax, current_grid_ax = axes[1]
    rate_ax, similarity_ax = axes[2]
    fig.legend(handles=[Patch(facecolor=color, alpha=alpha, label=label)
                        for _, color, alpha, label in shapegrid.GRID_COLORS],
               loc="lower center", bbox_to_anchor=(0.5, 0.055), ncol=5, frameon=False)
    fig.canvas.draw()
    nx, ny = shapegrid.grid_dimensions(previous_ax, marker_size)

    def bin_batch(x, y):
        return shapegrid.bin_points(x, y, nx, ny, x_limits, y_limits)

    rate_line, = rate_ax.plot([], [], color="tab:red", marker="o", markersize=4)
    similarity_line, = similarity_ax.plot([], [], marker="o", markersize=4)
    extent_rate_line, = rate_ax.plot([], [], color="tab:orange", marker="o", markersize=4)
    extent_line, = similarity_ax.plot([], [], color="tab:orange", marker="o", markersize=4)
    totals, rates, similarities = [], [], []
    extent_rates, extents = [], []
    output_path = Path(f"progressive-{args.dataset}.md")
    output_path.write_text("| Rows loaded | S_global (%) | S_extent (%) |\n"
                           "|---:|---:|---:|\n", encoding="utf-8")
    origin = "upper" if dataset.get("invert_y") else "lower"

    def update_display():
        previous_grid = shapegrid.create_shape_grid(previous_counts)
        current_grid = shapegrid.create_shape_grid(current_counts)
        scores = shapegrid.compare_shape_grids(previous_grid, current_grid,
                                               tolerance=SCAN_TOLERANCE)
        rate = (100 - scores["global"]) / ((current_total - previous_total) / 1_000_000)
        extent_rate = (100 - scores["extent"]) / ((current_total - previous_total) / 1_000_000)
        totals.append(current_total / 1_000_000)
        rates.append(rate)
        similarities.append(scores["global"])
        extent_rates.append(extent_rate)
        extents.append(scores["extent"])
        with output_path.open("a", encoding="utf-8") as output:
            output.write(f"| {current_total} | {scores['global']} | {scores['extent']} |\n")
        rate_line.set_data(totals, rates)
        extent_rate_line.set_data(totals, extent_rates)
        extent_line.set_data(totals, extents)
        similarity_line.set_data(totals, similarities)
        rate_line.set_label(f"Global change rate: {rate:.3f}")
        extent_rate_line.set_label(f"Extent change rate: {extent_rate:.3f}")
        extent_line.set_label(f"S_extent: {scores['extent']:.2f}%")
        similarity_line.set_label(f"S_global: {scores['global']:.2f}%")
        for ax in (rate_ax, similarity_ax):
            ax.legend(loc="best")
            ax.relim()
            ax.autoscale_view(scalex=False, scaley=True)
            if totals[-1] > ax.get_xlim()[1]:
                ax.set_xlim(0, totals[-1])
        # Only widen the default view if it cannot display two whole-number ticks.
        low, high = similarity_ax.get_ylim()
        if np.floor(high) <= np.ceil(low):
            similarity_ax.set_ylim(np.floor(low), np.ceil(high), auto=True)
        previous_ax.set_title(f"Previous: {previous_total:,} {dataset['items']}")
        current_ax.set_title(f"Current: {current_total:,} {dataset['items']}")
        render_shape_grid(previous_grid_ax, previous_grid, scores["direction"],
                          origin, "Previous ShapeGrid")
        render_shape_grid(current_grid_ax, current_grid, scores["direction"],
                          origin, "Current ShapeGrid")
        total = dataset["total_rows"]
        percentage = 100 * current_total / total
        status.set_text(
            f"Loading: {current_total:,} / {total:,} events ({percentage:.1f}%)"
        )
        fig.canvas.draw_idle()

    current_counts = np.zeros((nx, ny), dtype=np.int64)
    current_total = 0
    latest_batch = None
    chunks = read_chunks(dataset)
    try:
        for x, y in chunks:
            if not plt.fignum_exists(fig.number):
                return
            previous_counts = current_counts.copy()
            previous_total = current_total
            if latest_batch is not None:
                draw_points(previous_ax, *latest_batch, marker_size)
            draw_points(current_ax, x, y, marker_size)
            current_counts += bin_batch(x, y)
            current_total += len(x)
            latest_batch = (x, y)

            # The first batch establishes the reference; comparisons start at batch two.
            if previous_total == 0:
                continue
            update_display()
            if len(totals) == 1:
                plt.show(block=False)
            plt.pause(0.001)

        if not totals:
            parser.error("At least two batches are required; try a smaller --batch-size.")
        if plt.fignum_exists(fig.number):
            status.set_text(f"Finished: {current_total:,} events loaded.")
            fig.canvas.draw_idle()
            plt.show()
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    finally:
        chunks.close()


if __name__ == "__main__":
    main()
