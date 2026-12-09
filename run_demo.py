"""Start the packaged offline RecallReady demonstration using only standard Python."""

import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import platform
import subprocess
import sys
import venv
import xml.etree.ElementTree as ET


ROOT = Path(__file__).resolve().parent
CODE = ROOT
EXCLUDED_TESTS = (
    "tests/test_inventory_loader.py", "tests/test_inventory_store.py",
    "tests/test_a2_agent.py", "tests/test_a2_review_fixes.py",
)


def verify_integrity(root):
    """Detect missing/modified supplied files before installing or executing code."""
    manifest = root / "SHA256SUMS.txt"
    if not manifest.is_file():
        raise ValueError("SHA256SUMS.txt is missing; extract the complete package")
    seen = set()
    for line in manifest.read_text(encoding="utf-8").splitlines():
        digest, name = line.split("  ", 1)
        relative = PurePosixPath(name)
        if (relative.is_absolute() or ".." in relative.parts or "\\" in name
                or name in seen or len(digest) != 64):
            raise ValueError("Invalid package checksum entry")
        seen.add(name)
        path = root.joinpath(*relative.parts)
        if not path.is_file() or path.is_symlink() or root.resolve() not in path.resolve().parents:
            raise ValueError("Missing or unsafe package file: " + name)
        if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError("Package checksum mismatch: " + name)
    if not seen:
        raise ValueError("Package checksum manifest is empty")
    return len(seen)


def offline_environment():
    environment = dict(os.environ)
    for name in ("OPENAI_API_KEY", "QDRANT_URL", "QDRANT_API_KEY", "PYTHONPATH", "PYTHONHOME",
                 "LANGSMITH_API_KEY", "LANGCHAIN_API_KEY", "LANGSMITH_TRACING",
                 "LANGCHAIN_TRACING_V2", "RECALLREADY_A2_DEVELOPMENT_DIR",
                 "RECALLREADY_DEVELOPMENT_PACKAGE", "RECALLREADY_FDA_ARCHIVE",
                 "RECALLREADY_INVENTORY_JSON"):
        environment.pop(name, None)
    environment["PYTHONDONTWRITEBYTECODE"] = "1"
    environment["RECALLREADY_FDA_ARCHIVE"] = str(ROOT / "data/source/RecallReady_Agent1_FDA_18_Starter.zip")
    environment["RECALLREADY_DEVELOPMENT_PACKAGE"] = str(ROOT / "data/development/18_v1")
    environment["PIP_DISABLE_PIP_VERSION_CHECK"] = "1"
    return environment


def run(command, log, environment):
    print("Running:", " ".join(map(str, command)), flush=True)
    log.write("\nCOMMAND: " + " ".join(map(str, command)) + "\n")
    log.flush()
    with subprocess.Popen(list(map(str, command)), cwd=CODE, env=environment,
                          stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                          text=True, encoding="utf-8", errors="replace") as process:
        for line in process.stdout:
            print(line, end="", flush=True)
            log.write(line)
        code = process.wait()
    log.flush()
    if code:
        raise subprocess.CalledProcessError(code, command)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--verify", action="store_true", help="Run both approved test selections before the demo")
    mode.add_argument("--check-only", action="store_true", help="Verify supplied file checksums only")
    args = parser.parse_args()
    if sys.version_info[:2] != (3, 13):
        raise ValueError("Use Python 3.13: python3.13 run_demo.py (Mac/Linux) or py -3.13 run_demo.py (Windows)")
    print("Verified supplied files:", verify_integrity(ROOT), flush=True)
    if args.check_only:
        return
    output = ROOT / "outputs" / datetime.now(timezone.utc).strftime("run_%Y%m%dT%H%M%S%fZ")
    output.mkdir(parents=True, mode=0o700)
    environment = offline_environment()
    info = {"started_utc": datetime.now(timezone.utc).isoformat(), "platform": platform.platform(),
            "python": sys.version.split()[0], "mode": "offline fixture responses; no project API calls",
            "verify_requested": args.verify, "status": "running", "excluded_historical_tests": 21,
            "package": json.loads((ROOT / "PACKAGE_MANIFEST.json").read_text(encoding="utf-8"))}
    log_path = output / "execution.log"
    try:
        with log_path.open("x", encoding="utf-8") as log:
            environment_dir = CODE / ".venv"
            python = environment_dir / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
            if not environment_dir.exists():
                print("Creating package-local virtual environment...", flush=True)
                venv.EnvBuilder(with_pip=True).create(environment_dir)
            if not python.is_file():
                raise ValueError("Package .venv is incomplete; extract a fresh package into a new folder")
            requirements = CODE / "requirements.txt"
            wanted = hashlib.sha256(requirements.read_bytes() + (CODE / "pyproject.toml").read_bytes()).hexdigest()
            stamp = environment_dir / ".recallready-install.sha256"
            if not stamp.is_file() or stamp.read_text(encoding="utf-8").strip() != wanted:
                run([python, "-m", "pip", "install", "-e", ".[ui]"], log, environment)
                stamp.write_text(wanted + "\n", encoding="utf-8")
            run([python, "-m", "pip", "check"], log, environment)
            run([python, "-B", "-c",
                 "from pathlib import Path; from recallready.evidence.source import Source; from recallready.agent2.development_inventory import load_development_package; s=Source(); _, cases, manifest=load_development_package(Path('data/development/18_v1'),s); print(s.snapshot_id,manifest['counts'])"], log, environment)
            if args.verify:
                print("21 historical full-package tests are outside this selection; they are not counted as passed.")
                base = [python, "-B", "-m", "pytest", "-q", "-p", "no:cacheprovider", "--tb=short"]
                run(base + ["--ignore=" + name for name in EXCLUDED_TESTS]
                    + ["--junitxml=" + str(output / "regression.xml")], log, environment)
                run(base + ["tests/a2_development_inventory_checks.py", "tests/a2_development_demo_checks.py",
                            "-o", "junit_family=xunit1", "--junitxml=" + str(output / "development.xml")], log, environment)
                run(base + ["tests/streamlit_offline_integration_checks.py",
                            "-o", "junit_family=xunit1", "--junitxml=" + str(output / "ui_integration.xml")], log, environment)
                info["test_results"] = {}
                for name in ("regression", "development", "ui_integration"):
                    suites = list(ET.parse(output / (name + ".xml")).getroot().iter("testsuite"))
                    info["test_results"][name] = {key: sum(int(s.attrib.get(key, 0)) for s in suites)
                                                 for key in ("tests", "failures", "errors", "skipped")}
            run([python, "-B", "-m", "recallready.demo.runner", "--enable-a3", "--enable-a4",
                 "--output", output / "demo"], log, environment)
            demo = output / "demo"
            files = json.loads((demo / "manifest.json").read_text(encoding="utf-8"))["files"]
            for name, digest in files.items():
                if hashlib.sha256((demo / name).read_bytes()).hexdigest() != digest:
                    raise ValueError("Generated demo checksum mismatch: " + name)
            info["demo"] = json.loads((demo / "summary.json").read_text(encoding="utf-8"))
            info["status"] = "passed"
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        info.update(status="failed", error=str(error))
        raise
    finally:
        info["completed_utc"] = datetime.now(timezone.utc).isoformat()
        (output / "run_summary.json").write_text(json.dumps(info, indent=2) + "\n", encoding="utf-8")
        print("Run record:", output, flush=True)
    print("OFFLINE DEMONSTRATION COMPLETED. Human-review outcomes are expected.", flush=True)


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        print("SETUP/RUN FAILED:", error, file=sys.stderr)
        sys.exit(1)
