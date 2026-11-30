"""Shared assertions for files created with owner-only POSIX permissions."""

import os
import stat


def assert_private_file_mode_on_posix(path):
    """Check file existence on every platform and exact permissions on POSIX."""
    assert path.is_file()
    if os.name == "posix":
        assert stat.S_IMODE(path.stat().st_mode) == 0o600
