#!/usr/bin/env python3
"""Offline unit tests for estate_posture_check.

Run with: python3 -m unittest test_estate_posture_check -v
Standard library only. No network access.
"""

import contextlib
import copy
import io
import json
import os
import tempfile
import unittest

import estate_posture_check as checker

HERE = os.path.dirname(os.path.abspath(__file__))


def load_pack():
    return checker.load_rules(os.path.join(HERE, "rules.json"))


def load_sample(name):
    with open(os.path.join(HERE, "samples", name),
              "r", encoding="utf-8") as handle:
        return json.load(handle)


def results_by_id(inv, pack=None):
    pack = pack or load_pack()
    return {r["id"]: r for r in checker.check_inventory(inv, pack)}


def hardened_inventory():
    return load_sample("estate-hardened.json")


class RulePackTests(unittest.TestCase):
    def test_pack_carries_version_and_date(self):
        pack = load_pack()
        self.assertEqual(pack["pack_version"], "1.0.0")
        self.assertEqual(pack["updated"], "2026-12-22")

    def test_pack_has_24_rules_four_per_area(self):
        pack = load_pack()
        self.assertEqual(len(pack["rules"]), 24)
        areas = {}
        for rule in pack["rules"]:
            areas[rule["area"]] = areas.get(rule["area"], 0) + 1
        self.assertEqual(len(areas), 6)
        for count in areas.values():
            self.assertEqual(count, 4)

    def test_every_rule_is_complete(self):
        pack = load_pack()
        ids = set()
        for rule in pack["rules"]:
            self.assertNotIn(rule["id"], ids)
            ids.add(rule["id"])
            self.assertIn(rule["severity"],
                          ("critical", "high", "medium"))
            self.assertTrue(rule["fields"])
            self.assertTrue(rule["remediation"])
            self.assertIn("type", rule["condition"])
            self.assertIn("value", rule["condition"])

    def test_pack_missing_rules_rejected(self):
        handle = tempfile.NamedTemporaryFile(
            "w", suffix=".json", delete=False, encoding="utf-8")
        handle.write('{"pack_version": "x"}')
        handle.close()
        self.addCleanup(os.unlink, handle.name)
        with self.assertRaises(ValueError):
            checker.load_rules(handle.name)

    def test_swapped_pack_changes_verdict(self):
        """The update model: a modified pack, no code change,
        flips a verdict on the same inventory."""
        inv = hardened_inventory()
        pack = load_pack()
        self.assertEqual(results_by_id(inv, pack)["IA-04"]["verdict"],
                         "PASS")
        modified = copy.deepcopy(pack)
        modified["pack_version"] = "9.9.9-test"
        for rule in modified["rules"]:
            if rule["id"] == "IA-04":
                rule["condition"] = {"type": "lte", "value": 7}
        self.assertEqual(results_by_id(inv, modified)["IA-04"]["verdict"],
                         "FAIL")

    def test_swapped_pack_loads_from_disk(self):
        modified = copy.deepcopy(load_pack())
        modified["pack_version"] = "2.0.0-test"
        for rule in modified["rules"]:
            if rule["id"] == "PQ-01":
                rule["condition"] = {
                    "type": "in", "value": ["ml-kem"]}
        handle = tempfile.NamedTemporaryFile(
            "w", suffix=".json", delete=False, encoding="utf-8")
        json.dump(modified, handle)
        handle.close()
        self.addCleanup(os.unlink, handle.name)
        pack = checker.load_rules(handle.name)
        self.assertEqual(pack["pack_version"], "2.0.0-test")
        result = results_by_id(hardened_inventory(), pack)["PQ-01"]
        self.assertEqual(result["verdict"], "FAIL")


class EngineVerdictTests(unittest.TestCase):
    def test_hardened_sample_all_pass(self):
        pack = load_pack()
        results = checker.check_inventory(hardened_inventory(), pack)
        self.assertEqual(len(results), 24)
        for result in results:
            self.assertEqual(result["verdict"], "PASS", result["id"])
        summary = checker.summarise(results)
        self.assertEqual(summary["passed"], 24)
        self.assertEqual(summary["overall_percent"], 100)
        self.assertEqual(summary["verdict"],
                         "POSTURE HOLDS ON SUPPLIED INVENTORY")
        for area, score in summary["areas"].items():
            self.assertEqual(score["score_percent"], 100, area)

    def test_weak_sample_all_fail(self):
        pack = load_pack()
        results = checker.check_inventory(
            load_sample("estate-weak.json"), pack)
        for result in results:
            self.assertEqual(result["verdict"], "FAIL", result["id"])
        summary = checker.summarise(results)
        self.assertEqual(summary["failed"], 24)
        self.assertEqual(summary["overall_percent"], 0)
        self.assertEqual(summary["verdict"], "FINDINGS TO CLOSE")
        self.assertTrue(summary["blocking_failures"])

    def test_partial_sample_unknowns(self):
        pack = load_pack()
        results = checker.check_inventory(
            load_sample("estate-partial.json"), pack)
        summary = checker.summarise(results)
        self.assertEqual(summary["passed"], 11)
        self.assertEqual(summary["unknown"], 13)
        self.assertEqual(summary["failed"], 0)
        self.assertEqual(summary["overall_percent"], 100)
        by_id = {r["id"]: r for r in results}
        self.assertEqual(by_id["CI-01"]["verdict"], "UNKNOWN")
        self.assertEqual(by_id["PQ-01"]["verdict"], "UNKNOWN")
        self.assertEqual(by_id["IA-01"]["verdict"], "PASS")

    def test_missing_field_is_unknown_never_pass(self):
        inv = hardened_inventory()
        del inv["identity"]["mfa_required_all_users"]
        result = results_by_id(inv)["IA-01"]
        self.assertEqual(result["verdict"], "UNKNOWN")

    def test_missing_section_is_unknown(self):
        inv = hardened_inventory()
        del inv["crypto"]
        by_id = results_by_id(inv)
        for rule_id in ("PQ-01", "PQ-02", "PQ-03", "PQ-04"):
            self.assertEqual(by_id[rule_id]["verdict"], "UNKNOWN")

    def test_null_field_is_unknown(self):
        inv = hardened_inventory()
        inv["network"]["rdp_exposed_to_internet"] = None
        result = results_by_id(inv)["NR-01"]
        self.assertEqual(result["verdict"], "UNKNOWN")

    def test_empty_inventory_all_unknown(self):
        results = checker.check_inventory({}, load_pack())
        for result in results:
            self.assertEqual(result["verdict"], "UNKNOWN")
        summary = checker.summarise(results)
        self.assertIsNone(summary["overall_percent"])
        self.assertEqual(summary["verdict"],
                         "POSTURE HOLDS ON SUPPLIED INVENTORY")

    def test_boundary_values(self):
        inv = hardened_inventory()
        inv["identity"]["privileged_review_days"] = 90
        self.assertEqual(results_by_id(inv)["IA-04"]["verdict"], "PASS")
        inv["identity"]["privileged_review_days"] = 91
        self.assertEqual(results_by_id(inv)["IA-04"]["verdict"], "FAIL")
        inv = hardened_inventory()
        inv["patch"]["servers_patched_within_30_days_percent"] = 95
        self.assertEqual(results_by_id(inv)["PV-03"]["verdict"], "PASS")
        inv["patch"]["servers_patched_within_30_days_percent"] = 94
        self.assertEqual(results_by_id(inv)["PV-03"]["verdict"], "FAIL")

    def test_case_insensitive_string_match(self):
        inv = hardened_inventory()
        inv["patch"]["edge_gateway_patch_status"] = "Current"
        self.assertEqual(results_by_id(inv)["PV-01"]["verdict"], "PASS")
        inv["crypto"]["key_exchange_state"] = "HYBRID"
        self.assertEqual(results_by_id(inv)["PQ-01"]["verdict"], "PASS")

    def test_wrong_type_numeric_is_fail_not_crash(self):
        inv = hardened_inventory()
        inv["identity"]["privileged_review_days"] = "recently"
        self.assertEqual(results_by_id(inv)["IA-04"]["verdict"], "FAIL")

    def test_findings_sorted_fail_first_then_unknown(self):
        inv = hardened_inventory()
        inv["identity"]["mfa_required_all_users"] = False
        del inv["crypto"]["min_tls_version"]
        results = checker.check_inventory(inv, load_pack())
        findings = checker.sorted_findings(results)
        self.assertEqual(findings[0]["verdict"], "FAIL")
        self.assertEqual(findings[0]["id"], "IA-01")
        self.assertEqual(findings[1]["verdict"], "UNKNOWN")
        self.assertEqual(findings[1]["id"], "PQ-03")

    def test_medium_only_fail_does_not_block(self):
        inv = hardened_inventory()
        inv["patch"]["vuln_scan_interval_days"] = 45
        results = checker.check_inventory(inv, load_pack())
        summary = checker.summarise(results)
        self.assertEqual(summary["failed"], 1)
        self.assertFalse(summary["blocking_failures"])
        self.assertEqual(summary["verdict"],
                         "POSTURE HOLDS ON SUPPLIED INVENTORY")

    def test_non_object_inventory_rejected(self):
        with self.assertRaises(ValueError):
            checker.check_inventory([1, 2, 3], load_pack())


class CliTests(unittest.TestCase):
    def _write_temp(self, text):
        handle = tempfile.NamedTemporaryFile(
            "w", suffix=".json", delete=False, encoding="utf-8")
        handle.write(text)
        handle.close()
        self.addCleanup(os.unlink, handle.name)
        return handle.name

    def test_exit_0_on_hardened_sample(self):
        path = os.path.join(HERE, "samples", "estate-hardened.json")
        with contextlib.redirect_stdout(io.StringIO()):
            code = checker.main(["--inventory", path])
        self.assertEqual(code, 0)

    def test_exit_1_on_weak_sample(self):
        path = os.path.join(HERE, "samples", "estate-weak.json")
        with contextlib.redirect_stdout(io.StringIO()):
            code = checker.main(["--inventory", path])
        self.assertEqual(code, 1)

    def test_exit_0_on_partial_sample(self):
        path = os.path.join(HERE, "samples", "estate-partial.json")
        with contextlib.redirect_stdout(io.StringIO()):
            code = checker.main(["--inventory", path])
        self.assertEqual(code, 0)

    def test_exit_1_on_single_high_fail(self):
        inv = hardened_inventory()
        inv["ai"]["third_party_skills_vetted"] = False
        path = self._write_temp(json.dumps(inv))
        with contextlib.redirect_stdout(io.StringIO()):
            code = checker.main(["--inventory", path])
        self.assertEqual(code, 1)

    def test_exit_0_on_medium_only_fail(self):
        inv = hardened_inventory()
        inv["cicd"]["secret_rotation_days"] = 200
        path = self._write_temp(json.dumps(inv))
        with contextlib.redirect_stdout(io.StringIO()):
            code = checker.main(["--inventory", path])
        self.assertEqual(code, 0)

    def test_exit_2_without_inventory(self):
        with contextlib.redirect_stderr(io.StringIO()):
            code = checker.main([])
        self.assertEqual(code, 2)

    def test_exit_2_on_missing_file(self):
        with contextlib.redirect_stderr(io.StringIO()):
            code = checker.main(
                ["--inventory", os.path.join(HERE, "nope.json")])
        self.assertEqual(code, 2)

    def test_exit_2_on_malformed_json(self):
        path = self._write_temp("{not json")
        with contextlib.redirect_stderr(io.StringIO()):
            code = checker.main(["--inventory", path])
        self.assertEqual(code, 2)

    def test_exit_2_on_missing_rules_file(self):
        path = os.path.join(HERE, "samples", "estate-hardened.json")
        with contextlib.redirect_stderr(io.StringIO()):
            code = checker.main(
                ["--inventory", path, "--rules",
                 os.path.join(HERE, "nope-rules.json")])
        self.assertEqual(code, 2)

    def test_positional_path_accepted(self):
        path = os.path.join(HERE, "samples", "estate-hardened.json")
        with contextlib.redirect_stdout(io.StringIO()):
            code = checker.main([path])
        self.assertEqual(code, 0)

    def test_json_output_is_parseable_and_complete(self):
        path = os.path.join(HERE, "samples", "estate-weak.json")
        buffer = io.StringIO()
        with contextlib.redirect_stdout(buffer):
            code = checker.main(["--inventory", path, "--json"])
        self.assertEqual(code, 1)
        report = json.loads(buffer.getvalue())
        self.assertEqual(report["tool"], "estate_posture_check")
        self.assertEqual(report["rule_pack"]["version"], "1.0.0")
        self.assertEqual(report["rule_pack"]["updated"], "2026-12-22")
        self.assertEqual(report["score"]["total"], 24)
        self.assertEqual(report["score"]["failed"], 24)
        self.assertEqual(len(report["results"]), 24)
        self.assertEqual(len(report["areas"]), 6)
        self.assertEqual(report["verdict"], "FINDINGS TO CLOSE")

    def test_json_output_partial_counts(self):
        path = os.path.join(HERE, "samples", "estate-partial.json")
        buffer = io.StringIO()
        with contextlib.redirect_stdout(buffer):
            code = checker.main(["--inventory", path, "--json"])
        self.assertEqual(code, 0)
        report = json.loads(buffer.getvalue())
        self.assertEqual(report["score"]["passed"], 11)
        self.assertEqual(report["score"]["unknown"], 13)

    def test_text_report_shape(self):
        path = os.path.join(HERE, "samples", "estate-hardened.json")
        buffer = io.StringIO()
        with contextlib.redirect_stdout(buffer):
            checker.main(["--inventory", path])
        text = buffer.getvalue()
        self.assertIn("Rule pack:", text)
        self.assertIn("1.0.0", text)
        self.assertIn("Overall posture: 100%", text)
        self.assertIn("POSTURE HOLDS ON SUPPLIED INVENTORY", text)
        self.assertIn("Nothing was probed", text)

    def test_custom_rules_flag_through_cli(self):
        modified = copy.deepcopy(load_pack())
        for rule in modified["rules"]:
            if rule["id"] == "NR-04":
                rule["condition"] = {"type": "equals", "value": False}
        rules_path = self._write_temp(json.dumps(modified))
        inv_path = os.path.join(HERE, "samples", "estate-hardened.json")
        buffer = io.StringIO()
        with contextlib.redirect_stdout(buffer):
            code = checker.main(
                ["--inventory", inv_path, "--rules", rules_path])
        self.assertEqual(code, 0)
        self.assertIn("NR-04", buffer.getvalue())


class LocalOnlyGuardTests(unittest.TestCase):
    def test_source_has_no_network_or_process_modules(self):
        with open(os.path.join(HERE, "estate_posture_check.py"),
                  "r", encoding="utf-8") as handle:
            source = handle.read()
        forbidden = [
            "sub" + "process",
            "sock" + "et",
            "ur" + "llib",
            "requ" + "ests",
            "http." + "client",
            "os." + "system",
            "pop" + "en",
            "ft" + "plib",
            "sm" + "tplib",
            "tele" + "netlib",
        ]
        for token in forbidden:
            self.assertNotIn(token, source)

    def test_rules_pack_is_data_only(self):
        with open(os.path.join(HERE, "rules.json"),
                  "r", encoding="utf-8") as handle:
            text = handle.read()
        pack = json.loads(text)
        self.assertIsInstance(pack["rules"], list)

    def test_source_imports_are_stdlib_only(self):
        with open(os.path.join(HERE, "estate_posture_check.py"),
                  "r", encoding="utf-8") as handle:
            source = handle.read()
        for line in source.splitlines():
            stripped = line.strip()
            if stripped.startswith("import "):
                module = stripped.split()[1].split(".")[0]
                self.assertIn(module, ("argparse", "json", "sys"))
            if stripped.startswith("from "):
                module = stripped.split()[1].split(".")[0]
                self.assertIn(module, ("pathlib",))


if __name__ == "__main__":
    unittest.main()
