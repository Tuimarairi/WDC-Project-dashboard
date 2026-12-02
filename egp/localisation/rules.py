"""Load the SIG procurement rules and answer "what applies to this procurement?"."""
from dataclasses import dataclass
from decimal import Decimal
from pathlib import Path

import yaml

EGP_DIR = Path(__file__).resolve().parent.parent
RULES_PATH = EGP_DIR / "config" / "procurement-rules.yaml"


class LegalGap(Exception):
    """The Regulations do not prescribe an answer for this case."""

    def __init__(self, band_set, value, issue, note=None):
        self.band_set = band_set
        self.value = value
        self.issue = issue
        msg = f"{band_set}: no rule for SBD {value} (see {issue})"
        super().__init__(msg + (f" - {note}" if note else ""))


def load_rules(path=RULES_PATH):
    return yaml.safe_load(Path(path).read_text())


def _above_min(value, bound):
    return value >= bound["value"] if bound["inclusive"] else value > bound["value"]


def _below_max(value, bound):
    if bound is None:
        return True
    return value <= bound["value"] if bound["inclusive"] else value < bound["value"]


def band_for(rules, band_set, value):
    """Return the band item in rules["bands"][band_set] that contains value."""
    value = Decimal(str(value))
    if value < 0:
        raise ValueError("value must not be negative")
    spec = rules["bands"][band_set]
    for item in spec["items"]:
        if _above_min(value, item["min"]) and _below_max(value, item["max"]):
            if item["outcome"] is None:
                raise LegalGap(band_set, value, item["issue"], item.get("note"))
            return item
    for gap in spec.get("known_gaps", []):
        if value == gap["at"]:
            raise LegalGap(band_set, value, gap["issue"])
    raise LookupError(f"{band_set}: SBD {value} matches no band (config error)")


@dataclass(frozen=True)
class Requirements:
    method: str
    award_authority: str
    award_prerequisites: tuple
    signatories: tuple
    countersignatory: str | None
    personal_countersignature: bool
    tender_security: dict
    performance_security: dict
    min_tendering_period_days: int | None
    sources: tuple


def requirements_for(rules, category, value):
    """Everything the Regulations require for a purchase of `category` worth `value` SBD."""
    if category not in {c["id"] for c in rules["categories"]}:
        raise ValueError(f"unknown category {category!r}")
    if category == "consulting_services":
        method_item = None
        method = "consulting_firm_qcbs"
    else:
        method_item = band_for(rules, "method_goods_works_non_consulting", value)
        method = method_item["outcome"]

    award = band_for(rules, "award_authority", value)
    signature = band_for(rules, "contract_signature", value)
    tender_sec = band_for(rules, "tender_security", value)
    perf_sec = band_for(rules, "performance_security", value)
    method_spec = rules["methods"][method]

    sources = tuple(
        s for s in (
            method_item["source"] if method_item else method_spec["source"],
            award["source"], signature["source"], tender_sec["source"], perf_sec["source"],
        )
    )
    return Requirements(
        method=method,
        award_authority=award["outcome"],
        award_prerequisites=tuple(p["id"] for p in award.get("prerequisites", [])),
        signatories=tuple(signature["outcome"]["signatories"]),
        countersignatory=signature["outcome"]["countersignatory"],
        personal_countersignature=signature["outcome"]["personal_signature_required"],
        tender_security=tender_sec["outcome"],
        performance_security=perf_sec["outcome"],
        min_tendering_period_days=method_spec.get("min_tendering_period_days"),
        sources=sources,
    )
