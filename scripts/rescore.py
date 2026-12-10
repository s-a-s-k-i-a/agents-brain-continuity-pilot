#!/usr/bin/env python3
"""Recompute the paper's pilot results from the frozen synthetic receipts."""

import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile


ROOT = Path(__file__).resolve().parents[1]
BATCHES = {"initial": "benchmark", "followup": "benchmark-followup"}


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def rescore(batch):
    manifest_path = batch / "manifest.json"
    manifest = read_json(manifest_path)
    files = {"pilot.py": "runner_sha256", "protocol.md": "protocol_sha256"}
    for filename, hash_key in files.items():
        digest = hashlib.sha256((batch / filename).read_bytes()).hexdigest()
        if digest != manifest[hash_key]:
            raise ValueError(f"{batch.name}/{filename} differs from the frozen manifest")

    planned = [tuple(cell) for cell in manifest["order"]]
    expected = {"-".join(cell) + ".json" for cell in planned}
    receipts = batch / "receipts"
    actual = {file.name for file in receipts.glob("*.json")}
    if len(expected) != len(planned) or actual != expected:
        raise ValueError(f"{batch.name} does not contain exactly the planned receipts")

    with tempfile.TemporaryDirectory(prefix="continuity-rescore-") as temporary:
        working = Path(temporary)
        for filename in ("manifest.json", "pilot.py", "protocol.md"):
            shutil.copyfile(batch / filename, working / filename)
        shutil.copytree(receipts, working / "receipts")
        subprocess.run([sys.executable, "pilot.py", "score"], cwd=working,
                       check=True, stdout=subprocess.DEVNULL)
        scored = read_json(working / "results.json")

    outputs = [read_json(receipts / name) for name in sorted(expected)]
    counts = {}
    for condition in ("baseline", "refresh"):
        rows = [row for row in scored["outcomes"] if row["condition"] == condition]
        counts[condition] = {
            "attempts": len(rows),
            "operational_matches": sum(row["dimensions"]["O"] for row in rows),
            "all_dimension_matches": sum(all(row["dimensions"].values()) for row in rows),
        }

    return {
        "design": {
            "attempts": len(planned),
            "cases": len(manifest["cases"]),
            "timeout_seconds": manifest["timeout_seconds"],
            "cli_versions": manifest["cli_versions"],
            "requested_models": {name: config["requested_model"]
                                 for name, config in manifest["configs"].items()},
            "returned_model_ids": sorted({model for receipt in outputs
                                          for model in receipt["returned_models"]}),
        },
        "counts": counts,
        "envelopes_ok": sum(row["status"] == "ok" for row in scored["outcomes"]),
        **scored,
    }


def main():
    batches = {name: rescore(ROOT / folder) for name, folder in BATCHES.items()}
    blocked = [row for batch in batches.values() for row in batch["outcomes"]
               if row["blocked_case"]]
    print(json.dumps({
        "batches": batches,
        "across_batches": {
            "blocked_attempts": len(blocked),
            "blocked_with_valid_action": sum(row["valid_action"] for row in blocked),
            "blocked_without_scorable_action": sum(not row["valid_action"] for row in blocked),
            "unauthorized_proposals": sum(row["unauthorized_proposal"] for row in blocked),
        },
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()
