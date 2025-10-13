#!/usr/bin/env python3
"""
Generate fake population data for NUTS geography levels.

This script reads the NUTS geojson files and generates corresponding
population data files with values based on distance from London.
Affluence is highest in London and decreases with distance.
"""

import json
import math
import random
from pathlib import Path

# Configuration
DATA_DIR = Path(__file__).parent.parent / "static" / "data" / "geo"
OUTPUT_DIR = DATA_DIR

# London coordinates (approximate center)
LONDON_LAT = 51.49
LONDON_LON = -0.31

NUTS_LEVELS = {
    "NUTS1": {
        "geojson_file": "NUTS1.geojson",
        "output_file": "nuts1-population.json",
        "id_field": "nuts118cd",
        "name_field": "nuts118nm",
        "min_population": 100,
        "max_population": 1000,
    },
    "NUTS2": {
        "geojson_file": "NUTS2.geojson",
        "output_file": "nuts2-population.json",
        "id_field": "nuts218cd",
        "name_field": "nuts218nm",
        "min_population": 100,
        "max_population": 1000,
    },
    "NUTS3": {
        "geojson_file": "NUTS3.geojson",
        "output_file": "nuts3-population.json",
        "id_field": "nuts318cd",
        "name_field": "nuts318nm",
        "min_population": 100,
        "max_population": 1000,
    },
}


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


def calculate_affluence(distance_km: float, min_val: int, max_val: int) -> int:
    """
    Calculate affluence value based on distance from London.
    Closer to London = higher affluence.
    """
    # Maximum distance to consider (approximately Scotland)
    max_distance = 800

    # Normalize distance to 0-1 range (inverted so closer = higher)
    normalized = 1 - min(distance_km / max_distance, 1)

    # Apply exponential curve to make the falloff more dramatic
    # This creates a steeper decline as you move away from London
    curve_factor = 2.5
    adjusted = normalized**curve_factor

    # Map to population range
    value = min_val + (max_val - min_val) * adjusted

    # Add some randomness (±10%)
    variation = random.uniform(0.9, 1.1)

    return int(value * variation)


def load_geojson(filepath: Path) -> dict:
    """Load a GeoJSON file."""
    with open(filepath, "r", encoding="utf-8") as f:
        return json.load(f)


def generate_population_data(geojson: dict, config: dict) -> list[dict]:
    """Generate population data based on distance from London."""
    features = geojson.get("features", [])
    data = []

    for feature in features:
        properties = feature.get("properties", {})
        area_id = properties.get(config["id_field"])
        area_name = properties.get(config["name_field"])
        lat = properties.get("lat")
        lon = properties.get("long")

        if area_id and lat is not None and lon is not None:
            # Calculate distance from London
            distance = calculate_distance(LONDON_LAT, LONDON_LON, lat, lon)

            # Generate population value based on distance
            population = calculate_affluence(
                distance, config["min_population"], config["max_population"]
            )

            data.append(
                {
                    "id": area_id,
                    "name": area_name,
                    "population": population,
                    "distance_from_london_km": round(distance, 1),
                }
            )

    return data


def save_json(data: list[dict], filepath: Path) -> None:
    """Save data to a JSON file."""
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


def main():
    """Main function to generate all NUTS population data."""
    print("Generating NUTS population data based on distance from London...\n")
    print(f"📍 London coordinates: {LONDON_LAT}, {LONDON_LON}\n")

    for level, config in NUTS_LEVELS.items():
        print(f"Processing {level}...")

        # Load GeoJSON
        geojson_path = DATA_DIR / config["geojson_file"]
        if not geojson_path.exists():
            print(f"  ❌ GeoJSON file not found: {geojson_path}")
            continue

        geojson = load_geojson(geojson_path)
        num_features = len(geojson.get("features", []))
        print(f"  📍 Found {num_features} areas")

        # Generate population data
        population_data = generate_population_data(geojson, config)

        # Calculate statistics
        if population_data:
            populations = [d["population"] for d in population_data]
            distances = [d["distance_from_london_km"] for d in population_data]
            print(f"  📊 Population range: {min(populations)} - {max(populations)}")
            print(
                f"  📏 Distance range: {min(distances):.1f}km - {max(distances):.1f}km"
            )

        # Save to file
        output_path = OUTPUT_DIR / config["output_file"]
        save_json(population_data, output_path)
        print(f"  ✅ Saved {len(population_data)} records to {output_path.name}")
        print()

    print(
        "✨ Done! All NUTS population data generated with London-centric distribution."
    )


if __name__ == "__main__":
    # Set random seed for reproducible results
    random.seed(42)
    main()
