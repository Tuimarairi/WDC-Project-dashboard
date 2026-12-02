"""Consistency checks across the Phase 1 localisation config.

Run: python3 -m localisation.validate   (from the egp/ directory)
Exit status is non-zero if any check fails. Known legal gaps are reported, not failed.
"""
import json
import re
import sys
from pathlib import Path

import yaml

from localisation.rules import EGP_DIR, load_rules

ENTITY_TYPES = {"ministry", "provincial_government", "city_council"}
FIT_LEVELS = {"good", "partial", "gap"}
CHANGE_STATUSES = {"done", "fork", "open"}
# Contract parties that are not system roles.
NON_ROLE_SIGNATORIES = {"counterparty", "accountable_officer_or_authorised_officer"}
SOURCED_SECTIONS = ("timelines", "calendar_rules", "separation_of_duties", "prohibitions", "transparency", "confidentiality")


def defined_issues(mapping_path):
    text = Path(mapping_path).read_text()
    return set(re.findall(r"^\| (LI-\d{2}) \|", text, flags=re.M))


def referenced_issues(node):
    found = set()
    if isinstance(node, dict):
        for key, value in node.items():
            if key == "issue" and isinstance(value, str):
                found.add(value)
            found |= referenced_issues(value)
    elif isinstance(node, list):
        for value in node:
            found |= referenced_issues(value)
    return found


def check_band_set(name, spec):
    """Bands must run from 0 to infinity with no overlap, and gaps only where declared."""
    errors, gaps = [], []
    items = spec["items"]
    known = {g["at"]: g["issue"] for g in spec.get("known_gaps", [])}
    first = items[0]["min"]
    if first["value"] != 0 or not first["inclusive"]:
        errors.append(f"{name}: first band must start at 0 inclusive")
    for prev, nxt in zip(items, items[1:]):
        upper, lower = prev["max"], nxt["min"]
        if upper is None:
            errors.append(f"{name}: unbounded band is not last")
            break
        if upper["value"] != lower["value"]:
            errors.append(f"{name}: bands do not meet ({upper['value']} vs {lower['value']})")
        elif upper["inclusive"] and lower["inclusive"]:
            errors.append(f"{name}: bands overlap at {upper['value']}")
        elif not upper["inclusive"] and not lower["inclusive"]:
            point = upper["value"]
            if point in known:
                gaps.append(f"{name}: SBD {point} is not covered ({known[point]})")
            else:
                errors.append(f"{name}: undeclared gap at {point}")
    if items[-1]["max"] is not None:
        errors.append(f"{name}: last band must be unbounded")
    for item in items:
        if item["outcome"] is None:
            if "issue" not in item:
                errors.append(f"{name}: band without an outcome must cite a legal issue")
            else:
                gaps.append(f"{name}: up to SBD {item['max']['value']} is not prescribed ({item['issue']})")
        elif "source" not in item:
            errors.append(f"{name}: band ending {item['max']} has no source")
    return errors, gaps


def check_rules(rules, issues_defined):
    errors, gaps = [], []
    role_ids = {r["id"] for r in rules["roles"]}
    board_ids = set(rules["boards"])
    methods = rules["methods"]

    for name, spec in rules["bands"].items():
        e, g = check_band_set(name, spec)
        errors += e
        gaps += g

    for item in rules["bands"]["method_goods_works_non_consulting"]["items"]:
        for outcome in (item["outcome"], item.get("override", {}).get("outcome")):
            if outcome is not None and outcome not in methods:
                errors.append(f"method band names unknown method {outcome!r}")

    for item in rules["bands"]["award_authority"]["items"]:
        if item["outcome"] is not None and item["outcome"] not in role_ids | board_ids:
            errors.append(f"award authority {item['outcome']!r} is neither a role nor a board")

    for item in rules["bands"]["contract_signature"]["items"]:
        out = item["outcome"]
        for person in out["signatories"] + [out["countersignatory"]]:
            if person is not None and person not in role_ids | NON_ROLE_SIGNATORIES:
                errors.append(f"signatory {person!r} is not a role")

    for method_id, spec in methods.items():
        if "source" not in spec:
            errors.append(f"method {method_id} has no source")
    for section in SOURCED_SECTIONS:
        for entry in rules[section]:
            if "source" not in entry:
                errors.append(f"{section}.{entry['id']} has no source")

    timelines = {t["id"]: t["days"] for t in rules["timelines"]}
    pairs = [
        (methods["national_competitive_tendering"]["min_tendering_period_days"], "nct_min_tendering_period"),
        (methods["international_competitive_tendering"]["min_tendering_period_days"], "ict_min_tendering_period"),
        (methods["simple_procurement"]["min_days_to_respond"], "rfq_min_response_time"),
        (methods["simple_procurement"]["min_quotation_validity_days"], "quotation_min_validity"),
        (methods["consulting_firm_qcbs"]["min_eoi_period_days"], "consulting_eoi_min_period"),
        (rules["evaluation"]["pre_qualification"]["min_application_period_days"], "prequalification_min_application_period"),
    ]
    for method_days, timeline_id in pairs:
        if method_days != timelines.get(timeline_id):
            errors.append(f"{timeline_id}: method says {method_days} days, timeline says {timelines.get(timeline_id)}")

    weight = methods["consulting_firm_qcbs"]["quality_weight_percent"]
    if not 0 <= weight["min"] <= weight["max"] <= 100:
        errors.append("QCBS quality weight range is invalid")

    for board_id, board in rules["boards"].items():
        if "members" in board and board.get("chair") not in board["members"]:
            errors.append(f"{board_id}: chair is not a member")
        if "members" in board and board.get("quorum", 0) > len(board["members"]):
            errors.append(f"{board_id}: quorum exceeds membership")

    for issue in sorted(referenced_issues(rules) - issues_defined):
        errors.append(f"rules cite {issue}, which is not defined in the legal mapping")
    return errors, gaps


def check_entities(entities):
    errors = []
    ids = [e["id"] for e in entities["entities"]]
    for dup in sorted({i for i in ids if ids.count(i) > 1}):
        errors.append(f"duplicate procuring entity id {dup}")
    for ent in entities["entities"]:
        if ent["type"] not in ENTITY_TYPES:
            errors.append(f"{ent['id']}: unknown entity type {ent['type']!r}")
        if not ent.get("name"):
            errors.append(f"{ent['id']}: missing name")
    if "MOFT" not in ids:
        errors.append("MOFT must be a procuring entity (it hosts TPU and the CTB secretariat)")
    return errors


def check_method_mapping(mapping, rules):
    errors = []
    mapped, defined = set(mapping["mappings"]), set(rules["methods"])
    for missing in sorted(defined - mapped):
        errors.append(f"SI method {missing} has no ProZorro mapping")
    for extra in sorted(mapped - defined):
        errors.append(f"mapping lists {extra}, which is not an SI method")
    for method_id, entry in mapping["mappings"].items():
        if entry["fit"] not in FIT_LEVELS:
            errors.append(f"{method_id}: fit must be one of {sorted(FIT_LEVELS)}")
        if entry["fit"] != "good" and not entry.get("reasons"):
            errors.append(f"{method_id}: a {entry['fit']} fit needs reasons")
    for change in mapping.get("localisation_changes", []):
        if change.get("status") not in CHANGE_STATUSES:
            errors.append(f"localisation change {change['id']}: status must be one of {sorted(CHANGE_STATUSES)}")
    return errors


def check_realm(rules, entities, realm_path):
    import build_realm  # scripts/ is on the path (see pytest.ini and main())

    expected = json.dumps(build_realm.build(rules, entities), indent=2) + "\n"
    if not Path(realm_path).exists() or Path(realm_path).read_text() != expected:
        return [f"{realm_path} is out of date; run scripts/build_realm.py"]
    return []


def run(base=EGP_DIR):
    base = Path(base)
    rules = load_rules(base / "config" / "procurement-rules.yaml")
    entities = yaml.safe_load((base / "config" / "procuring-entities.yaml").read_text())
    mapping = yaml.safe_load((base / "core" / "method-mapping.yaml").read_text())
    issues = defined_issues(base / "docs" / "legal-regulatory-mapping.md")

    errors, gaps = check_rules(rules, issues)
    errors += check_entities(entities)
    errors += check_method_mapping(mapping, rules)
    errors += check_realm(rules, entities, base / "identity" / "realm-sig-egp.json")
    return errors, gaps


def main():
    sys.path.insert(0, str(EGP_DIR / "scripts"))
    errors, gaps = run()
    for gap in gaps:
        print(f"LEGAL GAP  {gap}")
    for error in errors:
        print(f"ERROR      {error}")
    print(f"{len(errors)} error(s), {len(gaps)} known legal gap(s)")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
