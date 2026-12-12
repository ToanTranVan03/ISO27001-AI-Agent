"""Reproduce local OCR acceptance on synthetic scans, without DB or model calls."""

import argparse
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from evidence_collectors.visual_reader import IMAGE_TAG, read_visual  # noqa: E402
from scripts.ocr_source_fixtures import create  # noqa: E402


def run(output: Path) -> dict:
    create(output)
    rows = []
    for filename in (
        "scan.png",
        "scan.jpg",
        "scan.pdf",
        "rotated.png",
        "blurred.png",
        "blank.png",
        "blank-page.pdf",
        "missing-page.pdf",
        "broken.pdf",
    ):
        try:
            result = read_visual(filename, (output / filename).read_bytes())
            (output / (filename + ".reading.json")).write_text(
                json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8"
            )
            extraction = result["extraction"]
            clear = filename in (
                "scan.png",
                "scan.jpg",
                "scan.pdf",
                "rotated.png",
                "missing-page.pdf",
            )
            expected_unclear = filename in ("blurred.png", "blank.png", "blank-page.pdf")
            passed = (not clear or "HR-017" in result["text"]) and (
                not expected_unclear or bool(extraction["unclear_pages"])
            )
            passed = passed and not extraction["completeness_verified"]
            rows.append(
                {
                    "file": filename,
                    "characters": len(result["text"]),
                    "extraction": extraction,
                    "passed": passed,
                }
            )
        except ValueError as exc:
            rows.append({"file": filename, "error": str(exc), "passed": filename == "broken.pdf"})
    proof = {
        "synthetic": True,
        "image_id": subprocess.check_output(
            ["docker", "image", "inspect", IMAGE_TAG, "--format", "{{.Id}}"], text=True
        ).strip(),
        "engine": subprocess.check_output(
            ["docker", "run", "--rm", "--network=none", IMAGE_TAG, "--version"], text=True
        ).splitlines()[0],
        "results": rows,
        "passed": all(r["passed"] for r in rows),
        "limit": ("Recognition may omit Vietnamese accents even with high confidence; "
                  "human reading confirmation required"),
    }
    (output / "proof.json").write_text(
        json.dumps(proof, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    return proof


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    result = run(parser.parse_args().output)
    print(json.dumps({"cases": len(result["results"]), "passed": result["passed"]}))
    raise SystemExit(0 if result["passed"] else 1)
