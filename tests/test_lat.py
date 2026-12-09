"""Tests for lat.

Unit tests run anywhere. Integration tests drive the real ldapsearch/ldapmodify against
tests/mock_ldap.py and run wherever openldap-clients is installed (tools/rpm-check.sh runs them
against the installed RPM in a Rocky Linux 10 container).

LAT_BIN selects the lat under test (default: this checkout's bin/lat).
"""

import base64
import importlib.machinery
import importlib.util
import io
import json
import os
import shutil
import stat
import struct
import subprocess
import sys
import tempfile
import time
import unittest
import uuid
from contextlib import redirect_stderr, redirect_stdout
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
LAT_BIN = os.environ.get("LAT_BIN", os.path.join(ROOT, "bin", "lat"))
FIXTURE = os.path.join(HERE, "fixtures", "directory.json")
PASSWORD = "Mock pass: with spaces & $ymbols!"
BASE = "OU=Site,DC=example,DC=edu"
PEOPLE = "OU=People,DC=example,DC=edu"
URI = "ldaps://dc.example.edu"


def load_lat():
    loader = importlib.machinery.SourceFileLoader("lat_under_test", LAT_BIN)
    spec = importlib.util.spec_from_loader("lat_under_test", loader)
    module = importlib.util.module_from_spec(spec)
    loader.exec_module(module)
    return module


lat = load_lat()


def run_main(*argv):
    out, err = io.StringIO(), io.StringIO()
    with redirect_stdout(out), redirect_stderr(err):
        code = lat.main(list(argv))
    return code, out.getvalue(), err.getvalue()


class TempHome(unittest.TestCase):
    """Each test gets an empty HOME and no lat environment variables."""

    def setUp(self):
        self.home = tempfile.mkdtemp(prefix="lat-test-home-")
        env = {k: v for k, v in os.environ.items()
               if k not in ("LAT_CONFIG", "LAT_HOME", "LAT_PASSWORD", "UAAD_PASSWORD")}
        env["HOME"] = self.home
        self.env_patch = mock.patch.dict(os.environ, env, clear=True)
        self.env_patch.start()

    def tearDown(self):
        self.env_patch.stop()
        shutil.rmtree(self.home, ignore_errors=True)

    def write(self, rel, data, mode=0o600):
        path = os.path.join(self.home, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write(data if isinstance(data, str) else json.dumps(data))
        os.chmod(path, mode)
        return path


# ---- unit -------------------------------------------------------------------------------------


class FilterAndDn(unittest.TestCase):
    def test_escape_filter(self):
        self.assertEqual(lat.escape_filter("a*b(c)d\\e\0"), r"a\2ab\28c\29d\5ce\00")
        self.assertEqual(lat.escape_filter("lab-admins"), "lab-admins")

    def test_name_filter_escapes(self):
        self.assertEqual(lat.name_filter("group", "x)(cn=*", "cn"),
                         r"(&(objectClass=group)(|(cn=x\29\28cn=\2a)))")

    def test_split_dn_and_rdn(self):
        dn = r"CN=Doe\, Jane,OU=People,DC=example,DC=edu"
        self.assertEqual(lat.split_dn(dn), [r"CN=Doe\, Jane", "OU=People", "DC=example", "DC=edu"])
        self.assertEqual(lat.rdn_value(dn), "Doe, Jane")
        self.assertEqual(lat.rdn_value(r"CN=a\2Cb,DC=x"), "a,b")
        self.assertEqual(lat.rdn_value("cn=lower,dc=x"), "lower")

    def test_ldif_line(self):
        self.assertEqual(lat.ldif_line("member", "CN=a,DC=x"), "member: CN=a,DC=x")
        self.assertTrue(lat.ldif_line("member", "CN=Ñandú,DC=x").startswith("member:: "))
        self.assertTrue(lat.ldif_line("member", " leading").startswith("member:: "))


class Output(unittest.TestCase):
    def test_escape_dn_value(self):
        self.assertEqual(lat.escape_dn_value("Doe, Jane"), "Doe\\, Jane")
        self.assertEqual(lat.escape_dn_value("#a+b "), "\\#a\\+b\\ ")
        self.assertEqual(lat.rdn_value("OU=" + lat.escape_dn_value("A, B=c") + ",DC=x"), "A, B=c")

    def test_draw_tree(self):
        self.assertEqual(lat.draw_tree("r", [("a", [("a1", [])]), ("b", [])]),
                         ["r", "├── a", "│   └── a1", "└── b"])

    def test_ou_forest(self):
        dns = [f"CN=g1,OU=Groups,{BASE}", f"CN=g2,{BASE}", "CN=Domain Users,CN=Users,DC=example,DC=edu"]
        self.assertEqual(lat.ou_forest(dns, BASE), [
            ("example.edu", [("Users (CN)", [("Domain Users (G)", [])])]),
            ("Site (OU)", [("g2 (G)", []), ("Groups (OU)", [("g1 (G)", [])])])])
        self.assertEqual(lat.base_label("DC=example,DC=edu"), "example.edu")
        self.assertEqual((lat.base_name("DC=example,DC=edu"), lat.base_name(BASE)), ("example.edu", "Site"))
        self.assertEqual(lat.breadcrumb(f"CN=Doe\\, Jane,OU=Mid,{BASE}"), "example.edu > Site > Mid > Doe, Jane")
        self.assertEqual(lat.bases_tree([f"OU=Lab,OU=Mid,{BASE}", BASE], 0),
                         ["  example.edu", "  └── Site  [1]", "      └── Mid", "          └── Lab  [0]  (selected)"])

    def test_effective_members(self):
        node = ("g", "group", [("u1", "member", []), ("g2", "group", [("U1", "member", []), ("u2", "member", [])]),
                               ("g", "circular", [])])
        self.assertEqual(lat.effective_members(node), ["u1", "u2"])


class Ldif(unittest.TestCase):
    def test_parse(self):
        guid = uuid.UUID("12345678-1234-5678-9abc-def012345678")
        sid = bytes([1, 2]) + (5).to_bytes(6, "big") + struct.pack("<II", 21, 1105)
        text = "\n".join([
            "dn: CN=alice,DC=x",
            "objectClass: top",
            "objectClass: user",
            "cn: alice",
            "description:: " + base64.b64encode("Ünïcode".encode()).decode(),
            "objectGUID:: " + base64.b64encode(guid.bytes_le).decode(),
            "objectSid:: " + base64.b64encode(sid).decode(),
            "thumbnailPhoto:: " + base64.b64encode(b"\xff\xd8\xff").decode(),
            "",
            "dn:: " + base64.b64encode("CN=Ñ,DC=x".encode()).decode(),
            "member: CN=a,DC=x",
            "# comment",
            "",
        ])
        data = lat.parse_ldif(text)
        alice = data["CN=alice,DC=x"]
        self.assertEqual(alice["objectClass"], ["top", "user"])
        self.assertEqual(alice["cn"], "alice")
        self.assertEqual(alice["description"], "Ünïcode")
        self.assertEqual(alice["objectGUID"], str(guid))
        self.assertEqual(alice["objectSid"], "S-1-5-21-1105")
        self.assertEqual(alice["thumbnailPhoto"], base64.b64encode(b"\xff\xd8\xff").decode())
        self.assertEqual(data["CN=Ñ,DC=x"], {"member": "CN=a,DC=x"})

    def test_folded_lines(self):
        data = lat.parse_ldif("dn: CN=a,DC=x\ndescription: one\n  two\n")
        self.assertEqual(data["CN=a,DC=x"]["description"], "one two")

    def test_as_list(self):
        self.assertEqual(lat.as_list(None), [])
        self.assertEqual(lat.as_list("x"), ["x"])
        self.assertEqual(lat.as_list(["x", "y"]), ["x", "y"])


class Profiles(unittest.TestCase):
    CFG = {
        "READ_ONLY": {"bind_dn": "cn=ro", "credential_file": "/ro.pw", "group_base_ou": "OU=G",
                      "ldap_uri": "ldaps://ro"},
        "READ_WRITE": {"bind_dn": "rw@x"},
    }

    def test_read_only(self):
        p = lat.load_profile(self.CFG)
        self.assertEqual((p.bind_dn, p.credential_file, p.uri), ("cn=ro", "/ro.pw", "ldaps://ro"))
        self.assertIsNone(p.user_base)  # no built-in site defaults
        self.assertIsNone(p.computer_base)  # computer then uses the selected base
        # Before 0.2.0, group_base_ou is the only base: the default and the AD base.
        self.assertEqual((p.bases, p.default_base, p.ad_base), (["OU=G"], "OU=G", "OU=G"))
        self.assertEqual((p.nettimeout, p.page_size), (10, 500))

    def test_read_write_never_borrows_ro_credentials(self):
        p = lat.load_profile(self.CFG, rw=True)
        self.assertEqual(p.bind_dn, "rw@x")
        self.assertIsNone(p.credential_file)
        self.assertEqual(p.uri, "ldaps://ro")  # server settings do fall back
        self.assertEqual(p.default_base, "OU=G")

    def test_flat_legacy_format(self):
        p = lat.load_profile({"ldap_uri": URI, "bind_dn": "cn=flat", "group_base_ou": "OU=G", "rw_bind_dn": "rw"})
        self.assertEqual(p.bind_dn, "cn=flat")
        self.assertEqual(lat.load_profile({"ldap_uri": URI, "bind_dn": "cn=flat", "rw_bind_dn": "rw"}, rw=True).bind_dn, "rw")

    def test_base_ous(self):
        cfg = {"READ_ONLY": {"ldap_uri": URI, "bind_dn": "cn=ro", "group_base_ou": "OU=Old,DC=x",
                             "ad_base_ou": "DC=example,DC=edu", "base_ous": [BASE, " ", PEOPLE]}}
        p = lat.load_profile(cfg)
        # base_ous wins over group_base_ou; blank entries are dropped.
        self.assertEqual((p.bases, p.default_base, p.ad_base), ([BASE, PEOPLE], BASE, "DC=example,DC=edu"))
        self.assertEqual(lat.load_profile({"READ_ONLY": dict(cfg["READ_ONLY"], base_ous=BASE)}).bases,
                         [BASE])
        with self.assertRaises(lat.LatError):
            lat.load_profile({"READ_ONLY": dict(cfg["READ_ONLY"], base_ous={"a": 1})})

    def test_ad_config_layout(self):
        cfg = {"AD_CONFIG": {"ldap_uri": URI, "ad_base_ou": "DC=example,DC=edu", "user_base_ou": PEOPLE,
                             "base_ous": [BASE], "nettimeout": 7},
               "READ_ONLY": {"bind_dn": "cn=ro", "credential_file": "/ro.pw"},
               "READ_WRITE": {"bind_dn": "rw@x", "ldap_uri": "ldaps://rw.example.edu"}}
        ro, rw = lat.load_profile(cfg), lat.load_profile(cfg, rw=True)
        self.assertEqual((ro.uri, ro.user_base, ro.ad_base, ro.bases, ro.nettimeout),
                         (URI, PEOPLE, "DC=example,DC=edu", [BASE], 7))
        # A profile's own ldap_uri overrides AD_CONFIG's; credentials never cross over.
        self.assertEqual((rw.uri, rw.bases, rw.credential_file), ("ldaps://rw.example.edu", [BASE], None))
        self.assertFalse(lat.is_old_layout(cfg))
        self.assertTrue(lat.is_old_layout(self.CFG))
        with self.assertRaises(lat.LatError):
            lat.load_profile(dict(cfg, AD_CONFIG=["x"]))

    def test_new_layout(self):
        old = {"READ_ONLY": {"ldap_uri": URI, "bind_dn": "cn=ro", "credential_file": "/ro.pw",
                             "group_base_ou": BASE, "user_base_ou": PEOPLE, "computer_base_ou": "",
                             "nettimeout": 10, "page_size": 500},
               "READ_WRITE": {"ldap_uri": "ldaps://rw", "bind_dn": "rw@x", "credential_file": "",
                              "group_base_ou": BASE, "user_base_ou": PEOPLE, "site_note": "kept"}}
        new = lat.new_layout(old)
        self.assertEqual(list(new), ["AD_CONFIG", "READ_ONLY", "READ_WRITE", "OUTPUT"])
        self.assertEqual(new["AD_CONFIG"], {"ldap_uri": URI, "ad_base_ou": BASE, "user_base_ou": PEOPLE,
                                            "base_ous": [BASE], "nettimeout": 10, "page_size": 500})
        self.assertEqual(new["READ_ONLY"], {"bind_dn": "cn=ro", "credential_file": "/ro.pw"})
        self.assertEqual(new["READ_WRITE"], {"bind_dn": "rw@x", "credential_file": "",
                                             "ldap_uri": "ldaps://rw", "site_note": "kept"})
        self.assertEqual(new["OUTPUT"], lat.OUTPUT_DEFAULTS)
        # Every profile resolves to the same settings as before.
        for rw in (False, True):
            a, b = lat.load_profile(old, rw=rw), lat.load_profile(new, rw=rw)
            self.assertEqual(vars(a), vars(b))
        self.assertEqual(lat.new_layout(new), new)
        flat = lat.new_layout({"ldap_uri": URI, "bind_dn": "cn=flat", "rw_bind_dn": "rw"})
        self.assertEqual((flat["AD_CONFIG"]["ldap_uri"], flat["READ_WRITE"]["bind_dn"]), (URI, "rw"))

    def test_missing_bind_dn(self):
        with self.assertRaises(lat.LatError):
            lat.load_profile({"READ_ONLY": {}})
        with self.assertRaises(lat.LatError):
            lat.load_profile({"READ_ONLY": {"ldap_uri": URI, "bind_dn": "x"}}, rw=True)

    def test_missing_uri(self):
        with self.assertRaises(lat.LatError) as cm:
            lat.load_profile({"READ_ONLY": {"bind_dn": "x"}})
        self.assertIn("ldap_uri", str(cm.exception))

    def test_bad_number(self):
        with self.assertRaises(lat.LatError):
            lat.load_profile({"READ_ONLY": {"ldap_uri": URI, "bind_dn": "x", "nettimeout": "soon"}})


class Passwords(unittest.TestCase):
    def test_argv_never_holds_the_password(self):
        ldap = lat.Ldap(lat.load_profile({"READ_ONLY": {"ldap_uri": URI, "bind_dn": "cn=ro"}}))
        argv = ldap.search_argv("DC=x", "sub", "(cn=a)", ["mail"], page=True)
        self.assertIn(lat.PASSWORD_SLOT, argv)
        self.assertEqual(argv[argv.index(lat.PASSWORD_SLOT) - 1], "-y")
        self.assertIn("pr=500/noprompt", argv)

    def test_display_forms(self):
        argv_profile = {"READ_ONLY": {"ldap_uri": URI, "bind_dn": "cn=ro", "credential_file": "/etc/pw file"}}
        ldap = lat.Ldap(lat.load_profile(argv_profile))
        shown = ldap.display(ldap.search_argv("DC=x", "sub", "(cn=a)"))
        self.assertIn("-y <(tr -d '\\r\\n' < '/etc/pw file')", shown)
        ldap = lat.Ldap(lat.load_profile({"READ_ONLY": {"ldap_uri": URI, "bind_dn": "cn=ro"}}))
        with mock.patch.dict(os.environ, {"LAT_PASSWORD": "s3cret"}):
            shown = ldap.display(ldap.search_argv("DC=x", "sub", "(cn=a)"))
        self.assertIn('-y <(printf %s "$LAT_PASSWORD")', shown)
        self.assertNotIn("s3cret", shown)
        with mock.patch.dict(os.environ, {}, clear=True):
            self.assertIn(" -W ", ldap.display(ldap.search_argv("DC=x", "sub", "(cn=a)")))

    def test_same_account_is_asked_once(self):
        lat._PASSWORDS.clear()
        cfg = {"READ_ONLY": {"ldap_uri": URI, "bind_dn": "me-admin@x"}, "READ_WRITE": {"bind_dn": "ME-admin@x"}}
        with mock.patch.object(lat, "read_password", return_value="pw") as rp:
            self.assertEqual(lat.Ldap(lat.load_profile(cfg)).password(), "pw")
            self.assertEqual(lat.Ldap(lat.load_profile(cfg, rw=True)).password(), "pw")
        self.assertEqual(rp.call_count, 1)
        lat._PASSWORDS.clear()

    def test_credential_file_strips_newlines(self):
        with tempfile.NamedTemporaryFile("w", delete=False) as f:
            f.write("pw\r\n")
        try:
            profile = lat.load_profile({"READ_ONLY": {"ldap_uri": URI, "bind_dn": "x", "credential_file": f.name}})
            self.assertEqual(lat.read_password(profile), "pw")
        finally:
            os.unlink(f.name)

    def test_unreadable_credential_file(self):
        profile = lat.load_profile({"READ_ONLY": {"ldap_uri": URI, "bind_dn": "x", "credential_file": "/nonexistent/pw"}})
        with self.assertRaises(lat.LatError):
            lat.read_password(profile)


class Config(TempHome):
    def test_app_home(self):
        self.assertEqual(lat.app_home(), os.path.join(self.home, ".rcs", "lat"))
        self.assertEqual(lat.default_config_path(),
                         os.path.join(self.home, ".rcs", "lat", "conf", "config.json"))
        self.assertEqual(lat.changes_log_path(),
                         os.path.join(self.home, ".rcs", "lat", "logs", "changes.log"))
        with mock.patch.dict(os.environ, {"LAT_HOME": "~/elsewhere"}):
            self.assertEqual(lat.default_config_path(),
                             os.path.join(self.home, "elsewhere", "conf", "config.json"))

    def test_precedence(self):
        default = self.write(".rcs/lat/conf/config.json", {})
        legacy_010 = self.write(".rcs/lat/config.json", {})
        legacy = self.write(".rcs/rcs-ua-ad-tools/config.json", {})
        explicit = self.write("elsewhere.json", {})
        self.assertEqual(lat.resolve_config(explicit), explicit)
        with mock.patch.dict(os.environ, {"LAT_CONFIG": explicit}):
            self.assertEqual(lat.resolve_config(), explicit)
        self.assertEqual(lat.resolve_config(), default)
        os.unlink(default)
        err = io.StringIO()
        with redirect_stderr(err):
            self.assertEqual(lat.resolve_config(), legacy_010)
        self.assertIn("lat init --migrate", err.getvalue())
        os.unlink(legacy_010)
        with redirect_stderr(io.StringIO()):
            self.assertEqual(lat.resolve_config(), legacy)

    def test_missing(self):
        with mock.patch.object(lat.os, "geteuid", return_value=1000), \
                self.assertRaises(lat.LatError) as cm:
            lat.resolve_config()
        self.assertIn("Run 'lat init'", str(cm.exception))
        with self.assertRaises(lat.LatError):
            lat.resolve_config(os.path.join(self.home, "nope.json"))

    def test_missing_as_root(self):
        # lat init refuses root, so root is pointed at its own user, -c or $LAT_CONFIG instead.
        with mock.patch.object(lat.os, "geteuid", return_value=0), \
                self.assertRaises(lat.LatError) as cm:
            lat.resolve_config()
        message = str(cm.exception)
        self.assertNotIn("Run 'lat init'", message)
        for hint in ("your own user", "-c FILE", "$LAT_CONFIG"):
            self.assertIn(hint, message)


class FakeTty(io.StringIO):
    def isatty(self):
        return True


@unittest.skipIf(os.geteuid() == 0, "lat init refuses root")
class Init(TempHome):
    SETTINGS = ("--uri", URI, "--user-base", "DC=example,DC=edu", "--bind-dn", "jdoe-admin@example.edu")

    def setUp(self):
        super().setUp()
        self.stdin = mock.patch("sys.stdin", io.StringIO(""))  # not a terminal: no questions
        self.stdin.start()

    def tearDown(self):
        self.stdin.stop()
        super().tearDown()

    def config(self):
        with open(lat.default_config_path(), encoding="utf-8") as f:
            return json.load(f)

    def test_account_forms(self):
        cfg = {"READ_WRITE": {"bind_dn": "USERNAME-admin@example.edu"}}
        self.assertEqual(lat.set_account(cfg, "READ_WRITE", "jdoe-admin"), "jdoe-admin@example.edu")
        cfg = {"READ_WRITE": {"bind_dn": "CN=USERNAME-admin,OU=Admins,DC=x"}}
        self.assertEqual(lat.set_account(cfg, "READ_WRITE", "jdoe-admin"), "CN=jdoe-admin,OU=Admins,DC=x")
        self.assertEqual(lat.set_account({}, "READ_WRITE", "jdoe-admin"), "jdoe-admin")
        self.assertEqual(lat.bind_account("CN=USERNAME-admin,OU=x"), "USERNAME-admin")
        self.assertEqual(lat.bind_account("USERNAME-admin@example.edu"), "USERNAME-admin")
        site = {"READ_ONLY": {"bind_dn": "cn=svc-read,ou=x"},
                "READ_WRITE": {"bind_dn": "USERNAME-admin@example.edu"}}
        self.assertEqual(lat.placeholder_sections(site), ["READ_WRITE"])

    def test_template_has_no_site_settings(self):
        tpl = lat.template_path()
        self.assertIsNotNone(tpl)
        with open(tpl, encoding="utf-8") as f:
            text = f.read()
        cfg = json.loads(text)
        self.assertEqual(list(cfg), ["AD_CONFIG", "READ_ONLY", "READ_WRITE", "OUTPUT"])
        for section in ("READ_ONLY", "READ_WRITE"):
            self.assertEqual(cfg[section], {"bind_dn": "", "credential_file": ""}, section)
        for key in ("ldap_uri", "user_base_ou", "ad_base_ou"):
            self.assertEqual(cfg["AD_CONFIG"][key], "", key)
        self.assertEqual(cfg["AD_CONFIG"]["base_ous"], [])
        self.assertEqual(cfg["OUTPUT"], lat.OUTPUT_DEFAULTS)
        self.assertFalse(lat.is_old_layout(cfg))
        for word in ("alaska", "uaf", "dc=", "ldaps://", "@"):
            self.assertNotIn(word, text.lower())

    def test_settings_are_required_without_a_terminal(self):
        code, _, err = run_main("init")
        self.assertEqual(code, 1)
        for flag in ("--uri", "--ad-base", "--base", "--bind-dn"):
            self.assertIn(flag, err)
        self.assertFalse(os.path.exists(lat.default_config_path()))
        code, _, err = run_main("init", "--uri", "dc.example.edu", *self.SETTINGS[2:])
        self.assertEqual(code, 1)
        self.assertIn("ldaps://", err)

    def test_init_writes_private_config(self):
        code, out, err = run_main("init", *self.SETTINGS)
        self.assertEqual(code, 0, err)
        home = lat.app_home()
        path = lat.default_config_path()
        self.assertEqual(stat.S_IMODE(os.stat(path).st_mode), 0o600)
        for d in ("", "conf", "logs"):
            self.assertEqual(stat.S_IMODE(os.stat(os.path.join(home, d)).st_mode), 0o700, d)
        cfg = self.config()
        for section in ("READ_ONLY", "READ_WRITE"):
            self.assertEqual(cfg[section]["bind_dn"], "jdoe-admin@example.edu")
            self.assertEqual(cfg[section]["credential_file"], "")
        self.assertEqual(cfg["AD_CONFIG"]["ldap_uri"], URI)
        # The AD base defaults to the user base, the default base to the AD base.
        self.assertEqual(cfg["AD_CONFIG"]["ad_base_ou"], "DC=example,DC=edu")
        self.assertEqual(cfg["AD_CONFIG"]["base_ous"], ["DC=example,DC=edu"])
        rw = lat.load_profile(cfg, rw=True)
        self.assertEqual((rw.uri, rw.default_base, rw.ad_base), (URI, "DC=example,DC=edu", "DC=example,DC=edu"))
        # The profiles hold only their accounts; the shared settings are in AD_CONFIG once.
        self.assertEqual(cfg["READ_WRITE"], cfg["READ_ONLY"])
        self.assertEqual(set(cfg["READ_ONLY"]), {"bind_dn", "credential_file"})
        self.assertFalse(os.path.exists(lat.secret_path()))
        self.assertIn('eval "$(lat auth)"', out)
        # A second run keeps the file; --force replaces it.
        code, out, _ = run_main("init", "--bind-dn", "other@example.edu")
        self.assertIn("already exists", out)
        self.assertEqual(self.config()["READ_WRITE"]["bind_dn"], "jdoe-admin@example.edu")
        code, _, err = run_main("init", "--force", *self.SETTINGS[:4], "--bind-dn", "other@example.edu",
                                "--group-base", BASE)
        self.assertEqual(code, 0, err)
        self.assertEqual(self.config()["READ_WRITE"]["bind_dn"], "other@example.edu")
        self.assertEqual(self.config()["AD_CONFIG"]["base_ous"], [BASE])
        # --group-base is the old name of --base; --ad-base sets ad_base_ou.
        code, _, err = run_main("init", "--force", *self.SETTINGS, "--ad-base", BASE, "--base", PEOPLE)
        self.assertEqual(code, 0, err)
        self.assertEqual((self.config()["AD_CONFIG"]["ad_base_ou"], self.config()["AD_CONFIG"]["base_ous"]),
                         (BASE, [PEOPLE]))
        # --base repeats: the first is base_ous[0]; in a new config --ad-base alone fills
        # user_base_ou too.
        os.remove(path)
        code, _, err = run_main("init", "--uri", URI, "--ad-base", BASE, "--bind-dn",
                                "jdoe-admin@example.edu", "--base", PEOPLE, "--base", BASE)
        self.assertEqual(code, 0, err)
        ad = self.config()["AD_CONFIG"]
        self.assertEqual((ad["user_base_ou"], ad["base_ous"]), (BASE, [PEOPLE, BASE]))

    def test_force_keeps_previous_settings(self):
        code, _, err = run_main("init", *self.SETTINGS, "--ad-base", BASE, "--base", BASE,
                                "--base", PEOPLE)
        self.assertEqual(code, 0, err)
        cfg = self.config()
        cfg["OUTPUT"]["bases"] = "json"  # as 0.2.0-0.2.2 wrote it
        lat.write_private_json(lat.default_config_path(), cfg)
        # Without a terminal, --force with no options keeps every setting; OUTPUT is reset.
        code, out, err = run_main("init", "--force")
        self.assertEqual(code, 0, err)
        new = self.config()
        self.assertEqual(new["AD_CONFIG"], cfg["AD_CONFIG"])
        self.assertEqual(new["READ_ONLY"]["bind_dn"], "jdoe-admin@example.edu")
        self.assertEqual(new["OUTPUT"], lat.OUTPUT_DEFAULTS)
        self.assertIn("with your previous settings", out)
        self.assertIn("OUTPUT.bases: json -> text", out)
        # On a terminal the previous values are the defaults: Enter keeps each one, and the
        # saved password is the default choice.
        with mock.patch("sys.stdin", io.StringIO("pw\n")):
            code, _, err = run_main("init", "--force", "--password-file")
        self.assertEqual(code, 0, err)
        prompts = []
        def enter(prompt=""):
            prompts.append(prompt)
            return ""
        with mock.patch("sys.stdin", FakeTty()), mock.patch("builtins.input", enter), \
                mock.patch.object(lat.getpass, "getpass", side_effect=["pw2", "pw2"]):
            code, out, err = run_main("init", "--force")
        self.assertEqual(code, 0, err)
        self.assertEqual(self.config()["AD_CONFIG"], cfg["AD_CONFIG"])
        self.assertIn(f"[{URI}]", prompts[0])
        self.assertIn(f"[{BASE}]", prompts[1])
        self.assertIn("[DC=example,DC=edu]", prompts[2])
        self.assertTrue(any("Choose 1 or 2 [2]" in p for p in prompts), prompts)
        self.assertEqual(lat.read_password(lat.load_profile(self.config(), rw=True)), "pw2")

    def test_password_file(self):
        with mock.patch("sys.stdin", io.StringIO("pa ss$word\n")):
            code, out, err = run_main("init", *self.SETTINGS, "--password-file")
        self.assertEqual(code, 0, err)
        secret = lat.secret_path()
        self.assertEqual(secret, os.path.join(lat.app_home(), "conf", "secret.pass"))
        self.assertEqual(stat.S_IMODE(os.stat(secret).st_mode), 0o600)
        cfg = self.config()
        for rw in (False, True):
            profile = lat.load_profile(cfg, rw=rw)
            self.assertEqual(profile.credential_file, secret)
            self.assertEqual(lat.read_password(profile), "pa ss$word")
        self.assertNotIn("pa ss$word", out + err)
        # No password on standard input: an error, and nothing written.
        code, _, err = run_main("init", "--force", *self.SETTINGS, "--password-file")
        self.assertEqual(code, 1)
        self.assertIn("standard input", err)
        # Switching to prompting leaves the old file and says so.
        code, out, err = run_main("init", "--force", *self.SETTINGS, "--prompt-password")
        self.assertEqual(code, 0, err)
        self.assertEqual(self.config()["READ_ONLY"]["credential_file"], "")
        self.assertIn("no longer used", out)

    def test_interactive(self):
        # ad_base_ou first; Enter keeps it as user_base_ou; then base_ous[0] and one more.
        answers = iter([URI, "DC=example,DC=edu", "", BASE, PEOPLE, BASE.lower(), "",
                        "jdoe-admin@example.edu", "3", "2"])
        with mock.patch("sys.stdin", FakeTty()), \
                mock.patch("builtins.input", lambda prompt="": next(answers)), \
                mock.patch.object(lat.getpass, "getpass", side_effect=["s3cret", "typo", "s3cret", "s3cret"]):
            code, out, err = run_main("init")
        self.assertEqual(code, 0, err)
        self.assertIn("don't match", err)
        cfg = self.config()
        self.assertEqual(cfg["AD_CONFIG"]["user_base_ou"], "DC=example,DC=edu")  # Enter: default
        self.assertEqual(cfg["AD_CONFIG"]["base_ous"], [BASE, PEOPLE])
        self.assertIn("Already in base_ous", err)
        self.assertEqual(cfg["READ_WRITE"]["bind_dn"], "jdoe-admin@example.edu")
        self.assertEqual(lat.read_password(lat.load_profile(cfg, rw=True)), "s3cret")

    def test_migrate(self):
        code, _, err = run_main("init", "--migrate")
        self.assertEqual(code, 1)
        self.assertIn("no legacy config", err)
        old = {"READ_ONLY": {"ldap_uri": URI, "bind_dn": "cn=old"}, "READ_WRITE": {"bind_dn": "me-admin@x"}}
        legacy = self.write(".rcs/rcs-ua-ad-tools/config.json", old, mode=0o644)
        code, out, err = run_main("init", "--migrate")
        self.assertEqual(code, 0, err)
        path = lat.default_config_path()
        self.assertEqual(self.config(), lat.new_layout(old))  # in the 0.2.0 layout
        self.assertEqual(stat.S_IMODE(os.stat(path).st_mode), 0o600)
        self.assertTrue(os.path.exists(legacy))  # left in place
        self.assertEqual(lat.resolve_config(), path)

    def test_upgrade(self):
        old = {"READ_ONLY": {"ldap_uri": URI, "bind_dn": "cn=ro", "group_base_ou": BASE,
                             "user_base_ou": "DC=example,DC=edu"},
               "READ_WRITE": {"ldap_uri": URI, "bind_dn": "rw@x", "group_base_ou": BASE}}
        path = self.write(".rcs/lat/conf/config.json", old)
        code, out, err = run_main("init", "--upgrade")
        self.assertEqual(code, 0, err)
        self.assertEqual(self.config(), lat.new_layout(old))
        self.assertEqual(self.config()["AD_CONFIG"]["base_ous"], [BASE])
        with open(path + ".bak", encoding="utf-8") as f:
            self.assertEqual(json.load(f), old)
        self.assertEqual(stat.S_IMODE(os.stat(path + ".bak").st_mode), 0o600)
        code, out, _ = run_main("init", "--upgrade")
        self.assertIn("nothing to do", out)
        code, _, err = run_main("init", "--upgrade", "--migrate")
        self.assertEqual(code, 1)

    def test_site_template_keeps_service_account(self):
        site = self.write("site.json", {
            "READ_ONLY": {"ldap_uri": URI, "bind_dn": "cn=svc-read,ou=x", "credential_file": "/etc/site/pw",
                          "user_base_ou": "DC=example,DC=edu", "group_base_ou": BASE},
            "READ_WRITE": {"ldap_uri": URI, "bind_dn": "USERNAME-admin@example.edu", "group_base_ou": BASE}})
        with mock.patch("sys.stdin", io.StringIO("adminpw\n")):
            code, out, err = run_main("init", "--template", site, "--admin-user", "jdoe-admin",
                                      "--password-file")
        self.assertEqual(code, 0, err)
        cfg = self.config()
        self.assertEqual(cfg["READ_ONLY"]["bind_dn"], "cn=svc-read,ou=x")
        self.assertEqual(cfg["READ_ONLY"]["credential_file"], "/etc/site/pw")
        self.assertEqual(cfg["READ_WRITE"]["bind_dn"], "jdoe-admin@example.edu")
        self.assertEqual(cfg["READ_WRITE"]["credential_file"], lat.secret_path())
        # An old-layout site template is converted: its group_base_ou becomes base_ous[0].
        self.assertEqual(cfg["AD_CONFIG"]["user_base_ou"], "DC=example,DC=edu")
        self.assertEqual(cfg["AD_CONFIG"]["base_ous"], [BASE])
        self.assertEqual(lat.load_profile(cfg, rw=True).user_base, "DC=example,DC=edu")
        # A new server is set once, for both profiles.
        code, _, err = run_main("init", "--force", "--template", site, "--uri", "ldaps://new.example.edu")
        self.assertEqual(code, 0, err)
        self.assertEqual(lat.load_profile(self.config(), rw=True).uri, "ldaps://new.example.edu")
        code, _, err = run_main("init", "--force", "--template", os.path.join(self.home, "nope"))
        self.assertEqual(code, 1)
        self.assertIn("template not found", err)


class Cli(TempHome):
    def test_help_for_every_command(self):
        for cmd in ([], ["init"], ["auth"], ["config"], ["user"], ["group"], ["computer"], ["ou"], ["tree"]):
            with self.assertRaises(SystemExit) as cm, redirect_stdout(io.StringIO()):
                lat.main(cmd + ["--help"])
            self.assertEqual(cm.exception.code, 0, cmd)

    def test_version(self):
        out = subprocess.run([LAT_BIN, "--version"], capture_output=True, text=True, check=True).stdout
        self.assertRegex(out, r"^lat \d+\.\d+\.\d+")

    def test_options_after_the_command(self):
        cfg = self.write("c.json", {"READ_ONLY": {"ldap_uri": URI, "bind_dn": "cn=ro", "group_base_ou": BASE,
                                    "user_base_ou": "DC=example,DC=edu"}})
        before = run_main("-c", cfg, "-s", "group", "lat-admins")
        after = run_main("group", "lat-admins", "-c", cfg, "-s")
        self.assertEqual(before[0], 0, before[2])
        self.assertEqual(before[1], after[1])
        self.assertIn("ldapsearch", before[1])

    def test_show_command_needs_no_password(self):
        cfg = self.write("c.json", {"READ_ONLY": {"ldap_uri": URI, "bind_dn": "cn=ro", "group_base_ou": BASE,
                                    "user_base_ou": "DC=example,DC=edu"}})
        for argv in (["user", "x*"], ["group"], ["computer"], ["ou"], ["tree", "--ous-only"]):
            code, out, err = run_main("-c", cfg, "-s", *argv)
            self.assertEqual(code, 0, (argv, err))
            self.assertIn("ldapsearch", out)
        _, out, _ = run_main("-c", cfg, "-s", "user", "x*")
        self.assertIn(r"x\2a", out)

    def test_config_command_shows_no_password(self):
        pw = self.write("pw", "hunter2\n")
        cfg = self.write("c.json", {"READ_ONLY": {"ldap_uri": URI, "bind_dn": "cn=ro", "credential_file": pw},
                                    "READ_WRITE": {"bind_dn": "rw@x"}})
        code, out, _ = run_main("-c", cfg, "config")
        self.assertEqual(code, 0)
        self.assertNotIn("hunter2", out)
        data = json.loads(out)
        self.assertTrue(data["READ_ONLY"]["credential_file_readable"])
        self.assertEqual(data["READ_WRITE"]["password_source"], "prompt")
        self.assertEqual(data["AD_CONFIG"]["ldap_uri"], URI)
        self.assertNotIn("ldap_uri", data["READ_WRITE"])  # the same server: shown once
        self.assertEqual(data["OUTPUT"]["tree"], "tree")
        code, _, err = run_main("-c", cfg, "config")
        self.assertIn("lat init --upgrade", err)  # an old layout is pointed out

    def test_output_defaults_from_config(self):
        cfg = {"AD_CONFIG": {"ldap_uri": URI, "base_ous": [BASE, PEOPLE]},
               "READ_ONLY": {"bind_dn": "cn=ro"}, "OUTPUT": {"bases": "text", "tree": "json"}}
        path = self.write("c.json", cfg)
        code, out, err = run_main("-c", path, "bases")
        self.assertEqual(code, 0, err)
        self.assertIn("  - [0] Site  (selected)\n  - [1] People\n", out)
        self.assertNotIn(BASE, out.split("selected:")[0])  # names only; -d adds the DNs
        _, dn_out, _ = run_main("-c", path, "bases", "-d")
        self.assertIn(f"  - [1] People\n        {PEOPLE}\n", dn_out)
        self.assertIn("selected: [0] Site, from base_ous[0]", out)
        # The list is the default for bases without OUTPUT too.
        del cfg["OUTPUT"]
        code, default_out, _ = run_main("-c", self.write("d.json", cfg), "bases")
        self.assertEqual(default_out, out)
        code, out, _ = run_main("-c", path, "bases", "-j", "-b", "1")
        self.assertEqual(json.loads(out)["selected"], {"index": 1, "base": PEOPLE, "from": "-b"})
        with mock.patch.dict(os.environ, {"LAT_BASE": "1"}):
            code, out, _ = run_main("-c", path, "bases", "-j")
            self.assertEqual(json.loads(out)["selected"]["from"], "$LAT_BASE")
            _, out, _ = run_main("-c", path, "-s", "tree")
            self.assertIn(f"-b {PEOPLE}", out.replace("'", ""))
            _, out, _ = run_main("-c", path, "-s", "tree", "-b", "0")  # -b wins
            self.assertIn(f"-b {BASE}", out.replace("'", ""))
        with mock.patch.dict(os.environ, {"LAT_BASE": "7"}):
            code, _, err = run_main("-c", path, "-s", "group")
            self.assertEqual(code, 1)
            self.assertIn("$LAT_BASE 7: base_ous has 2 entries", err)
        bad = self.write("bad.json", dict(cfg, OUTPUT={"tree": "yaml"}))
        code, _, err = run_main("-c", bad, "tree")
        self.assertEqual(code, 1)
        self.assertIn("OUTPUT.tree", err)

    def test_output_options(self):
        cfg = self.write("c.json", {"READ_ONLY": {"ldap_uri": URI, "bind_dn": "cn=ro", "group_base_ou": BASE,
                                    "user_base_ou": "DC=example,DC=edu"}})
        parser = lat.build_parser()
        for argv, output in ((["-t", "tree"], "text"), (["tree", "-j"], "json"), (["user", "x", "-o", "text"], "text"),
                             (["-j", "group", "-t"], "text"), (["group", "-T"], "tree"), (["ou", "--ldif"], "ldif"),
                             (["--csv", "bases"], "csv")):
            self.assertEqual(parser.parse_args(argv).output, output, argv)
        self.assertTrue(parser.parse_args(["group", "g", "-d"]).dn)
        # init keeps -t for --template.
        self.assertEqual(parser.parse_args(["init", "-t", "f.json"]).template, "f.json")
        code, _, err = run_main("-c", cfg, "group", "g", "-f", "-e")
        self.assertEqual(code, 1)
        self.assertIn("not both", err)
        code, _, err = run_main("-c", cfg, "user", "x", "-g", "mail")
        self.assertEqual(code, 1)
        self.assertIn("--groups", err)
        code, _, err = run_main("-c", cfg, "-s", "tree", "-b", "1")
        self.assertEqual(code, 1)
        self.assertIn("base_ous has 1 entry", err)
        code, out, err = run_main("-c", cfg, "-s", "tree", "-b", "0", "Lab/Groups")
        self.assertEqual(code, 0, err)
        self.assertIn("(ou=Lab)", out)
        self.assertIn("then OU=Groups below it", out)

    def test_words_after_options(self):
        # Older argparse (Python < 3.12.4) leaves these over; lat puts them back.
        ns = lambda **kw: lat.argparse.Namespace(**kw)
        a = ns(command="user", name="jdoe", attrs=[])
        self.assertEqual((lat.trailing_positionals(a, ["mail", "cn"]), a.attrs), ([], ["mail", "cn"]))
        g = ns(command="group", name="g", action=None, members=[])
        self.assertEqual(lat.trailing_positionals(g, ["add", "jdoe", "bob"]), [])
        self.assertEqual((g.action, g.members), ("add", ["jdoe", "bob"]))
        g = ns(command="group", name="g", action="add", members=["a"])
        lat.trailing_positionals(g, ["b"])
        self.assertEqual(g.members, ["a", "b"])
        self.assertEqual(lat.trailing_positionals(ns(command="tree", ou="Lab"), ["x"]), ["x"])
        self.assertEqual(lat.trailing_positionals(ns(command="user", name="j", attrs=[]), ["--nope"]), ["--nope"])
        with self.assertRaises(SystemExit), redirect_stderr(io.StringIO()):
            lat.main(["tree", "Lab", "extra"])

    def test_group_members_without_action(self):
        cfg = self.write("c.json", {"READ_ONLY": {"ldap_uri": URI, "bind_dn": "cn=ro", "group_base_ou": BASE,
                                    "user_base_ou": "DC=example,DC=edu"}})
        code, _, err = run_main("-c", cfg, "group", "g", "bogus", "x")
        self.assertEqual(code, 1)
        self.assertIn("unknown action", err)


# ---- integration --------------------------------------------------------------------------------


@unittest.skipUnless(shutil.which("ldapsearch") and shutil.which("ldapmodify"),
                     "openldap-clients not installed")
class Integration(TempHome):
    def setUp(self):
        super().setUp()
        self.port_file = os.path.join(self.home, "port")
        self.log = os.path.join(self.home, "binds.jsonl")
        self.server = subprocess.Popen(
            [sys.executable, os.path.join(HERE, "mock_ldap.py"), "--data", FIXTURE,
             "--password", PASSWORD, "--port-file", self.port_file, "--log", self.log])
        for _ in range(100):
            if os.path.exists(self.port_file):
                break
            time.sleep(0.05)
        with open(self.port_file, encoding="utf-8") as f:
            port = f.read().strip()
        self.pw_file = self.write("ro.pw", PASSWORD + "\n")
        self.config = self.write(".rcs/lat/conf/config.json", {
            "AD_CONFIG": {"ldap_uri": f"ldap://127.0.0.1:{port}", "ad_base_ou": BASE,
                          "user_base_ou": "DC=example,DC=edu", "base_ous": [BASE, PEOPLE], "nettimeout": 5},
            "READ_ONLY": {"bind_dn": "CN=reader,DC=example,DC=edu", "credential_file": self.pw_file},
            "READ_WRITE": {"bind_dn": "dave-admin@example.edu"},
        })

    def tearDown(self):
        self.server.terminate()
        self.server.wait(timeout=5)
        super().tearDown()

    def lat(self, *args, env=None, input_text=None):
        full_env = dict(os.environ, **(env or {}))
        # A new session has no controlling terminal, so a password prompt reads standard input.
        return subprocess.run([LAT_BIN, *args], capture_output=True, text=True, env=full_env,
                              input=input_text, timeout=60, start_new_session=True)

    def json_of(self, *args, **kw):
        r = self.lat(*args, **kw)
        self.assertEqual(r.returncode, 0, r.stderr)
        return json.loads(r.stdout)

    def binds(self):
        with open(self.log, encoding="utf-8") as f:
            return [json.loads(line) for line in f]

    def test_password_reaches_the_server_through_the_pipe(self):
        self.json_of("user", "alice")
        binds = self.binds()
        self.assertTrue(binds)
        self.assertTrue(all(b["ok"] and b["password"] == PASSWORD for b in binds))

    def test_wrong_password_is_an_error(self):
        with open(self.pw_file, "w", encoding="utf-8") as f:
            f.write("wrong")
        r = self.lat("user", "alice")
        self.assertEqual(r.returncode, 1)
        self.assertIn("ldapsearch failed", r.stderr)

    def test_auth_sets_the_password_for_the_shell(self):
        # READ_WRITE (dave-admin) has no credential file: lat auth checks its password, then the
        # shell's eval exports it, special characters and all.
        r = subprocess.run(["sh", "-c", 'eval "$("$0" auth)" && printf %s "$LAT_PASSWORD"', LAT_BIN],
                           capture_output=True, text=True, input=PASSWORD + "\n", timeout=60,
                           start_new_session=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(r.stdout, PASSWORD)
        self.assertIn("dave-admin@example.edu", r.stderr)
        self.assertTrue(any(b["dn"] == "dave-admin@example.edu" and b["ok"] for b in self.binds()))
        r = self.lat("auth", input_text="wrong\n")
        self.assertEqual(r.returncode, 1)
        self.assertEqual(r.stdout, "")
        self.assertIn("refused the password", r.stderr)
        r = self.lat("auth", "--clear")
        self.assertEqual(r.stdout.strip(), "unset LAT_PASSWORD UAAD_PASSWORD")

    def test_auth_password_is_used(self):
        r = self.lat("group", "lat-admins", "add", "carol", "-y", env={"LAT_PASSWORD": PASSWORD})
        self.assertEqual(r.returncode, 0, r.stderr)

    def test_user(self):
        data = self.json_of("user", "alice")
        alice = data[f"CN=alice,{PEOPLE}"]
        self.assertEqual(alice["mail"], "alice@example.edu")
        self.assertEqual(alice["objectGUID"], "12345678-1234-5678-9abc-def012345678")
        self.assertEqual(alice["objectSid"], "S-1-5-21-1-2-3-1105")
        only = self.json_of("user", "jdoe", "mail", "cn")
        self.assertEqual(only, {f"CN=Doe\\, Jane,{PEOPLE}": {"cn": "Doe, Jane"}})

    def test_wildcards_are_literal(self):
        r = self.lat("user", "*")
        self.assertEqual(r.returncode, 1)
        self.assertEqual(json.loads(r.stdout), {})

    def test_group_list_and_members(self):
        self.assertEqual(self.json_of("group"),
                         ["lat-admins", "lat-dup", "lat-dup", "lat-empty", "lat-ops", "lat-solo"])
        self.assertEqual(self.json_of("group", "lat-admins"),
                         {"lat-admins": ["alice", "Doe, Jane", "lat-ops"]})
        self.assertEqual(self.json_of("group", "lat-solo"), {"lat-solo": ["bob"]})
        self.assertEqual(self.json_of("group", "lat-empty"), {"lat-empty": []})
        missing = self.lat("group", "nope")
        self.assertEqual((missing.returncode, missing.stdout.strip()), (1, "{}"))

    def test_group_follow_marks_cycles(self):
        self.assertEqual(self.json_of("group", "lat-admins", "--follow"), {
            "lat-admins": ["alice", "Doe, Jane", {"lat-ops": ["carol", {"lat-admins": ["<circular>"]}]}]})

    def test_group_add_and_delete(self):
        env = {"LAT_PASSWORD": PASSWORD}
        r = self.lat("group", "lat-empty", "add", "alice", "jdoe", "lat-solo", "--yes", env=env)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(self.json_of("group", "lat-empty"),
                         {"lat-empty": ["alice", "Doe, Jane", "lat-solo"]})
        self.assertIn("dave-admin@example.edu", [b["dn"] for b in self.binds()])
        r = self.lat("group", "lat-empty", "remove", "alice", "--yes", env=env)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(self.json_of("group", "lat-empty"), {"lat-empty": ["Doe, Jane", "lat-solo"]})
        dup = self.lat("group", "lat-empty", "add", "jdoe", "--yes", env=env)
        self.assertEqual(dup.returncode, 1)
        self.assertIn("ldapmodify failed", dup.stderr)

        # Every attempted change is in the app home's change log, failures included.
        log = os.path.join(self.home, ".rcs", "lat", "logs", "changes.log")
        self.assertEqual(stat.S_IMODE(os.stat(log).st_mode), 0o600)
        with open(log, encoding="utf-8") as f:
            text = f.read()
        entries = [json.loads(line) for line in text.splitlines()]
        self.assertEqual([(e["action"], e["result"]) for e in entries],
                         [("add", "ok"), ("delete", "ok"), ("add", "failed")])
        first = entries[0]
        self.assertEqual(first["group"], f"CN=lat-empty,OU=Groups,{BASE}")
        self.assertEqual(first["members"], [f"CN=alice,{PEOPLE}", f"CN=Doe\\, Jane,{PEOPLE}",
                                            f"CN=lat-solo,OU=Groups,{BASE}"])
        self.assertEqual(first["bind_dn"], "dave-admin@example.edu")
        self.assertRegex(first["time"], r"^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ$")
        self.assertTrue(first["user"] and first["host"] and first["lat"])
        self.assertIn("ldapmodify failed", entries[2]["error"])
        self.assertNotIn(PASSWORD, text)

    def changes_log_exists(self):
        return os.path.exists(os.path.join(self.home, ".rcs", "lat", "logs", "changes.log"))

    def test_group_change_refuses_ambiguity_and_unknowns(self):
        env = {"LAT_PASSWORD": PASSWORD}
        r = self.lat("group", "lat-dup", "add", "alice", "--yes", env=env)
        self.assertEqual(r.returncode, 1)
        self.assertIn("matches 2 entries", r.stderr)
        r = self.lat("group", "lat-empty", "add", "nobody", "--yes", env=env)
        self.assertIn("'nobody' not found", r.stderr)
        r = self.lat("group", "lat-*", "add", "alice", "--yes", env=env)
        self.assertIn("not found", r.stderr)

    def test_group_change_needs_confirmation(self):
        r = self.lat("group", "lat-empty", "add", "alice", env={"LAT_PASSWORD": PASSWORD})
        self.assertEqual(r.returncode, 1)
        self.assertIn("--yes", r.stderr)
        self.assertFalse(self.changes_log_exists())  # nothing was attempted

    def test_group_change_shows_ldif(self):
        env = {"LAT_PASSWORD": PASSWORD}
        ldif = (f"  dn: CN=lat-empty,OU=Groups,{BASE}\n  changetype: modify\n"
                f"  add: member\n  member: CN=Doe\\, Jane,{PEOPLE}\n  -")
        # The LDIF is shown by default, before the change (and with -y, which only skips the prompt).
        r = self.lat("group", "lat-empty", "add", "jdoe", "--yes", env=env)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("LDIF:\n" + ldif, r.stderr)
        self.assertLess(r.stderr.index("LDIF:"), r.stderr.index("Done:"))
        self.assertEqual(r.stdout, "")
        # -q hides it.
        r = self.lat("group", "lat-empty", "delete", "jdoe", "-q", "--yes", env=env)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertNotIn("changetype", r.stderr)
        # It is printed before the confirmation, so a refused one still shows it.
        r = self.lat("group", "lat-empty", "add", "jdoe", env=env)
        self.assertEqual(r.returncode, 1)
        self.assertIn(ldif, r.stderr)
        self.assertIn("--yes", r.stderr)
        r = self.lat("group", "lat-empty", "-q", env=env)
        self.assertIn("--quiet only applies", r.stderr)

    def answer_prompt(self, answer, *args):
        """Run lat with a terminal on standard input and type answer at the prompt."""
        master, slave = os.openpty()
        try:
            os.write(master, answer.encode() + b"\n")
            r = subprocess.run([LAT_BIN, *args], stdin=slave, capture_output=True, text=True,
                               env=dict(os.environ, LAT_PASSWORD=PASSWORD), timeout=60,
                               start_new_session=True)
        finally:
            os.close(slave)
            os.close(master)
        return r

    def test_group_change_prompt_defaults_to_yes(self):
        r = self.answer_prompt("n", "group", "lat-empty", "add", "alice")
        self.assertEqual(r.returncode, 1)
        self.assertIn("[Y/n]", r.stdout)
        self.assertIn("Aborted.", r.stderr)
        self.assertEqual(self.json_of("group", "lat-empty"), {"lat-empty": []})
        r = self.answer_prompt("", "group", "lat-empty", "add", "alice")  # Enter approves
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(self.json_of("group", "lat-empty"), {"lat-empty": ["alice"]})

    def test_help_lists_change_options_in_columns(self):
        r = self.lat("-h")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn(f"Linux AD Tools {lat.version()} (", r.stdout)  # the usage page shows the version
        self.assertEqual(r.stdout.count("-j, --json"), 1)  # the output options are listed once
        epilog = r.stdout[r.stdout.index("examples:"):]
        for text in ("add jdoe -y", "--yes", "add jdoe -q", "--quiet", "[Y/n]", "lat group -h"):
            self.assertIn(text, epilog)
        for line in epilog.splitlines():
            if line.startswith("  "):
                # Every entry and continuation line starts its description in column 36.
                self.assertTrue(line[34:36] == "  " and line[36] != " ", line)
            else:
                self.assertTrue(line == "" or line.endswith(":"), line)

    def test_group_change_show_command(self):
        r = self.lat("-s", "group", "lat-empty", "add", "jdoe")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertFalse(self.changes_log_exists())
        self.assertIn("ldapmodify", r.stdout)
        self.assertIn("-D dave-admin@example.edu -W", r.stdout)
        self.assertIn("member: CN=Doe\\, Jane,OU=People", r.stdout)
        self.assertNotIn(PASSWORD, r.stdout)

    def test_computer(self):
        self.assertEqual(self.json_of("computer"), ["host01", "host02"])
        data = self.json_of("computer", "host01", "dNSHostName")
        self.assertEqual(data, {f"CN=host01,OU=Hosts,{BASE}": {"dNSHostName": "host01.example.edu"}})

    def test_ou(self):
        data = self.json_of("ou")
        self.assertEqual(data["base_ou"], BASE)
        self.assertIn(f"CN=lat-solo,OU=Groups,{BASE}", data["groups"])
        # Members outside the base are looked up, including a single-member group's only member.
        self.assertIn(f"CN=bob,{PEOPLE}", data["users"])
        self.assertIn(f"CN=carol,{PEOPLE}", data["users"])
        self.assertIn(f"CN=host01,OU=Hosts,{BASE}", data["computers"])

    def test_user_text_and_groups(self):
        r = self.lat("user", "alice", "-T")
        self.assertEqual(r.returncode, 0, r.stderr)
        lines = r.stdout.splitlines()
        self.assertEqual(lines[0], f"CN=alice,{PEOPLE}")
        self.assertIn("  mail: alice@example.edu", lines)
        tree = lines[lines.index("  memberOf:") + 1:]
        # Groups below ad_base_ou (here group_base_ou, OU=Site) hang from it; others from their domain.
        self.assertEqual(tree, ["    example.edu", "    └── Users (CN)", "        └── Domain Admins (G)",
                                "    Site (OU)", "    └── Groups (OU)", "        └── lat-admins (G)"])
        self.assertEqual(self.json_of("user", "alice", "-g"), {"alice": ["Domain Admins", "lat-admins"]})
        # -e follows memberOf upward (lat-admins is in lat-ops, which is in lat-admins: a cycle).
        self.assertEqual(self.json_of("user", "alice", "-e"), {"alice": ["Domain Admins", "lat-admins", "lat-ops"]})
        self.assertEqual(self.json_of("user", "jdoe", "-g", "-d"),
                         {f"CN=Doe\\, Jane,{PEOPLE}": [f"CN=lat-admins,OU=Groups,{BASE}"]})
        r = self.lat("user", "alice", "-g", "-d", "-T")
        self.assertEqual(r.stdout.splitlines()[1:], ["  CN=Domain Admins,CN=Users,DC=example,DC=edu",
                                                     f"  CN=lat-admins,OU=Groups,{BASE}"])
        # Text: one group per line; the entry as attr: value lines without a drawn memberOf.
        self.assertEqual(self.lat("user", "alice", "-g", "-e", "-t").stdout, "Domain Admins\nlat-admins\nlat-ops\n")
        self.assertIn(f"  memberOf: CN=lat-admins,OU=Groups,{BASE}", self.lat("user", "alice", "-t").stdout)
        missing = self.lat("user", "nobody", "-t")
        self.assertEqual((missing.returncode, missing.stdout), (1, ""))

    def test_group_dn_and_effective(self):
        self.assertEqual(self.json_of("group", "lat-admins", "-d"), {f"CN=lat-admins,OU=Groups,{BASE}": [
            f"CN=alice,{PEOPLE}", f"CN=Doe\\, Jane,{PEOPLE}", f"CN=lat-ops,OU=Groups,{BASE}"]})
        self.assertEqual(self.json_of("group", "lat-admins", "-e"), {"lat-admins": ["alice", "carol", "Doe, Jane"]})
        self.assertEqual(self.json_of("group", "lat-solo", "-e", "-d"),
                         {f"CN=lat-solo,OU=Groups,{BASE}": [f"CN=bob,{PEOPLE}"]})
        r = self.lat("group", "lat-admins", "-f", "-T")
        self.assertEqual(r.stdout.splitlines(), ["lat-admins (G)", "├── alice", "├── Doe, Jane", "└── lat-ops (G)",
                                                 "    ├── carol", "    └── lat-admins (G)", "        └── <circular>"])
        r = self.lat("group", "lat-admins", "-f", "-t")
        self.assertEqual(r.stdout.splitlines(), ["lat-admins (G)", "  alice", "  Doe, Jane", "  lat-ops (G)",
                                                 "    carol", "    lat-admins (G) <circular>"])
        self.assertEqual(self.lat("group", "lat-admins", "-e", "-t").stdout, "alice\ncarol\nDoe, Jane\n")
        # -B: breadcrumbs, domain first, where -d puts DNs.
        self.assertEqual(self.json_of("group", "lat-solo", "-B"),
                         {"example.edu > Site > Groups > lat-solo": ["example.edu > People > bob"]})
        self.assertIn("example.edu > Site > Groups > lat-admins",
                      self.lat("user", "alice", "-g", "-B", "-t").stdout.splitlines())
        self.assertIn("example.edu > Site > Lab (OU)", self.lat("tree", "-t", "-B").stdout.splitlines())
        self.assertIn(f"CN=lat-dup,OU=Lab,{BASE}", self.lat("group", "-t", "-d").stdout.splitlines())
        # Same-named groups are keyed by DN rather than overwriting each other.
        r = self.lat("group", "lat-dup")
        self.assertEqual(sorted(json.loads(r.stdout)), [f"CN=lat-dup,OU=Groups,{BASE}", f"CN=lat-dup,OU=Lab,{BASE}"])
        self.assertIn("same name", r.stderr)
        # A named group is found anywhere under ad_base_ou, by sAMAccountName too; -b narrows.
        self.assertEqual(self.json_of("group", "lat-dup", "-b", "Lab"), {"lat-dup": []})

    def test_ldif_and_csv(self):
        lines = self.lat("user", "jdoe", "--ldif").stdout.splitlines()
        self.assertEqual(lines[0], f"dn: CN=Doe\\, Jane,{PEOPLE}")
        self.assertIn("objectClass: user", lines)
        self.assertIn(f"memberOf: CN=lat-admins,OU=Groups,{BASE}", lines)
        r = self.lat("user", "alice", "cn", "mail", "--csv")
        self.assertEqual(r.stdout, f'dn,cn,mail\n"CN=alice,{PEOPLE}",alice,alice@example.edu\n')
        r = self.lat("group", "lat-admins", "--ldif")
        self.assertEqual(r.stdout.splitlines(), [f"dn: CN=lat-admins,OU=Groups,{BASE}", f"member: CN=alice,{PEOPLE}",
                                                 f"member: CN=Doe\\, Jane,{PEOPLE}",
                                                 f"member: CN=lat-ops,OU=Groups,{BASE}", ""])
        r = self.lat("group", "lat-admins", "-f", "--csv")
        rows = r.stdout.splitlines()
        self.assertEqual(rows[0], "group,group_dn,member,member_dn,member_type")
        self.assertEqual(len(rows), 6)  # lat-admins: 3 members, lat-ops: 2 (each group once)
        self.assertTrue(rows[-1].endswith(",group"))
        # LDIF lists parents before their children.
        dns = [l for l in self.lat("tree", "Lab", "--ldif").stdout.splitlines() if l.startswith("dn:")]
        self.assertEqual(dns[0], f"dn: OU=Lab,{BASE}")
        self.assertEqual(self.lat("tree", "--ous-only", "--csv").stdout.splitlines()[:2],
                         ["depth,name,type,dn", f'1,Groups,organizationalUnit,"OU=Groups,{BASE}"'])
        self.assertIn("Lab/lat-dup (G)", self.lat("tree", "-t").stdout.splitlines())
        self.assertEqual(self.lat("group", "-T").stdout.splitlines()[:2], ["Site (OU)", "├── Groups (OU)"])
        # bases -T: the bases under their domain, with IDs; OUs between them have none.
        self.assertEqual(self.lat("bases", "-T").stdout.splitlines()[1:4],
                         ["  example.edu", "  ├── People  [1]", "  └── Site  [0]  (selected)"])
        r = self.lat("bases", "--ldif")
        self.assertEqual(r.returncode, 1)
        self.assertIn("no ldif output", r.stderr)

    def test_tree_sub_ou_and_formats(self):
        r = self.lat("tree", "Lab")
        self.assertEqual(r.stdout.splitlines(), ["Lab (OU)", "├── Groups (OU)", "└── lat-dup (G)"])
        r = self.lat("tree", "Groups")
        self.assertEqual(r.returncode, 1)
        self.assertIn("matches 2 OUs", r.stderr)
        self.assertEqual(self.json_of("tree", "Lab/Groups", "-j"), {"name": "Groups", "type": "organizationalUnit"})
        self.assertEqual(self.json_of("tree", "-b", "Lab", "-j", "-d"), {
            "dn": f"OU=Lab,{BASE}", "type": "organizationalUnit", "children": [
                {"dn": f"OU=Groups,OU=Lab,{BASE}", "type": "organizationalUnit"},
                {"dn": f"CN=lat-dup,OU=Lab,{BASE}", "type": "group"}]})
        r = self.lat("tree", "-d", "--ous-only", "Lab")
        self.assertEqual(r.stdout.splitlines(), [f"OU=Lab,{BASE} (OU)", f"└── OU=Groups,OU=Lab,{BASE} (OU)"])
        r = self.lat("tree", "Nope")
        self.assertEqual(r.returncode, 1)
        self.assertIn("'Nope' not found", r.stderr)
        r = self.lat("tree", "-b", "DC=example,DC=edu", "--ous-only")
        self.assertEqual(r.stdout.splitlines()[:2], ["example.edu", "├── People (OU)"])
        self.assertEqual(self.json_of("ou", "Hosts")["base_ou"], f"OU=Hosts,{BASE}")
        self.assertEqual(self.lat("computer", "-t").stdout, "host01\nhost02\n")

    def test_tree(self):
        r = self.lat("tree")
        self.assertEqual(r.returncode, 0, r.stderr)
        lines = r.stdout.splitlines()
        self.assertEqual(lines[0], "Site (OU)")
        self.assertIn("├── Groups (OU)", lines)
        self.assertIn("│   ├── lat-admins (G)", lines)
        ous = self.lat("tree", "--ous-only").stdout
        self.assertNotIn("(G)", ous)


if __name__ == "__main__":
    unittest.main()
