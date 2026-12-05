"""Filesystem defaults for a checkout; installed users can supply explicit inputs."""

from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_DEVELOPMENT_PACKAGE = PROJECT_ROOT / "runtime" / "a2_development_18_v1"
DEFAULT_FDA_ARCHIVE = (
    PROJECT_ROOT.parent / "project_reference" / "RecallReady_Agent1_FDA_18_Starter.zip"
)
DEFAULT_FULL_INVENTORY = PROJECT_ROOT.parent / "02_retailer_inventory_SYNTHETIC.json"
