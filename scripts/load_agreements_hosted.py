"""Load a release of state tax agreements into the hosted project. docs/runbook.md.

    uv run python scripts/load_agreements_hosted.py va_vedp_exemption_agreements \\
        <the table>.csv <the folder of released files> --received-at 2026-12-03T14:59:00-05:00

`pipeline.agreements` loads a release and needs the hosted database's address and the
archive's key. This puts them together for one command, the way
scripts/store_by_hand_hosted.py does, and keeps them in memory only: the database password
from a prompt that shows nothing, the key from Supabase's own tool. Neither is printed, logged
or written to a file, and neither is left in the shell afterwards.

The table and every file are checked first, before anything is asked for. A table or a file
that is refused stops the command there. No request is made to any agency's site.

The files are stored before any row is written. A load that stops part way leaves no row,
and running it again stores only what is missing.

The exit code is 0 when the release is loaded, 1 when the table or a file is refused and 2
when this command could not start.
"""

from __future__ import annotations

import argparse
import datetime as dt
import getpass
import importlib.util
import sys
from collections.abc import Callable
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
if str(REPO) not in sys.path:  # run as a file, the repository is not on the path
    sys.path.insert(0, str(REPO))

from pipeline import agreements  # noqa: E402

_spec = importlib.util.spec_from_file_location(
    "store_by_hand_hosted", Path(__file__).with_name("store_by_hand_hosted.py")
)
hosted = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(hosted)


def main(
    argv: list[str] | None = None,
    *,
    ask: Callable[[str], str] = getpass.getpass,
    keys: Callable[[str], str] = hosted._list_keys,
    connect: Callable[[str], str | None] = hosted._refusal,
    load: Callable[[list[str]], int] = agreements.main,
    temp: Path = hosted.TEMP,
) -> int:
    parser = argparse.ArgumentParser(
        description="Load a release of state tax agreements into the hosted project."
    )
    parser.add_argument("source_id", help="the id in config/sources.yaml")
    parser.add_argument("table", type=Path, help="the table a person made of the release")
    parser.add_argument("folder", type=Path, help="the folder of released files")
    parser.add_argument("--received-at", required=True, metavar="TIME")
    args = parser.parse_args(argv)

    # The release first. A table or a file that is refused stops here, before any secret.
    try:
        received = dt.datetime.fromisoformat(args.received_at)
    except ValueError:
        print(f"not loaded: {args.received_at} is not a time", file=sys.stderr)
        return 1
    if received.tzinfo is None:
        print("not loaded: the time needs a time zone", file=sys.stderr)
        return 1
    try:
        _, found, _ = agreements.prepare(args.source_id, args.table, args.folder)
    except agreements.Refused as exc:
        print(f"not loaded: {exc}", file=sys.stderr)
        return 1

    try:
        settings = hosted.hosted_settings(
            ask, keys, connect, temp,
            (f"The table and its {len(found)} files are in order. "
             "This loads them into the hosted project.",),
        )  # fmt: skip
    except hosted.CannotStart as exc:
        print(f"Not started: {exc}")
        print("Nothing was loaded.")
        return 2

    with hosted.in_the_shell(settings):
        return load(
            [args.source_id, str(args.table), str(args.folder), "--received-at", args.received_at]
        )


if __name__ == "__main__":
    raise SystemExit(main())
