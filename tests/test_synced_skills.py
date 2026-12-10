"""Cloud-session layout: account skills and directory plugins synced into ~/.claude/*/synced/."""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import build_catalog  # noqa: E402


def _skill(d: Path, desc: str) -> None:
    d.mkdir(parents=True)
    (d / "SKILL.md").write_text(f"---\nname: {d.name}\ndescription: {desc}\n---\n# {d.name}\n")


def test_scan_synced_names_match_skill_tool(tmp_path, monkeypatch):
    skills = tmp_path / "skills" / "synced"
    plugins = tmp_path / "plugins" / "synced"
    _skill(skills / "org_bucket" / "xlsx", "Use when a spreadsheet is involved.")
    (skills / "org_bucket" / ".staging").mkdir()
    plug = plugins / "org_bucket" / "49fb-uuid"
    (plug / ".claude-plugin").mkdir(parents=True)
    (plug / ".claude-plugin" / "plugin.json").write_text(json.dumps({"name": "canva"}))
    _skill(plug / "skills" / "canva-create-flyer", "Create a flyer.")
    _skill(plug / "inactive-skills" / "generate-deck", "Not loaded.")
    monkeypatch.setattr(build_catalog, "SYNCED_SKILLS", skills)
    monkeypatch.setattr(build_catalog, "SYNCED_PLUGINS", plugins)

    names = sorted(e["name"] for e in build_catalog.scan_synced())
    assert names == ["anthropic-skills:xlsx", "canva:canva-create-flyer"]


def test_scan_synced_absent_dirs(tmp_path, monkeypatch):
    monkeypatch.setattr(build_catalog, "SYNCED_SKILLS", tmp_path / "nope")
    monkeypatch.setattr(build_catalog, "SYNCED_PLUGINS", tmp_path / "nope2")
    assert build_catalog.scan_synced() == []
