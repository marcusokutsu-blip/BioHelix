"""The battery is the spec. Pytest and `biohelix --verify` call the same checks."""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

from biohelix.cli import main
from biohelix.constants import DISCLAIMER
from biohelix.verify import Check, run

ROOT = Path(__file__).resolve().parents[1]


@pytest.mark.parametrize("check", run(), ids=lambda item: item.name)
def test_locked_battery(check: Check) -> None:
    assert check.passed, check.detail


def test_cli_verify_exits_zero() -> None:
    assert main(["--verify"]) == 0


def test_cli_variant_json(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["--variant", "A/G", "--r", "0.30", "--background", "1"]) == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["disclaimer"] == DISCLAIMER
    assert payload["sites"][0]["accepted"] is True
    assert payload["lanes"]["MEDICAL"]["envelope"] == "accepted"
    assert "classification" not in payload


def test_module_entrypoint() -> None:
    env = os.environ.copy()
    env["PYTHONPATH"] = str(ROOT / "src")
    proc = subprocess.run(
        [sys.executable, "-m", "biohelix", "--verify"],
        check=False,
        capture_output=True,
        text=True,
        cwd=ROOT,
        env=env,
    )
    assert proc.returncode == 0, proc.stdout + proc.stderr
    assert "0 failed" in proc.stdout
