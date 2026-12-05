"""Build a checksum-verified offline evaluator candidate from a clean commit."""

import argparse
from datetime import datetime, timezone
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import subprocess
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo


ROOT = Path(__file__).resolve().parents[2]
BASELINE_SHA256 = "c86a232651006ea3bae0cbe76b519ee0ad2cee1b4219225be37d4fdeef8408fc"
INPUT_NAMES = (
    "inventory_development.json",
    "cases_development.json",
    "manifest.json",
)
VERSION = "1.0.1-rc7"


def git(*args: str) -> bytes:
    return subprocess.check_output(["git", "-C", str(ROOT), *args])


def digest(value: bytes) -> str:
    return sha256(value).hexdigest()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--baseline-zip", type=Path, required=True)
    parser.add_argument("--source-archive", type=Path, required=True)
    parser.add_argument("--development-package", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if git("status", "--porcelain").strip():
        raise ValueError("Commit or discard worktree changes before building")
    if args.output.exists() or args.output.with_name(args.output.name + ".sha256").exists():
        raise ValueError("Refusing to replace an existing candidate")
    baseline_bytes = args.baseline_zip.read_bytes()
    if digest(baseline_bytes) != BASELINE_SHA256:
        raise ValueError("Verified v3 backup ZIP checksum mismatch")
    with ZipFile(BytesIO(baseline_bytes)) as baseline:
        prefix = baseline.namelist()[0].split("/", 1)[0] + "/"
        old = {
            name[len(prefix):]: baseline.read(name)
            for name in baseline.namelist()
            if name.startswith(prefix) and not name.endswith("/")
        }
    previous = json.loads(old["PACKAGE_MANIFEST.json"])
    expected = {
        ("data/source/RecallReady_Agent1_FDA_18_Starter.zip"
         if name.startswith("project_reference/") else
         "data/development/18_v1/" + name.rsplit("/", 1)[1]): checksum
        for name, checksum in previous["input_sha256"].items()
    }
    inputs = {
        "data/source/RecallReady_Agent1_FDA_18_Starter.zip": args.source_archive.read_bytes(),
        **{
            "data/development/18_v1/" + name:
                (args.development_package / name).read_bytes()
            for name in INPUT_NAMES
        },
    }
    if set(inputs) != set(expected):
        raise ValueError("Approved input list changed")
    for name, content in inputs.items():
        if digest(content) != expected[name]:
            raise ValueError("Approved input mismatch: " + name)

    # Retain historical evidence with its original application revision.
    files = {name: value for name, value in old.items()
             if name.startswith("verification/")}
    with ZipFile(BytesIO(git("archive", "--format=zip", "HEAD"))) as source:
        for name in source.namelist():
            if not name.endswith("/"):
                files[name] = source.read(name)
    files.update(inputs)
    revision = git("rev-parse", "HEAD").decode().strip()
    metadata = {
        "package": "RecallReady offline evaluator candidate",
        "version": VERSION,
        "application_revision": revision,
        "source_commit_date": git("show", "-s", "--format=%cI", "HEAD").decode().strip(),
        "built_utc": datetime.now(timezone.utc).isoformat(),
        "python": "3.13",
        "input_sha256": expected,
        "scope": previous["scope"],
        "expected_tests": {"regression": 1170, "development": 75, "ui_integration": 1},
        "mode": "offline; simulated external responses; no project API credentials",
        "excluded_historical_full_package_tests": 21,
        "historical_live_application_revision": previous["application_revision"],
        "release_status": "candidate pending exact-ZIP Windows and macOS review",
        "contains_final_report_or_ppt": False,
        "dataset_url_status": "not supplied",
    }
    files["PACKAGE_MANIFEST.json"] = (json.dumps(metadata, indent=2) + "\n").encode()
    guide = (ROOT / "scripts" / "release" / "START_HERE.md").read_text(encoding="utf-8")
    for old_text, new_text in {
        "{{ZIP_NAME}}": args.output.name,
        "{{FOLDER}}": args.output.stem,
        "{{REVISION}}": revision,
    }.items():
        guide = guide.replace(old_text, new_text)
    if "{{" in guide:
        raise ValueError("Unrendered release-guide placeholder")
    files["START_HERE.md"] = guide.encode()
    files["run_demo.py"] = git("show", "HEAD:run_demo.py")
    files["SUBMISSION_STATUS.md"] = (
        "# Evaluator candidate " + VERSION + "\n\n"
        "This ZIP contains A1–A4, the offline CLI and Streamlit demo, approved "
        "development inputs and historical live evidence. The exact ZIP still "
        "needs Windows and macOS verification. The final 5–10 page PDF, "
        "matching presentation and working dataset link are separate team "
        "deliverables. See START_HERE.md.\n"
    ).encode()
    files["SHA256SUMS.txt"] = "".join(
        f"{digest(files[name])}  {name}\n"
        for name in sorted(files) if name != "SHA256SUMS.txt"
    ).encode()
    payload = BytesIO()
    with ZipFile(payload, "w") as archive:
        for name in sorted(files):
            info = ZipInfo(args.output.stem + "/" + name)
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            archive.writestr(info, files[name], compress_type=ZIP_DEFLATED)
    binary = payload.getvalue()
    with args.output.open("xb") as handle:
        handle.write(binary)
    with args.output.with_name(args.output.name + ".sha256").open("x") as handle:
        handle.write(f"{digest(binary)}  {args.output.name}\n")
    print(json.dumps({
        "path": str(args.output), "sha256": digest(binary),
        "application_revision": revision, "files": len(files),
    }, indent=2))


if __name__ == "__main__":
    main()
