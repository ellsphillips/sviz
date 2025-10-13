# Data Generation Scripts

This directory contains scripts for generating fake/test data for the project.

## generate_nuts_data.py

Generates geographically-aware timeseries data for NUTS (Nomenclature of Territorial Units for Statistics) geography levels. The script is **fully configurable** to support multiple scenarios with different metrics, origin points, and distribution patterns.

### Usage

```bash
python3 scripts/generate_nuts_data.py
```

### What it does

- Reads NUTS1, NUTS2, and NUTS3 GeoJSON files from `/static/data/geo/`
- Extracts area IDs, names, and coordinates from each feature
- Generates **monthly timeseries data** spanning 3 years (2023-2025)
- Creates values based on distance from configurable origin points
- Applies temporal variation with seasonal patterns and random noise
- Saves data as JSON files with scenario names

### Scenarios

The script supports multiple configurable scenarios. Each scenario defines:

- **Origin point** (latitude/longitude)
- **Value range** (min/max)
- **Distance parameters** (max distance, curve factor)
- **Temporal patterns** (seasonal variation)
- **Display format** (value suffix)

#### Current Scenarios

**1. Affluence** (London-centric)

- Origin: London (51.49°N, -0.31°W)
- Values: 100-1000 points
- Pattern: Exponential falloff (factor: 2.5)
- Seasonal variation: 15%
- Output files: `nuts*-affluence.json`

**2. Welsh Speakers** (Cardiff-centric)

- Origin: Cardiff (51.48°N, -3.18°W)
- Values: 5-80%
- Pattern: Steeper exponential falloff (factor: 3.0)
- Seasonal variation: 5% (language use is more stable)
- Output files: `nuts*-welsh-speakers.json`

### Output Format

Each scenario generates 3 files (NUTS1, NUTS2, NUTS3), each containing an array of area objects with timeseries data:

```json
[
	{
		"id": "UKL",
		"name": "Wales",
		"timeseries": [
			{
				"date": "2023-01",
				"value": 40
			},
			{
				"date": "2023-02",
				"value": 40
			}
			// ... 34 more months through 2025-12
		]
	}
	// ... more areas
]
```

### Data Statistics

**Affluence scenario:**

- NUTS1: 12 areas × 36 months = 432 data points
- NUTS2: 41 areas × 36 months = 1,476 data points
- NUTS3: 179 areas × 36 months = 6,444 data points

**Welsh speakers scenario:**

- NUTS1: 12 areas × 36 months = 432 data points
- NUTS2: 41 areas × 36 months = 1,476 data points
- NUTS3: 179 areas × 36 months = 6,444 data points

### Geographic Patterns

**Affluence (London-centric):**

- London (UKI): ~900-1200 points
- South East (UKJ): ~700-900 points
- Scotland (UKM): ~100-150 points

**Welsh Speakers (Cardiff-centric):**

- Wales (UKL): ~35-45%
- Nearby English regions: ~15-25%
- Distant regions (Scotland, NE England): ~5-8%

### Temporal Patterns

Each scenario includes:

1. **Seasonal Variation**
   - Peak values in summer (July/August)
   - Lowest values in winter (January)
   - Sinusoidal pattern: `1 + variation * sin((month - 1) * π / 6)`
   - Affluence: 15% variation
   - Welsh speakers: 5% variation

2. **Random Noise** (±5%)
   - Adds realistic fluctuations
   - Makes data less uniform

### Adding New Scenarios

To add a new scenario, update the `SCENARIOS` dictionary in the script:

```python
SCENARIOS = {
    "your-scenario": ScenarioConfig(
        name="your-scenario",
        origin_lat=52.0,  # Your origin latitude
        origin_lon=-1.0,  # Your origin longitude
        min_value=0,
        max_value=100,
        max_distance_km=500,
        curve_factor=2.0,
        seasonal_variation=0.1,
        value_suffix="%",  # or "" for no suffix
        description="Your scenario description"
    ),
}
```

The script will automatically generate data files named `nuts*-your-scenario.json`.

### Configuration Options

**ScenarioConfig parameters:**

- `name`: Identifier used in output filenames
- `origin_lat/lon`: Geographic center point (higher values near this point)
- `min_value/max_value`: Value range
- `max_distance_km`: Distance at which values reach minimum
- `curve_factor`: Controls falloff steepness (higher = steeper)
- `seasonal_variation`: Amplitude of seasonal swing (0.0-1.0)
- `value_suffix`: Display suffix (e.g., "%", " pts", "")
- `description`: Human-readable description

### Random Seed

The script uses `random.seed(42)` for reproducible results. Change or remove this to generate different random values each time.

### Example Output

```
Generating NUTS timeseries data for multiple scenarios...

📅 Time period: 2023-01 to 2025-12 (36 months)
📊 Scenarios: affluence, welsh-speakers

============================================================
Scenario: AFFLUENCE
Description: Affluence index (highest in London, decreases with distance)
📍 Origin: (51.49, -0.31)
============================================================

  Processing NUTS1...
    📍 Found 12 areas
    📊 Value range: 114 - 1199
    🔢 Total data points: 12 areas × 36 months = 432
    ✅ Saved to nuts1-affluence.json
```
