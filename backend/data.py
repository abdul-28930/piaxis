from __future__ import annotations

from typing import List, Dict, Any


DetailsType = List[Dict[str, Any]]
UsageRulesType = List[Dict[str, Any]]


DETAILS: DetailsType = [
    {
        "id": 1,
        "title": "External Wall – Slab Junction",
        "category": "Waterproofing",
        "tags": ["wall", "slab", "waterproofing", "external"],
        "description": (
            "Waterproof membrane continuity at external wall and slab junction"
        ),
    },
    {
        "id": 2,
        "title": "Window Sill Detail with Drip",
        "category": "Window",
        "tags": ["window", "sill", "drip", "external"],
        "description": "External window sill detail with drip groove",
    },
    {
        "id": 3,
        "title": "Internal Wall – Floor Junction",
        "category": "Wall",
        "tags": ["wall", "floor", "internal"],
        "description": (
            "Junction detail between internal wall and finished floor"
        ),
    },
]


USAGE_RULES: UsageRulesType = [
    {
        "detail_id": 1,
        "host_element": "External Wall",
        "adjacent_element": "Slab",
        "exposure": "External",
    },
    {
        "detail_id": 2,
        "host_element": "Window",
        "adjacent_element": "External Wall",
        "exposure": "External",
    },
    {
        "detail_id": 3,
        "host_element": "Internal Wall",
        "adjacent_element": "Floor",
        "exposure": "Internal",
    },
]


def get_all_details() -> DetailsType:
    """Return all architectural details."""
    return DETAILS


def get_usage_rules() -> UsageRulesType:
    """Return all usage rules."""
    return USAGE_RULES


def get_usage_rules_by_detail_id() -> Dict[int, Dict[str, Any]]:
    """Return usage rules indexed by detail_id for quick lookup."""
    return {rule["detail_id"]: rule for rule in USAGE_RULES}

