
from pathlib import Path
import json
import re

OUTPUT_DIR = Path("outputs")

# Aliases based on the dataset's Component Register
ENTITY_ALIASES = {
    "HPU": [
        "HPU",
        "Hydraulic Power Unit",
        "Hydraulic Unit",
        "HP unit",
        "Hydraulic Power Pack"
    ],

    "IV-21": [
        "IV-21",
        "IV21",
        "Isolation Valve 21",
        "Isolation Valve",
        "Hydraulic Module"
    ],

    "PS-04": [
        "PS-04",
        "PS04",
        "P04",
        "Pressure Sensor 04"
    ],

    "PS-04A": [
        "PS-04A",
        "PS04A",
        "P04A",
        "Pressure Sensor 04A",
        "P.S.04-A"
    ],

    "PS-40": [
        "PS-40",
        "PS40",
        "P40",
        "Pressure Sensor 40"
    ],

    "PLC-03": [
        "PLC-03",
        "PLC03",
        "HCS Controller",
        "Controller",
        "Aegis Controller"
    ],

    "TB-7": [
        "TB-7",
        "TB7",
        "Terminal Block 7"
    ],

    "Q1": [
        "Q1",
        "Main Disconnect"
    ],

    "T1": [
        "T1",
        "Control Transformer"
    ],

    "A17": [
        "A17",
        "Hydraulic Pressure Low"
    ],

    "A18": [
        "A18", 
        "Hydraulic Pressure High"
    ],
    
    "A19": [
        "A19", 
        "Pressure Sensor Signal Invalid"
    ],
}


def normalize_name(name):
    """
    Normalize names for reliable alias matching.
    """

    name = str(name).upper().strip()

    # Remove punctuation and spaces
    name = re.sub(r"[^A-Z0-9]", "", name)

    return name


def build_alias_lookup():
    """
    Build a lookup dictionary:
    normalized alias -> canonical entity.
    """

    lookup = {}

    for canonical, aliases in ENTITY_ALIASES.items():

        for alias in aliases:

            normalized = normalize_name(alias)

            if normalized in lookup:
                if lookup[normalized] != canonical:
                    raise ValueError(
                        f"Alias collision: {alias}"
                    )

            lookup[normalized] = canonical

    return lookup


ALIAS_LOOKUP = build_alias_lookup()


def resolve_entity(name):
    """
    Return canonical entity if an alias is recognized.
    Otherwise return None.
    """

    normalized = normalize_name(name)

    return ALIAS_LOOKUP.get(normalized)


def save_entity_registry():

    registry = {
        "description": (
            "Canonical entity names and their recognized aliases."
        ),
        "entities": ENTITY_ALIASES,
        "alias_count": len(ALIAS_LOOKUP)
    }

    output_file = OUTPUT_DIR / "entity_aliases.json"

    with open(output_file, "w", encoding="utf-8") as file:
        json.dump(
            registry,
            file,
            indent=4,
            ensure_ascii=False
        )

    print("Entity registry created!")
    print("Canonical entities:", len(ENTITY_ALIASES))
    print("Recognized aliases:", len(ALIAS_LOOKUP))
    print("Saved to:", output_file)


if __name__ == "__main__":

    save_entity_registry()

    print("\nTesting entity resolution:")

    test_names = [
        "Hydraulic Unit",
        "HP unit",
        "P04A",
        "PS04A",
        "PS-40",
        "Controller",
        "Unknown Sensor"
    ]

    for name in test_names:

        result = resolve_entity(name)

        print(f"{name:20} -> {result}")
