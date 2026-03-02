#!/usr/bin/env python3
"""
Generate fake timeseries data for NUTS geography levels.

This script is configurable to generate different metrics (affluence, language speakers, etc.)
with values based on distance from configurable origin points.
Data includes monthly values over 3 years (2023-2025) with temporal variation.
"""

import json
import math
import random
from datetime import datetime, timedelta
from pathlib import Path
from typing import TypedDict

# Configuration
DATA_DIR = Path(__file__).parent.parent / "static" / "data" / "geo"
OUTPUT_DIR = DATA_DIR

# Timeseries configuration
START_DATE = datetime(2023, 1, 1)
END_DATE = datetime(2025, 12, 31)


class ScenarioConfig(TypedDict):
    """Configuration for a data generation scenario."""

    name: str
    origin_lat: float
    origin_lon: float
    min_value: int
    max_value: int
    max_distance_km: float
    curve_factor: float
    seasonal_variation: float
    value_suffix: str
    description: str


# Define scenarios
SCENARIOS = {
    "affluence": ScenarioConfig(
        name="affluence",
        origin_lat=51.49,  # London
        origin_lon=-0.31,
        min_value=100,
        max_value=1000,
        max_distance_km=800,
        curve_factor=2.5,
        seasonal_variation=0.15,
        value_suffix="",
        description="Affluence index (highest in London, decreases with distance)",
    ),
    "welsh-speakers": ScenarioConfig(
        name="welsh-speakers",
        origin_lat=53.14,  # Caernarfon, Gwynedd (Welsh-speaking heartland)
        origin_lon=-4.27,
        min_value=0,
        max_value=75,
        max_distance_km=600,
        curve_factor=3.5,
        seasonal_variation=0.05,
        value_suffix="%",
        description="Welsh speakers percentage (highest in North/West Wales, decreases with distance)",
    ),
}

NUTS_LEVELS = {
    "NUTS1": {
        "geojson_file": "NUTS1.geojson",
        "id_field": "nuts118cd",
        "name_field": "nuts118nm",
    },
    "NUTS2": {
        "geojson_file": "NUTS2.geojson",
        "id_field": "nuts218cd",
        "name_field": "nuts218nm",
    },
    "NUTS3": {
        "geojson_file": "NUTS3.geojson",
        "id_field": "nuts318cd",
        "name_field": "nuts318nm",
    },
}


def generate_monthly_dates(start: datetime, end: datetime) -> list[str]:
    """Generate a list of monthly date strings in YYYY-MM format."""
    dates = []
    current = start
    while current <= end:
        dates.append(current.strftime("%Y-%m"))
        # Move to next month
        if current.month == 12:
            current = datetime(current.year + 1, 1, 1)
        else:
            current = datetime(current.year, current.month + 1, 1)
    return dates


def calculate_distance(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """
    Calculate the great circle distance between two points on Earth.
    Returns distance in kilometers.
    """
    # Convert to radians
    lat1, lon1, lat2, lon2 = map(math.radians, [lat1, lon1, lat2, lon2])

    # Haversine formula
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    a = (
        math.sin(dlat / 2) ** 2
        + math.cos(lat1) * math.cos(lat2) * math.sin(dlon / 2) ** 2
    )
    c = 2 * math.asin(math.sqrt(a))

    # Earth's radius in kilometers
    r = 6371

    return c * r


def calculate_base_value(distance_km: float, scenario: ScenarioConfig) -> float:
    """
    Calculate base value based on distance from origin point.
    Closer to origin = higher value.
    """
    # Normalize distance to 0-1 range (inverted so closer = higher)
    normalized = 1 - min(distance_km / scenario["max_distance_km"], 1)

    # Apply exponential curve to make the falloff more dramatic
    adjusted = normalized ** scenario["curve_factor"]

    # Map to value range
    value = (
        scenario["min_value"]
        + (scenario["max_value"] - scenario["min_value"]) * adjusted
    )

    return value


def calculate_temporal_variation(
    month: int, base_value: float, scenario: ScenarioConfig
) -> int:
    """
    Add temporal variation to base value.
    Creates seasonal trends with peak in summer months.
    """
    # Seasonal variation (peaks in July/August, low in January)
    seasonal_factor = 1 + scenario["seasonal_variation"] * math.sin(
        (month - 1) * math.pi / 6
    )

    # Add some randomness (±5%)
    noise = random.uniform(0.95, 1.05)

    return int(base_value * seasonal_factor * noise)


def load_geojson(filepath: Path) -> dict:
    """Load a GeoJSON file."""
    with open(filepath, "r", encoding="utf-8") as f:
        return json.load(f)


def generate_scenario_data(
    geojson: dict, nuts_config: dict, scenario: ScenarioConfig
) -> list[dict]:
    """Generate timeseries data for a specific scenario."""
    features = geojson.get("features", [])
    dates = generate_monthly_dates(START_DATE, END_DATE)
    data = []

    for feature in features:
        properties = feature.get("properties", {})
        area_id = properties.get(nuts_config["id_field"])
        area_name = properties.get(nuts_config["name_field"])
        lat = properties.get("lat")
        lon = properties.get("long")

        if area_id and lat is not None and lon is not None:
            # Calculate distance from scenario origin
            distance = calculate_distance(
                scenario["origin_lat"], scenario["origin_lon"], lat, lon
            )

            # Calculate base value for this scenario
            base_value = calculate_base_value(distance, scenario)

            # Generate timeseries data for this area
            timeseries = []
            for i, date in enumerate(dates):
                month_num = (i % 12) + 1
                value = calculate_temporal_variation(month_num, base_value, scenario)
                timeseries.append({"date": date, "value": value})

            data.append({"id": area_id, "name": area_name, "timeseries": timeseries})

    return data


def save_json(data: list[dict], filepath: Path) -> None:
    """Save data to a JSON file."""
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


def main():
    """Main function to generate all NUTS timeseries data for all scenarios."""
    dates = generate_monthly_dates(START_DATE, END_DATE)
    num_months = len(dates)

    print("Generating NUTS timeseries data for multiple scenarios...\n")
    print(f"📅 Time period: {dates[0]} to {dates[-1]} ({num_months} months)")
    print(f"📊 Scenarios: {', '.join(SCENARIOS.keys())}\n")

    for scenario_name, scenario in SCENARIOS.items():
        print(f"{'=' * 60}")
        print(f"Scenario: {scenario_name.upper()}")
        print(f"Description: {scenario['description']}")
        print(f"📍 Origin: ({scenario['origin_lat']}, {scenario['origin_lon']})")
        print(f"{'=' * 60}\n")

        for level, nuts_config in NUTS_LEVELS.items():
            print(f"  Processing {level}...")

            # Load GeoJSON
            geojson_path = DATA_DIR / nuts_config["geojson_file"]
            if not geojson_path.exists():
                print(f"    ❌ GeoJSON file not found: {geojson_path}")
                continue

            geojson = load_geojson(geojson_path)
            num_features = len(geojson.get("features", []))
            print(f"    📍 Found {num_features} areas")

            # Generate scenario data
            scenario_data = generate_scenario_data(geojson, nuts_config, scenario)

            # Calculate statistics
            if scenario_data:
                all_values = [
                    point["value"]
                    for area in scenario_data
                    for point in area["timeseries"]
                ]
                suffix = scenario["value_suffix"]
                print(
                    f"    📊 Value range: {min(all_values)}{suffix} - {max(all_values)}{suffix}"
                )
                print(
                    f"    🔢 Total data points: {len(scenario_data)} areas × {num_months} months = {len(all_values):,}"
                )

            # Save to file with scenario name
            output_filename = f"{level.lower()}-{scenario_name}.json"
            output_path = OUTPUT_DIR / output_filename
            save_json(scenario_data, output_path)
            print(f"    ✅ Saved to {output_filename}")

        print()

    print("✨ Done! All NUTS timeseries data generated for all scenarios.")


if __name__ == "__main__":
    # Set random seed for reproducible results
    random.seed(42)
    main()
