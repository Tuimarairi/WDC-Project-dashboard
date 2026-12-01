import copy

import pytest

from localisation import validate
from localisation.rules import EGP_DIR, load_rules


@pytest.fixture(scope="module")
def rules():
    return load_rules()


@pytest.fixture(scope="module")
def issues():
    return validate.defined_issues(EGP_DIR / "docs" / "legal-regulatory-mapping.md")


def test_committed_config_is_consistent():
    errors, gaps = validate.run()
    assert errors == []
    # The four gaps found by reading the Regulations, and no others.
    assert len(gaps) == 4
    assert any("LI-07" in g for g in gaps)


def test_detects_overlapping_bands(rules, issues):
    broken = copy.deepcopy(rules)
    broken["bands"]["award_authority"]["items"][2]["min"]["inclusive"] = True
    errors, _ = validate.check_rules(broken, issues)
    assert any("overlap at 100000" in e for e in errors)


def test_detects_undeclared_gap(rules, issues):
    broken = copy.deepcopy(rules)
    broken["bands"]["method_goods_works_non_consulting"]["known_gaps"] = []
    errors, _ = validate.check_rules(broken, issues)
    assert any("undeclared gap at 5000000" in e for e in errors)


def test_detects_method_and_timeline_disagreeing(rules, issues):
    broken = copy.deepcopy(rules)
    broken["methods"]["national_competitive_tendering"]["min_tendering_period_days"] = 10
    errors, _ = validate.check_rules(broken, issues)
    assert any("nct_min_tendering_period" in e for e in errors)


def test_detects_undefined_legal_issue(rules, issues):
    broken = copy.deepcopy(rules)
    broken["bands"]["contract_signature"]["items"][1]["issue"] = "LI-99"
    errors, _ = validate.check_rules(broken, issues)
    assert any("LI-99" in e for e in errors)


def test_detects_unknown_countersignatory(rules, issues):
    broken = copy.deepcopy(rules)
    broken["bands"]["contract_signature"]["items"][2]["outcome"]["countersignatory"] = "minister"
    errors, _ = validate.check_rules(broken, issues)
    assert any("'minister'" in e for e in errors)


def test_detects_duplicate_entities():
    errors = validate.check_entities({"entities": [
        {"id": "MOFT", "type": "ministry", "name": "Finance"},
        {"id": "MOFT", "type": "ministry", "name": "Finance again"},
    ]})
    assert any("duplicate" in e for e in errors)


def test_method_mapping_must_cover_every_method(rules):
    errors = validate.check_method_mapping({"mappings": {}}, rules)
    assert len(errors) == len(rules["methods"])
