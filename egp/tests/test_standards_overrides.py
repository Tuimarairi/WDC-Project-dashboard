import json

import pytest
import yaml

import build_standards_overrides as bso
from localisation.rules import EGP_DIR

UPSTREAM_CUR = {"UAH": {"code": "UAH"}, "USD": {"code": "USD"}}
UPSTREAM_SCH = {"attributes": ["code"], "data": [{"code": "AU-ABN"}]}


def additions():
    return yaml.safe_load((EGP_DIR / "core" / "standards-additions.yaml").read_text())


def test_merge_adds_sbd_and_sb_schemes_and_keeps_upstream():
    cur, sch = bso.merge(UPSTREAM_CUR, UPSTREAM_SCH, additions())
    assert set(cur) == {"UAH", "USD", "SBD"}
    assert cur["SBD"]["num"] == "090"  # ISO 4217
    assert [s["code"] for s in sch["data"]] == ["AU-ABN", "SB-CHR", "SB-SIG"]


def test_merge_refuses_to_shadow_upstream_entries():
    with pytest.raises(ValueError):
        bso.merge({"SBD": {"code": "SBD"}}, UPSTREAM_SCH, additions())
    with pytest.raises(ValueError):
        bso.merge(UPSTREAM_CUR, {"attributes": [], "data": [{"code": "SB-SIG"}]}, additions())


def test_committed_overrides_contain_the_sig_additions():
    out = EGP_DIR / "core" / "standards-overrides"
    cur = json.loads((out / "tender_currency.json").read_text())
    sch = json.loads((out / "identifier_scheme.json").read_text())
    assert "SBD" in cur and "UAH" in cur
    codes = {s["code"] for s in sch["data"]}
    assert {"SB-SIG", "SB-CHR", "AU-ABN"} <= codes
