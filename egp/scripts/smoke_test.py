#!/usr/bin/env python3
"""Phase 1 smoke test: every service answers, and the core accepts a SIG plan in SBD.

Run after `docker compose up -d`, from the egp/ directory. Standard library only.
"""
import base64
import datetime as dt
import json
import sys
import urllib.error
import urllib.request
from pathlib import Path

EGP_DIR = Path(__file__).resolve().parent.parent
SBT = dt.timezone(dt.timedelta(hours=11))  # Pacific/Guadalcanal, no daylight saving

CHECKS = [
    ("core", "http://127.0.0.1:8000/api/2.5/health", '"ok"'),
    ("identity realm", "http://127.0.0.1:8080/realms/sig-egp/.well-known/openid-configuration", '"issuer"'),
    ("search", "http://127.0.0.1:9200/_cluster/health", '"status"'),
    ("reporting", "http://127.0.0.1:3001/api/health", '"ok"'),
    ("notifications", "http://127.0.0.1:5678/healthz", '"ok"'),
]

# The core accepts no Solomon Islands spelling of the country yet: it validates
# countryName against the Ukrainian name in its catalogue (Phase 2 fork change).
COUNTRY_STAND_IN = "Соломонові Острови"


def no_proxy_opener():
    return urllib.request.build_opener(urllib.request.ProxyHandler({}))


def get(url):
    with no_proxy_opener().open(url, timeout=15) as resp:
        return resp.status, resp.read().decode()


def check_storage():
    # Unsigned S3 request: a running S3 endpoint answers 403 AccessDenied.
    try:
        get("http://127.0.0.1:8333/")
        return False, "answered without authentication"
    except urllib.error.HTTPError as err:
        return err.code == 403, f"HTTP {err.code} for an unsigned request"


def sample_plan():
    now = dt.datetime.now(SBT)
    moft = {
        "identifier": {"scheme": "SB-SIG", "id": "MOFT", "legalName": "Ministry of Finance and Treasury"},
        "name": "Ministry of Finance and Treasury",
        "address": {"countryName": COUNTRY_STAND_IN, "region": "Honiara", "locality": "Honiara",
                    "streetAddress": "Mendana Avenue"},
        "kind": "general",
    }
    cpv = {"scheme": "ДК021", "id": "30213100-6", "description": "Portable computers"}
    return {"data": {
        "tender": {"procurementMethod": "open", "procurementMethodType": "belowThreshold",
                   "tenderPeriod": {"startDate": (now + dt.timedelta(days=30)).isoformat()}},
        "classification": cpv,
        "items": [{"description": "Laptop computers for TPU procurement officers", "classification": cpv,
                   "quantity": 20, "unit": {"code": "H87", "name": "piece"},
                   "deliveryDate": {"endDate": (now + dt.timedelta(days=90)).isoformat()}}],
        "procuringEntity": moft,
        "buyers": [dict(moft, contactPoint={"name": "Treasury Procurement Unit", "email": "tpu@example.invalid"})],
        "budget": {"id": "SIG-SMOKE-TEST", "description": "Phase 1 smoke test - not a real plan",
                   "amount": 250000, "currency": "SBD",
                   "period": {"startDate": f"{now.year + 1}-01-01T00:00:00+11:00",
                              "endDate": f"{now.year + 1}-12-31T23:59:59+11:00"},
                   # "state" requires a Ukrainian budget programme code (KPK); see the smoke-test report.
                   "breakdown": [{"title": "other", "description": "Government Budget (reg 5(a))",
                                  "value": {"amount": 250000, "currency": "SBD"}}]},
    }}


def create_plan(token):
    body = json.dumps(sample_plan(), ensure_ascii=False).encode()
    auth = base64.b64encode(f"{token}:".encode()).decode()
    req = urllib.request.Request("http://127.0.0.1:8000/api/2.5/plans", data=body, method="POST",
                                 headers={"Content-Type": "application/json", "Authorization": f"Basic {auth}"})
    try:
        with no_proxy_opener().open(req, timeout=30) as resp:
            return resp.status, json.loads(resp.read())
    except urllib.error.HTTPError as err:
        return err.code, json.loads(err.read() or b"{}")


def main():
    failures = 0
    for name, url, expect in CHECKS:
        try:
            status, body = get(url)
            ok = status == 200 and expect in body
            detail = f"HTTP {status}"
        except Exception as exc:  # report every service, then fail at the end
            ok, detail = False, str(exc)
        failures += not ok
        print(f"{'PASS' if ok else 'FAIL'}  {name:<15} {detail}")

    ok, detail = check_storage()
    failures += not ok
    print(f"{'PASS' if ok else 'FAIL'}  {'storage (S3)':<15} {detail}")

    env = dict(line.split("=", 1) for line in (EGP_DIR / ".env").read_text().splitlines()
               if "=" in line and not line.startswith("#"))
    status, resp = create_plan(env["CORE_PORTAL_TOKEN"])
    plan = resp.get("data", {})
    ok = status == 201 and plan.get("budget", {}).get("currency") == "SBD" \
        and plan.get("procuringEntity", {}).get("identifier", {}).get("scheme") == "SB-SIG"
    failures += not ok
    if ok:
        print(f"PASS  {'SBD plan':<15} HTTP 201, planID {plan['planID']}, "
              f"SBD {plan['budget']['amount']:,.0f}, created {plan['dateCreated']}")
    else:
        print(f"FAIL  {'SBD plan':<15} HTTP {status}: {json.dumps(resp.get('errors', resp), ensure_ascii=False)[:300]}")

    print(f"{failures} failure(s)")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
