import pytest
from core.capability_checker import capability_checker

def test_check_basic():
    reqs = {
        "system": {
            "min_ram_mb": 1,
            "min_storage_mb": 1,
            "platforms": ["linux", "macos", "windows"]
        }
    }
    res = capability_checker.check(reqs)
    assert res["can_load"] is True
    assert res["checks"]["ram"]["pass"] is True

def test_check_fail_ram():
    reqs = {
        "system": {
            "min_ram_mb": 10000000 # Unlikely
        }
    }
    res = capability_checker.check(reqs)
    assert res["can_load"] is False
    assert res["checks"]["ram"]["pass"] is False
    assert len(res["errors"]) > 0
