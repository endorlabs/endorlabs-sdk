"""Console entrypoint: ``endor-scan-profiles``."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from endorlabs.context.paths import task_activity_dir
from endorlabs.workflows.common.cli_client import (
    add_client_auth_arguments,
    client_from_namespace_args,
)
from endorlabs.workflows.scan_profiles.sync_paths import (
    MISSING_SEED_MESSAGE,
    MissingSeedError,
    sync_excluded_paths,
)


def _build_parser() -> argparse.ArgumentParser:
    """Build the ``endor-scan-profiles`` argument parser."""
    parser = argparse.ArgumentParser(
        prog="endor-scan-profiles",
        description=(
            "ScanProfile management workflows. "
            "v1: sync-exclusions (additive excluded_paths merge)."
        ),
    )
    sub = parser.add_subparsers(dest="command", required=True)

    sync = sub.add_parser(
        "sync-exclusions",
        help=(
            "Additively merge excluded_paths onto ScanProfiles. "
            "Default seed: --from-profile. "
            "Opt-in: --from-all-profiles concatenates all profiles (deduped)."
        ),
    )
    _ = sync.add_argument(
        "-n",
        "--tenant",
        required=True,
        help="Tenant namespace root.",
    )
    seed = sync.add_mutually_exclusive_group(required=False)
    _ = seed.add_argument(
        "--from-profile",
        default=None,
        help="Source ScanProfile name or UUID; seed = its excluded_paths.",
    )
    _ = seed.add_argument(
        "--from-all-profiles",
        action="store_true",
        help=(
            "Concatenate excluded_paths from ALL ScanProfiles (deduped) "
            "and distribute that seed."
        ),
    )
    _ = sync.add_argument(
        "--excludes-file",
        type=Path,
        default=None,
        help="Optional supplement file (one glob per line; # comments).",
    )
    _ = sync.add_argument(
        "--exclude",
        action="append",
        default=None,
        help="Optional supplement glob (repeatable). Not a standalone seed.",
    )
    _ = sync.add_argument(
        "--csv",
        type=Path,
        default=None,
        help="Optional ScanProfile selection CSV (uuid/name columns).",
    )
    _ = sync.add_argument(
        "--filter",
        default=None,
        help="Optional ScanProfile list filter.",
    )
    _ = sync.add_argument(
        "--project-filter",
        default=None,
        help="Optional Project filter; targets = distinct scan_profile_uuid.",
    )
    _ = sync.add_argument(
        "--project-tag",
        default=None,
        help='Optional Project tag (meta.tags contains "<tag>").',
    )
    _ = sync.add_argument(
        "--include-default",
        action="store_true",
        help="With project selection, also include is_default ScanProfile.",
    )
    _ = sync.add_argument(
        "--include-source",
        action="store_true",
        help="With --from-profile, also update the source profile.",
    )
    _ = sync.add_argument(
        "-b",
        "--batch",
        type=int,
        default=35,
        help="Max profiles to mutate this run (default 35).",
    )
    _ = sync.add_argument(
        "--apply",
        action="store_true",
        help="Persist updates (default: dry-run).",
    )
    _ = sync.add_argument(
        "--results-dir",
        type=Path,
        default=None,
        help=(
            "Directory for results CSV + summary JSON "
            f"(default: {task_activity_dir('<tenant>', 'scan-profiles').as_posix()}/)."
        ),
    )
    add_client_auth_arguments(sync)
    return parser


def main(argv: list[str] | None = None) -> int:
    """CLI main; returns process exit code."""
    parser = _build_parser()
    args = parser.parse_args(argv)

    if args.command != "sync-exclusions":
        parser.error(f"unknown command: {args.command}")

    tenant = str(args.tenant).strip()
    client = client_from_namespace_args(tenant, args)

    results_dir = args.results_dir
    if results_dir is None:
        results_dir = task_activity_dir(tenant, "scan-profiles")

    try:
        result = sync_excluded_paths(
            client,
            tenant=tenant,
            from_profile=args.from_profile,
            from_all_profiles=bool(args.from_all_profiles),
            excludes_file=args.excludes_file,
            exclude=args.exclude,
            csv_path=args.csv,
            filter=args.filter,
            project_filter=args.project_filter,
            project_tag=args.project_tag,
            include_default=bool(args.include_default),
            include_source=bool(args.include_source),
            batch=int(args.batch),
            apply=bool(args.apply),
            results_dir=Path(results_dir),
        )
    except MissingSeedError as exc:
        print(str(exc) or MISSING_SEED_MESSAGE, file=sys.stderr)
        return 2
    except (ValueError, LookupError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1

    print(result.message)
    if result.results_csv:
        print(f"wrote {result.results_csv}")
    if result.summary_json:
        print(f"wrote {result.summary_json}")
    return 1 if result.errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
