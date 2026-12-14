"""Shared pytest configuration and fixtures."""

from __future__ import annotations

import os
import sys
from pathlib import Path

import pytest
from hypothesis import HealthCheck, settings

settings.register_profile(
    "default",
    deadline=None,
    max_examples=150,
    suppress_health_check=[HealthCheck.too_slow],
)
settings.register_profile(
    "ci",
    parent=settings.get_profile("default"),
    derandomize=True,
    max_examples=300,
)
settings.load_profile(os.environ.get("HYPOTHESIS_PROFILE", "default"))

ROOT = Path(__file__).resolve().parent.parent

ARABIC_SAMPLE = "السَّلَامُ عَلَيْكُمْ"
MIXED_SAMPLE = "Hello مَرْحَبًا World 123 ١٢٣"


@pytest.fixture
def arabic_sample() -> str:
    return ARABIC_SAMPLE


@pytest.fixture
def mixed_sample() -> str:
    return MIXED_SAMPLE


@pytest.fixture
def python_exe() -> str:
    return sys.executable


@pytest.fixture
def repo_root() -> Path:
    return ROOT
