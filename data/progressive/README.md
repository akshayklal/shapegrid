# Progressive Visualization Datasets

The ShapeGrid progressive visualization demo uses large real-world datasets
from astronomy, transportation, and seismology.

- **USGS Global Earthquakes:** Contains approximately 4.8 million earthquake
  records from around the world. Longitude and latitude measurements are used
  to visualize the geographic distribution of earthquakes, revealing regions
  of concentrated seismic activity.

- **Gaia:** Contains measurements of 30 million stars from the Gaia astronomical
  catalog. Stellar color and absolute magnitude are plotted to produce a
  Hertzsprung–Russell diagram, which reveals distinct stellar populations and
  stages of stellar evolution.

- **NYC Yellow Taxi Trips (2024):** Contains approximately 41 million taxi trip
  records from New York City. Pickup date and fare amount are plotted to
  visualize how taxi fares are distributed over time.

- **NYC Yellow Taxi Trips (2024, Randomized):** Contains the same taxi trip
  records in randomized order. Trip distance and fare amount are plotted to
  visualize the relationship between travel distance and trip cost.

## Dataset Availability and Downloads

To keep the repository lightweight, these datasets are distributed separately
through [GitHub Releases](https://github.com/akshayklal/shapegrid/releases/tag/shapegrid-progressive-datasets-v1).

When the progressive visualization demo is run, the selected dataset is
automatically downloaded and extracted into the `data/progressive/` directory,
unless it is already available locally. The downloaded ZIP archive is
automatically deleted after successful extraction.

| Dataset | Records | ZIP size | Download |
|---------|--------:|---------:|----------|
| USGS Global Earthquakes | 4,785,969 | 228 MiB | [earthquakes.zip](https://github.com/akshayklal/shapegrid/releases/download/shapegrid-progressive-datasets-v1/earthquakes.zip) |
| Gaia | 30,000,000 | 892 MiB | [gaia.zip](https://github.com/akshayklal/shapegrid/releases/download/shapegrid-progressive-datasets-v1/gaia.zip) |
| NYC Yellow Taxi Trips (2024) | 41,169,720 | 713 MiB | [ny-taxi.zip](https://github.com/akshayklal/shapegrid/releases/download/shapegrid-progressive-datasets-v1/ny-taxi.zip) |
| NYC Yellow Taxi Trips (2024, Randomized) | 41,169,720 | 969 MiB | [ny-taxi-randomized.zip](https://github.com/akshayklal/shapegrid/releases/download/shapegrid-progressive-datasets-v1/ny-taxi-randomized.zip) |

## Manual Download and Extraction

If automatic downloading fails, run the download and extraction commands
for the desired dataset from the repository root:

```bash
cd data/progressive

# USGS Global Earthquakes
curl -fLO https://github.com/akshayklal/shapegrid/releases/download/shapegrid-progressive-datasets-v1/earthquakes.zip
unzip earthquakes.zip

# Gaia
curl -fLO https://github.com/akshayklal/shapegrid/releases/download/shapegrid-progressive-datasets-v1/gaia.zip
unzip gaia.zip

# NYC Yellow Taxi Trips (2024)
curl -fLO https://github.com/akshayklal/shapegrid/releases/download/shapegrid-progressive-datasets-v1/ny-taxi.zip
unzip ny-taxi.zip

# NYC Yellow Taxi Trips (2024, Randomized)
curl -fLO https://github.com/akshayklal/shapegrid/releases/download/shapegrid-progressive-datasets-v1/ny-taxi-randomized.zip
unzip ny-taxi-randomized.zip
```

After extraction, the directory structure should be:

```text
data/progressive/
├── README.md
├── earthquakes/
├── gaia/
├── ny-taxi/
└── ny-taxi-randomized/
```

The downloaded ZIP archives may be deleted after successful extraction.