"""Compatibility CLI for the offline development demonstration."""

from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from recallready.demo.runner import DEMO_CASES, create_demo, main


if __name__ == "__main__":
    raise SystemExit(main())
