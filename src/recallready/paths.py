"""Default input locations for a checkout or extracted evaluator package.

External installations should pass explicit paths or set the documented
RECALLREADY_FDA_ARCHIVE and RECALLREADY_DEVELOPMENT_PACKAGE overrides.
"""

from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_DEVELOPMENT_PACKAGE = PROJECT_ROOT / "data" / "development" / "18_v1"
DEFAULT_FDA_ARCHIVE = PROJECT_ROOT / "data" / "source" / "RecallReady_Agent1_FDA_18_Starter.zip"
DEFAULT_FULL_INVENTORY = PROJECT_ROOT.parent / "02_retailer_inventory_SYNTHETIC.json"
