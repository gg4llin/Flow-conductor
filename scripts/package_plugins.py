#!/usr/bin/env python3
"""Bundle example plugins into distributable archives."""
from __future__ import annotations

import argparse
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PLUGINS_DIR = ROOT / "src" / "plugins" / "examples"
DIST_DIR = ROOT / "dist" / "plugins"


def package_plugin(plugin: Path, *, output_dir: Path) -> Path:
    output_dir.mkdir(parents=True, exist_ok=True)
    archive_name = f"{plugin.name}-plugin"
    archive_path = shutil.make_archive(str(output_dir / archive_name), "zip", plugin)
    return Path(archive_path)


def main() -> None:
    parser = argparse.ArgumentParser(description="Package example plugins")
    parser.add_argument(
        "--plugins",
        nargs="*",
        default=[p.name for p in PLUGINS_DIR.iterdir() if p.is_dir()],
        help="Specific plugins to package",
    )
    args = parser.parse_args()
    packaged = []
    for plugin_name in args.plugins:
        plugin = PLUGINS_DIR / plugin_name
        if not plugin.is_dir():
            print(f"[warn] Skipping missing plugin: {plugin_name}")
            continue
        archive = package_plugin(plugin, output_dir=DIST_DIR)
        packaged.append(archive)
        print(f"Packaged {plugin_name} -> {archive}")
    if not packaged:
        print("No plugins packaged.")


if __name__ == "__main__":  # pragma: no cover
    main()
