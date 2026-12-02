#!/usr/bin/env python3
"""Build the Keycloak realm export (identity/realm-sig-egp.json) from config.

Roles come from config/procurement-rules.yaml (each traced to a regulation);
groups come from config/procuring-entities.yaml. Ministry-scoped roles are granted
through membership of that ministry's sub-groups, so a token's "groups" claim tells
the portal which ministry a user acts for.
"""
import argparse
import json
import sys
from pathlib import Path

import yaml

EGP_DIR = Path(__file__).resolve().parent.parent
REALM = "sig-egp"

# Sub-groups created under every procuring entity, with the realm role each grants.
ENTITY_SUBGROUPS = {
    "procurement-officers": "procurement_officer",
    "accountable-officers": "accountable_officer",
    "ministerial-tender-board": "mtb_member",
    "ministerial-tender-board-chair": "mtb_chair",
    "ministerial-tender-board-secretary": "mtb_secretary",
}

# National bodies (MOFT-level or cross-government) and the role each grants.
NATIONAL_GROUPS = {
    "treasury-procurement-unit": "tpu_officer",
    "tpu-administrators": "tpu_admin",
    "accountant-general": "accountant_general",
    "ps-moft": "ps_moft",
    "moft-budget-unit": "moft_budget_unit",
    "central-tender-board": "ctb_member",
    "central-tender-board-chair": "ctb_chair",
    "central-tender-board-secretary": "ctb_secretary",
    "vendor-assessment-panel": "vendor_assessment_panel_member",
    "attorney-general-advisers": "attorney_general_adviser",
    "oversight": "oversight_read_only",
}


def load(path):
    return yaml.safe_load(Path(path).read_text())


def build(rules, entities):
    roles = rules["roles"]
    role_ids = {r["id"] for r in roles}
    for role in list(ENTITY_SUBGROUPS.values()) + list(NATIONAL_GROUPS.values()):
        if role not in role_ids:
            raise ValueError(f"group grants unknown role {role!r}")

    entity_groups = []
    for ent in entities["entities"]:
        entity_groups.append({
            "name": ent["id"],
            "attributes": {
                "entity_name": [ent["name"]],
                "entity_type": [ent["type"]],
                "enabled": [str(ent.get("enabled", True)).lower()],
            },
            "subGroups": [{"name": name, "realmRoles": [role]} for name, role in ENTITY_SUBGROUPS.items()],
        })

    return {
        "realm": REALM,
        "displayName": "Solomon Islands Government e-GP",
        "enabled": True,
        "sslRequired": "external",
        "registrationAllowed": False,
        "loginWithEmailAllowed": True,
        "duplicateEmailsAllowed": False,
        "resetPasswordAllowed": True,
        "bruteForceProtected": True,
        "passwordPolicy": "length(12) and notUsername(undefined) and notEmail(undefined)",
        "internationalizationEnabled": True,
        "supportedLocales": ["en"],
        "defaultLocale": "en",
        "roles": {
            "realm": [
                {"name": r["id"], "description": f"{r['scope']} scope; source: {r['source']}"}
                for r in roles
            ]
        },
        "groups": [
            {"name": "procuring-entities", "subGroups": entity_groups},
            {"name": "national", "subGroups": [{"name": n, "realmRoles": [r]} for n, r in NATIONAL_GROUPS.items()]},
            {"name": "tenderers", "realmRoles": ["tenderer"]},
        ],
        "clients": [
            {
                "clientId": "egp-portal",
                "name": "e-GP portal",
                "enabled": True,
                "publicClient": True,
                "standardFlowEnabled": True,
                "directAccessGrantsEnabled": False,
                "implicitFlowEnabled": False,
                "redirectUris": ["http://localhost:3000/*"],
                "webOrigins": ["http://localhost:3000"],
                "attributes": {"pkce.code.challenge.method": "S256"},
                "protocolMappers": [
                    {
                        "name": "groups",
                        "protocol": "openid-connect",
                        "protocolMapper": "oidc-group-membership-mapper",
                        "config": {
                            "claim.name": "groups",
                            "full.path": "true",
                            "id.token.claim": "true",
                            "access.token.claim": "true",
                            "userinfo.token.claim": "true",
                        },
                    }
                ],
            }
        ],
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rules", default=EGP_DIR / "config" / "procurement-rules.yaml")
    parser.add_argument("--entities", default=EGP_DIR / "config" / "procuring-entities.yaml")
    parser.add_argument("--out", default=EGP_DIR / "identity" / "realm-sig-egp.json")
    parser.add_argument("--check", action="store_true", help="fail if the committed realm file is out of date")
    args = parser.parse_args(argv)

    text = json.dumps(build(load(args.rules), load(args.entities)), indent=2) + "\n"
    out = Path(args.out)
    if args.check:
        if not out.exists() or out.read_text() != text:
            print(f"{out} is out of date; run scripts/build_realm.py", file=sys.stderr)
            return 1
        print(f"{out} is up to date")
        return 0
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(text)
    print(f"wrote {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
