"""
Data loader for hazard analysis reference data.
Loads violation types, TBC categories, and prompts from JSON files in the data folder.
"""

import json
import os
from typing import Dict, List, Any, Optional
from pathlib import Path


# Find the data directory relative to this file
def get_data_dir() -> Path:
    """Get the path to the data directory."""
    # This file is in backend/app/models/
    # Data is in data/ (sibling to backend/)
    current_file = Path(__file__)
    backend_dir = current_file.parent.parent.parent.parent  # Go up to rag-poc
    data_dir = backend_dir / "data"
    
    if not data_dir.exists():
        # Fallback: try relative to cwd
        data_dir = Path.cwd().parent / "data"
    
    return data_dir


def load_json_file(filename: str) -> Dict[str, Any]:
    """Load a JSON file from the data directory."""
    data_dir = get_data_dir()
    file_path = data_dir / filename
    
    if not file_path.exists():
        print(f"Warning: Data file not found: {file_path}")
        return {}
    
    with open(file_path, "r", encoding="utf-8") as f:
        return json.load(f)


def load_violation_reference_data() -> Dict[str, List[str]]:
    """
    Load violation reference data from ketidaksesuaian_data.json.
    Returns a dict mapping violation type to list of sub-violations.
    """
    return load_json_file("ketidaksesuaian_data.json")


def load_tbc_reference_data() -> Dict[str, List[str]]:
    """
    Load TBC (To Be Concerned) reference data from tbc.json.
    Returns a dict mapping TBC topic to list of descriptions.
    """
    return load_json_file("tbc.json")


def load_prompts() -> Dict[str, Any]:
    """
    Load prompt templates from prompts.json.
    Returns a dict with prompt configurations for different tasks.
    """
    return load_json_file("prompts.json")


# Pre-load data at module import time for performance
_VIOLATION_DATA: Optional[Dict[str, List[str]]] = None
_TBC_DATA: Optional[Dict[str, List[str]]] = None
_PROMPTS_DATA: Optional[Dict[str, Any]] = None


def get_violation_data() -> Dict[str, List[str]]:
    """Get cached violation reference data."""
    global _VIOLATION_DATA
    if _VIOLATION_DATA is None:
        _VIOLATION_DATA = load_violation_reference_data()
    return _VIOLATION_DATA


def get_tbc_data() -> Dict[str, List[str]]:
    """Get cached TBC reference data."""
    global _TBC_DATA
    if _TBC_DATA is None:
        _TBC_DATA = load_tbc_reference_data()
    return _TBC_DATA


def get_prompts_data() -> Dict[str, Any]:
    """Get cached prompts data."""
    global _PROMPTS_DATA
    if _PROMPTS_DATA is None:
        _PROMPTS_DATA = load_prompts()
    return _PROMPTS_DATA


def get_all_violation_types() -> List[str]:
    """Get all violation type names."""
    return list(get_violation_data().keys())


def get_sub_violations(violation_type: str) -> List[str]:
    """Get sub-violations for a specific violation type."""
    return get_violation_data().get(violation_type, [])


def get_all_tbc_topics() -> List[str]:
    """Get all TBC topic names."""
    return list(get_tbc_data().keys())


def get_tbc_descriptions(topic: str) -> List[str]:
    """Get descriptions for a specific TBC topic."""
    return get_tbc_data().get(topic, [])


def get_prompt_config(task: str) -> Dict[str, Any]:
    """Get prompt configuration for a specific task."""
    return get_prompts_data().get(task, {})


# Quick Action values (not in JSON files, kept as constants)
QUICK_ACTION_VALUES = [
    "No quick action description provided",
    "Pekerjaan dilanjutkan setelah perbaikan langsung.",
    "STOP pekerjaan sampai temuan diperbaiki",
    "Tidak diperlukan intervensi",
    "Fatigue Test",
    "Komunikasi 2 arah",
    "Coaching",
    "STOP Pekerjaan",
    "Atur kecepatan dan jarak",
    "Parkir Fatigue",
]

# Observation Tools values (not in JSON files, kept as constants)
OBSERVATION_TOOLS_VALUES = [
    "Real Time - Kamera",
    "Real Time - Mining Eyes",
    "Post Event - DMS",
    "Pengawasan Langsung",
    "Post Event - Drone",
    "Real Time - DMS",
    "Post Event - BeGesit",
    "Post Event - CCTV Support",
    "Real Time - CCTV Portable",
    "Post Event - Mining Eyes",
    "Real Time - CCTV Support",
    "Post Event - CCTV Portable",
    "Coaching - Interaksi Langsung",
    "Real Time - Drone",
    "Real Time - Teropong",
    "Compliance Assesment",
    "Coaching - Pertemuan Virtual",
]
