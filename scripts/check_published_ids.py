"""Keep stored external filament references resolvable during unattended upstream merges."""

import argparse
import json
from pathlib import Path


def read_ids(path: Path) -> set[str]:
    with path.open(encoding="utf-8") as source:
        return {row["id"] for row in json.load(source)}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("published", type=Path, help="compiled catalog on the fork's main branch")
    parser.add_argument("candidate", type=Path, help="compiled catalog proposed by the upstream sync")
    args = parser.parse_args()
    published = read_ids(args.published)
    missing = sorted(published - read_ids(args.candidate))
    if missing:
        print(f"Automatic sync would remove {len(missing)} published filament IDs:")
        for value in missing[:25]:
            print(value)
        if len(missing) > 25:
            print(f"... and {len(missing) - 25} more")
        return 1
    print(f"All {len(published)} published filament IDs remain available.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
