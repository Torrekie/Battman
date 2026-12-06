#!/usr/bin/env python3
"""Regression tests for conservative compatibility and support claims."""

from __future__ import annotations

import copy
import re
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "Scripts/Release"))

from compatibility_matrix import (  # noqa: E402
    load_compatibility_matrix,
    validate_compatibility_matrix_value,
    validate_repository_compatibility_matrix,
)
from release_common import ReleaseError  # noqa: E402


MATRIX = ROOT / "Packaging/Release/compatibility-matrix.json"
VERSION = (ROOT / "VERSION").read_text(encoding="utf-8").strip()


def expect_failure(action, label: str) -> None:
    try:
        action()
    except ReleaseError:
        return
    raise AssertionError(f"expected compatibility hard failure: {label}")


def main() -> int:
    value = validate_repository_compatibility_matrix(ROOT, VERSION)
    assert load_compatibility_matrix(MATRIX, VERSION) == value
    assert value["host"] == {
        "architecture": "arm64",
        "declaredHardwareBaseline": "Apple A11 or newer",
        "fullDeviceMatrixCompleted": False,
        "minimumIOSVersion": "12.0",
    }
    assert value["validationPolicy"]["trollStoreThirdPartyActivation"] == "replacement-tipa-only"
    assert value["validationPolicy"]["trollStoreDataDirectoryNativeLoadingClaimed"] is False
    statuses = {item["identifier"]: item["status"] for item in value["evidence"]}
    assert statuses["a11-ios12-through-ios17"] == "community-reported"
    assert statuses["rooted-ios14-package-integrity"] == "verified-limited"
    assert len(value["analyticsCards"]) == 11
    assert sum(card["delivery"] == "source-example" for card in value["analyticsCards"]) == 1
    assert sum(card["delivery"] == "embedded" for card in value["analyticsCards"]) == 10
    fixture = (ROOT / "Tests/Release/Fixtures/MinimalAppMain.c").read_text(encoding="utf-8")
    fixture_cards = set(re.findall(r'"(com\.torrekie\.battman\.analytics\.[^\"]+)"', fixture))
    fixture_cards.discard("com.torrekie.battman.analytics.card.v1")
    assert fixture_cards == {
        card["identifier"] for card in value["analyticsCards"] if card["delivery"] == "embedded"
    }, "strict host fixture must represent the selected embedded cards"

    wrong_version = copy.deepcopy(value)
    wrong_version["releaseVersion"] = f"{int(VERSION.split('.')[0]) + 1}.0.0"
    expect_failure(
        lambda: validate_compatibility_matrix_value(wrong_version, VERSION),
        "version drift",
    )
    direct_trollstore = copy.deepcopy(value)
    direct_trollstore["validationPolicy"]["trollStoreDataDirectoryNativeLoadingClaimed"] = True
    expect_failure(
        lambda: validate_compatibility_matrix_value(direct_trollstore, VERSION),
        "unsupported TrollStore direct loading",
    )
    overclaim = copy.deepcopy(value)
    for item in overclaim["evidence"]:
        if item["identifier"] == "a11-ios12-through-ios17":
            item["status"] = "verified"
    expect_failure(
        lambda: validate_compatibility_matrix_value(overclaim, VERSION),
        "community report promoted to verified evidence",
    )
    missing_unsupported = copy.deepcopy(value)
    missing_unsupported["unsupportedClaims"].pop()
    expect_failure(
        lambda: validate_compatibility_matrix_value(missing_unsupported, VERSION),
        "missing unsupported-claim boundary",
    )
    print("Conservative device, channel, TrollStore, and Analytics compatibility claims passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
