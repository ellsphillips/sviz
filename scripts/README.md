# Data Generation Scripts

This directory contains scripts for generating fake/test data for the project.

## generate_nuts_data.py

Generates geographically-aware population data for NUTS (Nomenclature of Territorial Units for Statistics) geography levels, with values based on distance from London.

### Usage

```bash
python3 scripts/generate_nuts_data.py
```

### What it does

- Reads NUTS1, NUTS2, and NUTS3 GeoJSON files from `/static/data/geo/`
- Extracts area IDs, names, and coordinates from each feature
- Calculates distance from London (51.49°N, -0.31°W) using the Haversine formula
- Generates affluence values that decrease with distance from London
  - Highest values in London (~1000)
  - Exponential falloff with distance
  - Lowest values in Scotland/Northern Ireland (~100-150)
- Saves the data as JSON files:
  - `nuts1-population.json` - 12 NUTS1 regions
  - `nuts2-population.json` - 41 NUTS2 regions
  - `nuts3-population.json` - 179 NUTS3 regions

### Output Format

```json
[
  {
    "id": "UKI",
    "name": "London",
    "population": 1077,
    "distance_from_london_km": 0.3
  },
  {
    "id": "UKJ",
    "name": "South East (England)",
    "population": 800,
    "distance_from_london_km": 47.5
  },
  ...
]
```

### Geographic Pattern

The script creates a realistic geographic distribution:

- **London** (UKI): Highest affluence (~1000)
- **South East** (UKJ): High affluence (~800) - close to London
- **East of England** (UKH): High affluence (~770) - near London
- **Scotland** (UKM): Lowest affluence (~130) - furthest from London
- **Northern Ireland** (UKN): Low affluence (~145) - far from London

The exponential falloff curve (factor: 2.5) creates a steeper decline in affluence as distance from London increases, simulating a London-centric economic model.

### Configuration

Edit the `NUTS_LEVELS` dictionary in the script to adjust:

- Input/output file paths
- ID and name field mappings
- Population value ranges

### Random Seed

The script uses `random.seed(42)` for reproducible results. Change or remove this to generate different random values each time.
