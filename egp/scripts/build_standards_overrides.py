#!/usr/bin/env python3
"""Merge core/standards-additions.yaml into upstream ProZorro codelists.

The upstream files come from the pinned core image, e.g.:
  docker compose run --rm --no-deps --entrypoint cat core \\
    /app/.venv/lib/python3.13/site-packages/standards/codelists/tender/tender_currency.json > upstream/tender_currency.json
  (same for organizations/identifier_scheme.json)
Then: python3 scripts/build_standards_overrides.py --upstream-dir upstream/
Re-run whenever the pinned core commit changes its standards version.
"""
import argparse
import json
import sys
from pathlib import Path

import yaml

EGP_DIR = Path(__file__).resolve().parent.parent
FILES = ("tender_currency.json", "identifier_scheme.json")


def merge(upstream_currencies, upstream_schemes, additions):
    currencies = dict(upstream_currencies)
    for code, entry in additions["currencies"].items():
        if code in currencies:
            raise ValueError(f"currency {code} already exists upstream; remove it from the additions")
        if entry["code"] != code:
            raise ValueError(f"currency key {code} does not match its code {entry['code']}")
        currencies[code] = entry

    schemes = {"attributes": upstream_schemes["attributes"], "data": list(upstream_schemes["data"])}
    existing = {s["code"] for s in schemes["data"]}
    for scheme in additions["identifier_schemes"]:
        if scheme["code"] in existing:
            raise ValueError(f"identifier scheme {scheme['code']} already exists upstream")
        schemes["data"].append(scheme)
    return currencies, schemes


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--upstream-dir", type=Path, required=True)
    parser.add_argument("--additions", type=Path, default=EGP_DIR / "core" / "standards-additions.yaml")
    parser.add_argument("--out-dir", type=Path, default=EGP_DIR / "core" / "standards-overrides")
    args = parser.parse_args(argv)

    up_cur = json.loads((args.upstream_dir / FILES[0]).read_text())
    up_sch = json.loads((args.upstream_dir / FILES[1]).read_text())
    currencies, schemes = merge(up_cur, up_sch, yaml.safe_load(args.additions.read_text()))

    args.out_dir.mkdir(parents=True, exist_ok=True)
    for name, data in zip(FILES, (currencies, schemes)):
        (args.out_dir / name).write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n")
        print(f"wrote {args.out_dir / name}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
