"""ScanProfile management workflows.

Package home for ScanProfile operations. This pass ships the **paths**
module (``sync-exclusions`` / excluded_paths additive merge).
"""

from __future__ import annotations

from endorlabs.workflows.scan_profiles.merge import merge_path_lists
from endorlabs.workflows.scan_profiles.sync_paths import (
    MISSING_SEED_MESSAGE,
    SyncPathsResult,
    sync_excluded_paths,
)

__all__ = [
    "MISSING_SEED_MESSAGE",
    "SyncPathsResult",
    "merge_path_lists",
    "sync_excluded_paths",
]
