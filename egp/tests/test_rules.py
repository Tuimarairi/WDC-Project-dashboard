"""Worked examples from the PFM (Procurement) Regulations 2021.

Each case states what the Regulations require for a purchase of a given category and
value; the rules engine must agree. If TPU changes a threshold, these tests show which
outcomes move.
"""
import pytest

from localisation.rules import LegalGap, band_for, load_rules, requirements_for


@pytest.fixture(scope="module")
def rules():
    return load_rules()


def test_simple_procurement_band(rules):
    req = requirements_for(rules, "goods", 50_000)
    assert req.method == "simple_procurement"
    assert req.award_authority == "procurement_officer"
    assert "tpu_compliance_check" in req.award_prerequisites
    assert req.countersignatory is None
    assert rules["methods"]["simple_procurement"]["min_quotations"] == 3


def test_simple_procurement_upper_edge_is_inclusive(rules):
    # reg 4: simple procurement is "not more than $100,000"
    assert requirements_for(rules, "works", 100_000).method == "simple_procurement"
    assert requirements_for(rules, "works", 100_000.01).method == "national_competitive_tendering"


def test_ministerial_tender_board_band(rules):
    req = requirements_for(rules, "goods", 250_000)
    assert req.method == "national_competitive_tendering"
    assert req.award_authority == "ministerial_tender_board"
    assert set(req.award_prerequisites) == {
        "tpu_approval_of_tender_documents",
        "accountant_general_endorsement_to_tender",
    }
    assert req.countersignatory == "accountant_general"  # reg 16(2)
    assert req.personal_countersignature is True  # reg 16(4)
    assert req.min_tendering_period_days == 14  # reg 53


def test_central_tender_board_starts_at_500k_inclusive(rules):
    # reg 19(1): CTB awards "$500,000 or more"; reg 29(1): MTB "less than $500,000"
    assert requirements_for(rules, "goods", 499_999.99).award_authority == "ministerial_tender_board"
    req = requirements_for(rules, "goods", 500_000)
    assert req.award_authority == "central_tender_board"
    assert req.countersignatory == "ps_moft"  # reg 16(3)


def test_international_tendering_above_5m(rules):
    req = requirements_for(rules, "works", 6_000_000)
    assert req.method == "international_competitive_tendering"
    assert req.min_tendering_period_days == 45
    assert req.tender_security["min_percent_of_tender_value"] == 2  # reg 54(2)
    assert "bank_guarantee" in req.performance_security["form"]


def test_declarations_not_securities_up_to_5m(rules):
    req = requirements_for(rules, "goods", 4_000_000)
    assert req.tender_security["form"] == "tender_securing_declaration"  # reg 54(3)
    assert req.performance_security["form"] == "performance_securing_declaration"


def test_exactly_5m_is_a_legal_gap(rules):
    # reg 50(2): national is "less than $5,000,000", international "exceeding $5,000,000"
    with pytest.raises(LegalGap) as exc:
        requirements_for(rules, "goods", 5_000_000)
    assert exc.value.issue == "LI-07"


def test_at_or_below_10k_is_not_prescribed(rules):
    with pytest.raises(LegalGap) as exc:
        requirements_for(rules, "goods", 10_000)
    assert exc.value.issue == "LI-05"


def test_consulting_services_use_qcbs_at_any_value(rules):
    req = requirements_for(rules, "consulting_services", 5_000_000)
    assert req.method == "consulting_firm_qcbs"
    assert req.award_authority == "central_tender_board"
    qcbs = rules["methods"]["consulting_firm_qcbs"]
    assert qcbs["quality_weight_percent"] == {"min": 70, "max": 80}
    assert qcbs["min_short_list_size"] == 5


def test_asset_disposal_bands(rules):
    assert band_for(rules, "asset_disposal", 50_000)["outcome"]["min_quotes"] == 3
    assert band_for(rules, "asset_disposal", 300_000)["outcome"]["approved_by"] == "ps_moft"
    assert band_for(rules, "asset_disposal", 500_001)["outcome"]["approved_by"] == "central_tender_board"


def test_fidic_required_for_works_above_2_5m(rules):
    assert band_for(rules, "standard_contract_form_works", 2_500_000)["outcome"] == "tpu_standard_documents"
    assert band_for(rules, "standard_contract_form_works", 2_500_001)["outcome"].startswith("fidic")


def test_rejects_bad_input(rules):
    with pytest.raises(ValueError):
        requirements_for(rules, "goods", -1)
    with pytest.raises(ValueError):
        requirements_for(rules, "furniture", 1_000)
