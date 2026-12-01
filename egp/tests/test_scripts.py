import json
import shutil
import stat

import build_realm
import gen_secrets
from localisation.rules import EGP_DIR, load_rules

import yaml


def test_realm_grants_only_known_roles_and_covers_every_entity():
    rules = load_rules()
    entities = yaml.safe_load((EGP_DIR / "config" / "procuring-entities.yaml").read_text())
    realm = build_realm.build(rules, entities)
    role_names = {r["name"] for r in realm["roles"]["realm"]}

    def granted(groups):
        for g in groups:
            yield from g.get("realmRoles", [])
            yield from granted(g.get("subGroups", []))

    assert set(granted(realm["groups"])) <= role_names
    entity_groups = {g["name"] for g in realm["groups"][0]["subGroups"]}
    assert entity_groups == {e["id"] for e in entities["entities"]}


def test_committed_realm_file_is_current():
    assert build_realm.main(["--check"]) == 0


def test_gen_secrets_renders_everything_and_keeps_existing(tmp_path, capsys):
    (tmp_path / "core").mkdir()
    shutil.copy(EGP_DIR / "core" / "service.ini.template", tmp_path / "core")

    assert gen_secrets.main(["--dir", str(tmp_path)]) == 0
    service = (tmp_path / "secrets" / "core-service.ini").read_text()
    settings = [ln for ln in service.splitlines() if ln.strip() and not ln.lstrip().startswith("#")]
    assert "${" not in service
    assert not [ln for ln in settings if "prozorro.gov.ua" in ln]  # no Ukrainian services
    assert "%" not in (tmp_path / ".env").read_text()  # values land in ConfigParser files

    assert stat.S_IMODE((tmp_path / "secrets").stat().st_mode) == 0o700
    assert stat.S_IMODE((tmp_path / ".env").stat().st_mode) == 0o600
    assert stat.S_IMODE((tmp_path / "secrets" / "mongo-keyfile").stat().st_mode) == 0o600

    keyfile = (tmp_path / "secrets" / "mongo-keyfile").read_text().strip()
    assert 6 <= len(keyfile) <= 1024
    assert set(keyfile) <= set("ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/=")

    creds = json.loads((tmp_path / "secrets" / "storage-s3.json").read_text())
    assert creds["identities"][0]["credentials"][0]["secretKey"]

    first_env = (tmp_path / ".env").read_text()
    gen_secrets.main(["--dir", str(tmp_path)])
    assert (tmp_path / ".env").read_text() == first_env  # never silently rotates secrets
