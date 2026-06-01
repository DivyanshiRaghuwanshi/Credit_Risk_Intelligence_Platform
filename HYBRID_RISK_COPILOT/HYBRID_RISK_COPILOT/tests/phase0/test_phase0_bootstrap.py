from __future__ import annotations

from pathlib import Path

from hybrid_risk.phase0.bootstrap import (
    PHASE0_REQUIRED_DIRS,
    PHASE0_REQUIRED_FILES,
    build_phase0_manifest,
    resolve_data_dir,
    validate_phase0_workspace,
)


def _create_phase0_layout(root: Path) -> None:
    for rel in PHASE0_REQUIRED_DIRS:
        (root / rel).mkdir(parents=True, exist_ok=True)
    for rel in PHASE0_REQUIRED_FILES:
        p = root / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text("ok", encoding="utf-8")


# Simple scenario

def test_phase0_simple_workspace_validation_passes(tmp_path: Path) -> None:
    _create_phase0_layout(tmp_path)
    result = validate_phase0_workspace(tmp_path)
    assert result.is_valid
    assert result.missing_dirs == []
    assert result.missing_files == []


# Complex scenario

def test_phase0_complex_data_dir_prefers_env_path(tmp_path: Path) -> None:
    _create_phase0_layout(tmp_path)
    env_raw = tmp_path / "external_raw"
    env_raw.mkdir(parents=True, exist_ok=True)

    # Also create fallback candidates; env path should still win
    (tmp_path / "data" / "raw").mkdir(parents=True, exist_ok=True)

    resolved = resolve_data_dir(tmp_path, env_raw_data_dir=str(env_raw))
    assert resolved == env_raw.resolve()


# Edge scenario

def test_phase0_edge_reports_missing_assets_and_returns_default_candidate(tmp_path: Path) -> None:
    # intentionally empty workspace
    manifest = build_phase0_manifest(tmp_path)
    assert manifest["is_valid"] is False
    assert len(manifest["missing_dirs"]) > 0
    assert len(manifest["missing_files"]) > 0

    resolved = resolve_data_dir(tmp_path, env_raw_data_dir="")
    assert resolved == (tmp_path / "data" / "raw")
