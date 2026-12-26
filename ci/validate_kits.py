#!/usr/bin/env python3
"""Validate all kits/*/spec.yaml files and syntax-check lifecycle shell hooks."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import yaml


REPO_ROOT = Path(__file__).resolve().parent.parent


def validate_kit_spec(spec_path: Path) -> list[str]:
    errors: list[str] = []
    try:
        data = yaml.safe_load(spec_path.read_text(encoding="utf-8"))
    except Exception as exc:
        return [f"{spec_path}: YAML parse error: {exc}"]

    if not isinstance(data, dict):
        return [f"{spec_path}: top-level document must be a mapping"]

    if str(data.get("schemaVersion")) != "3":
        errors.append(f"{spec_path}: expected schemaVersion '3', got {data.get('schemaVersion')!r}")

    for cap in data.get("capabilities", []) or []:
        if not isinstance(cap, dict) or cap.get("type") != "com.docker.sandbox/lifecycle@1":
            continue
        cfg = cap.get("config") or {}
        for phase in ("install", "startup"):
            for idx, step in enumerate(cfg.get(phase) or []):
                if not isinstance(step, dict):
                    continue
                cmd = step.get("command")
                if not cmd:
                    continue
                for shell in ("sh", "bash"):
                    res = subprocess.run(
                        [shell, "-n"],
                        input=cmd,
                        text=True,
                        capture_output=True,
                    )
                    if res.returncode != 0:
                        msg = (res.stderr or res.stdout).strip()
                        errors.append(
                            f"{spec_path}: {phase}[{idx}] failed `{shell} -n`: {msg}"
                        )
    return errors


def main() -> int:
    specs = sorted((REPO_ROOT / "kits").glob("*/spec.yaml"))
    if not specs:
        print("No kit spec.yaml files found under kits/", file=sys.stderr)
        return 1

    all_errors: list[str] = []
    for spec in specs:
        errs = validate_kit_spec(spec)
        if errs:
            all_errors.extend(errs)
        else:
            print(f"OK: {spec.relative_to(REPO_ROOT)}")

    if all_errors:
        print("\nValidation failed:", file=sys.stderr)
        for err in all_errors:
            print(f"  - {err}", file=sys.stderr)
        return 1

    print(f"\nAll {len(specs)} kit specs passed YAML and sh/bash syntax checks.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
