#!/usr/bin/env python3
"""Reorganize the existing 50 manual-agent benchmark packages.

Run from the repository root:
    python Agent-builder/reorganize_benchmark.py          # preflight only
    python Agent-builder/reorganize_benchmark.py --apply  # move after validation

The script does not generate answers, alter GIS inputs, or upload datasets.
All former Benchmark top-level files are retained in Benchmark/Temp.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import shutil
from pathlib import Path

BENCHMARK = Path(__file__).resolve().parent / "Benchmark"
DOMAINS = {
    "CART": "Cartography",
    "DPM": "Data_Management",
    "SPA": "Spatial_Analysis",
    "MOD": "Spatial_Modeling",
    "WEB": "Web_GIS",
    "URB": "Urban_Planning",
    "HYD": "Hydrology",
    "ENV": "Environmental_Science",
    "PHL": "Public_Health",
    "DIS": "Disaster_Management",
}
KINDS = ("SEL", "PAR", "WRK", "DIA", "VAL")


def digest(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def preflight() -> list[tuple[Path, Path]]:
    source = BENCHMARK / "data" / "bench50" / "tasks"
    if not source.is_dir():
        raise RuntimeError(f"Missing original task packages: {source}")
    if (BENCHMARK / "Temp").exists():
        raise RuntimeError("Benchmark/Temp already exists: refusing to mix migrations")
    if any((BENCHMARK / name).exists() for name in DOMAINS.values()):
        raise RuntimeError("One or more destination agent folders already exist")
    expected = {f"{domain}_{kind}_01" for domain in DOMAINS for kind in KINDS}
    actual = {p.name for p in source.iterdir() if p.is_dir()}
    if actual != expected:
        raise RuntimeError(f"Expected exactly 50 task folders; missing={sorted(expected - actual)}, unexpected={sorted(actual - expected)}")

    plans = []
    for domain, folder in DOMAINS.items():
        for index, kind in enumerate(KINDS, start=1):
            task = source / f"{domain}_{kind}_01"
            destination = BENCHMARK / folder / f"Question_{index:02d}"
            question = task / "question.txt"
            manifest = task / "input_manifest.json"
            inputs = task / "inputs"
            if not question.is_file() or not question.read_text(encoding="utf-8").strip():
                raise RuntimeError(f"{task.name}: question.txt missing or empty")
            if set(p.name for p in task.iterdir()) != {"question.txt", "inputs", "input_manifest.json"}:
                raise RuntimeError(f"{task.name}: unexpected files; preserve them before migration")
            if not inputs.is_dir() or not manifest.is_file():
                raise RuntimeError(f"{task.name}: inputs/ or input_manifest.json missing")
            spec = json.loads(manifest.read_text(encoding="utf-8"))
            listed = spec.get("files")
            if not isinstance(listed, list) or not listed:
                raise RuntimeError(f"{task.name}: empty or invalid manifest")
            names = {item["name"] for item in listed}
            files = {p.name for p in inputs.iterdir() if p.is_file()}
            if files != names or len(names) != len(listed):
                raise RuntimeError(f"{task.name}: input listing differs from manifest")
            if any(not (inputs / item["name"]).is_file() or
                   digest(inputs / item["name"]) != item["sha256"]
                   for item in listed):
                raise RuntimeError(f"{task.name}: checksum mismatch")
            if any(p.is_symlink() for p in task.rglob("*")):
                raise RuntimeError(f"{task.name}: symlinks not supported")
            plans.append((task, destination))
    if len(plans) != 50:
        raise RuntimeError(f"Expected 50 verified tasks, got {len(plans)}")
    return plans


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--apply", action="store_true", help="Perform the checked moves")
    args = parser.parse_args()
    plans = preflight()
    extras = [item for item in BENCHMARK.iterdir()
              if item.name not in set(DOMAINS.values()) | {"Temp"}]
    print(f"Preflight OK: {len(plans)} verified task packages; {len(extras)} existing top-level items to archive.")
    for domain, folder in DOMAINS.items():
        print(f"  {folder}: {sum(src.name.startswith(domain + '_') for src, _ in plans)} questions")
    print("Archiving original top-level entries to Benchmark/Temp:")
    for entry in extras:
        print(f"  {entry.name}")
    if not args.apply:
        print("No changes made. Rerun with --apply to execute.")
        return

    temp = BENCHMARK / "Temp"
    temp.mkdir()
    # Move existing packages first, then archive their emptied source hierarchy.
    for original, destination in plans:
        destination.parent.mkdir(exist_ok=True)
        shutil.move(str(original), str(destination))
    # Keep question folders exactly as requested; retain manifests in Temp.
    manifests = temp / "package_manifests"
    manifests.mkdir()
    for original, destination in plans:
        shutil.move(str(destination / "input_manifest.json"),
                    str(manifests / (original.name + ".json")))
    for entry in extras:
        shutil.move(str(entry), str(temp / entry.name))
    for _, destination in plans:
        if {p.name for p in destination.iterdir()} != {"question.txt", "inputs"}:
            raise RuntimeError(f"Unexpected contents after migration: {destination}")
        if not (destination / "question.txt").is_file() or not (destination / "inputs").is_dir():
            raise RuntimeError(f"Post-migration validation failed: {destination}")
    print("Migration complete: 50 question folders under ten agent names.")
    print("Other previous Benchmark contents preserved under Benchmark/Temp.")
    print("No files were deleted and nothing was pushed to GitHub.")


if __name__ == "__main__":
    main()
