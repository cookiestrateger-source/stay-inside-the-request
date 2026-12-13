"""End-to-end tests: run the command line the way a user would."""

import json
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent.parent
DATA = ROOT / "tests" / "data"

pytestmark = pytest.mark.integration


def run_cli(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, "-m", "tinycart", *args],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )


def test_receipts_match_the_recorded_output():
    result = run_cli(str(DATA / "orders.json"))
    assert result.returncode == 0, result.stderr
    assert result.stdout == (DATA / "receipts.txt").read_text(encoding="utf-8")


def test_json_totals():
    result = run_cli(str(DATA / "orders.json"), "--json")
    assert result.returncode == 0, result.stderr
    entries = json.loads(result.stdout)
    assert [entry["order"]["id"] for entry in entries] == ["A-1001", "A-1002"]
    assert [entry["total"] for entry in entries] == [2376, 379]
    assert entries[1]["order"] == {
        "id": "A-1002",
        "items": [{"sku": "PEN-02", "unit_price": 115, "quantity": 3}],
    }


def test_checked_in_orders_validate_against_the_schema_shape():
    schema = json.loads((ROOT / "schema" / "order.schema.json").read_text())
    allowed = set(schema["items"]["properties"])
    for entry in json.loads((DATA / "orders.json").read_text(encoding="utf-8")):
        assert set(entry) <= allowed
