#!/usr/bin/env python3
# Copyright (c) 2026 OVIA. All rights reserved.
# Free to run and read. Anyone may download, run and read this checker,
# including inside a company, at no charge. Redistribution, resale,
# hosting as a service, and embedding in a paid product need a written
# OVIA licence. Licensed estate coverage, updated builds and triage
# across a full estate are paid. Copyright OVIA. All other rights
# reserved.
"""Estate posture assessment checker.

Reads an operator-supplied JSON inventory of an organisation's own
estate and scores posture against a versioned rule pack that sits
beside the tool. The pack carries the checks; the engine carries
no check of its own, so an updated pack drops in without a code
change and the tool keeps current as new criticals and controls
land.

NON-INTRUSIVE BY DESIGN. The inventory is exported and supplied
by the operator. The checker verifies nothing live, probes no
host, opens no network connection and runs no external command.
Standard library only. Every verdict describes the supplied
inventory, exactly as supplied, and nothing beyond it.

A field missing from the inventory returns UNKNOWN for its rule,
never a pass, because an export gap is not evidence of a control.
"""

import argparse
import json
import sys
from pathlib import Path


MISSING = object()

SEVERITY_ORDER = {"critical": 0, "high": 1, "medium": 2}

VERDICT_ORDER = {"FAIL": 0, "UNKNOWN": 1, "PASS": 2}


# ---------------------------------------------------------------------------
# Inventory and rule helpers
# ---------------------------------------------------------------------------

def _lookup(inv, dotted):
    current = inv
    for part in str(dotted).split("."):
        if not isinstance(current, dict):
            return MISSING
        if part not in current:
            return MISSING
        current = current[part]
    if current is None:
        return MISSING
    return current


def _norm(value):
    if isinstance(value, str):
        return value.strip().lower()
    return value


def _evaluate(condition, value):
    ctype = condition.get("type")
    expected = condition.get("value")
    if ctype == "equals":
        return _norm(value) == _norm(expected)
    if ctype == "not_equals":
        return _norm(value) != _norm(expected)
    if ctype == "in":
        options = [_norm(item) for item in expected] \
            if isinstance(expected, list) else []
        return _norm(value) in options
    if ctype == "not_in":
        options = [_norm(item) for item in expected] \
            if isinstance(expected, list) else []
        return _norm(value) not in options
    if ctype == "lte":
        return isinstance(value, (int, float)) \
            and isinstance(expected, (int, float)) and value <= expected
    if ctype == "gte":
        return isinstance(value, (int, float)) \
            and isinstance(expected, (int, float)) and value >= expected
    if ctype == "lt":
        return isinstance(value, (int, float)) \
            and isinstance(expected, (int, float)) and value < expected
    if ctype == "gt":
        return isinstance(value, (int, float)) \
            and isinstance(expected, (int, float)) and value > expected
    return False


# ---------------------------------------------------------------------------
# Rule pack loading
# ---------------------------------------------------------------------------

def default_rules_path():
    return Path(__file__).resolve().parent / "rules.json"


def load_rules(path):
    with open(path, "r", encoding="utf-8") as handle:
        pack = json.load(handle)
    if not isinstance(pack, dict):
        raise ValueError("Rule pack top level must be a JSON object.")
    rules = pack.get("rules")
    if not isinstance(rules, list) or not rules:
        raise ValueError("Rule pack carries no rules list.")
    for rule in rules:
        for key in ("id", "area", "title", "severity", "fields",
                    "condition", "remediation"):
            if key not in rule:
                raise ValueError(
                    "Rule %s is missing the %s field."
                    % (rule.get("id", "(no id)"), key))
    return pack


# ---------------------------------------------------------------------------
# Engine
# ---------------------------------------------------------------------------

def evaluate_rule(inv, rule):
    values = []
    missing_fields = []
    for field in rule["fields"]:
        value = _lookup(inv, field)
        if value is MISSING:
            missing_fields.append(field)
        else:
            values.append(value)
    if missing_fields:
        verdict = "UNKNOWN"
        evidence = (
            "%s is missing from the supplied inventory, so the "
            "point cannot be verified. Flagged rather than passed."
            % ", ".join(missing_fields))
    else:
        passed = all(_evaluate(rule["condition"], value)
                     for value in values)
        verdict = "PASS" if passed else "FAIL"
        shown = ", ".join(
            "%s=%s" % (field, json.dumps(value))
            for field, value in zip(rule["fields"], values))
        evidence = "Inventory states %s." % shown
    return {
        "id": rule["id"],
        "area": rule["area"],
        "title": rule["title"],
        "severity": rule["severity"],
        "verdict": verdict,
        "evidence": evidence,
        "remediation": rule["remediation"],
    }


def check_inventory(inv, pack):
    if not isinstance(inv, dict):
        raise ValueError("Top level of the inventory must be a JSON object.")
    return [evaluate_rule(inv, rule) for rule in pack["rules"]]


def summarise(results):
    areas = {}
    for result in results:
        bucket = areas.setdefault(
            result["area"], {"pass": 0, "fail": 0, "unknown": 0})
        bucket[result["verdict"].lower()] += 1
    area_scores = {}
    for area, bucket in areas.items():
        known = bucket["pass"] + bucket["fail"]
        area_scores[area] = {
            "pass": bucket["pass"],
            "fail": bucket["fail"],
            "unknown": bucket["unknown"],
            "total": bucket["pass"] + bucket["fail"] + bucket["unknown"],
            "score_percent": (round(100.0 * bucket["pass"] / known)
                              if known else None),
        }
    total_pass = sum(1 for r in results if r["verdict"] == "PASS")
    total_fail = sum(1 for r in results if r["verdict"] == "FAIL")
    total_unknown = sum(1 for r in results if r["verdict"] == "UNKNOWN")
    known_total = total_pass + total_fail
    overall_percent = (round(100.0 * total_pass / known_total)
                       if known_total else None)
    blocking = any(
        r["verdict"] == "FAIL" and r["severity"] in ("critical", "high")
        for r in results)
    return {
        "areas": area_scores,
        "passed": total_pass,
        "failed": total_fail,
        "unknown": total_unknown,
        "total": len(results),
        "overall_percent": overall_percent,
        "verdict": ("FINDINGS TO CLOSE" if blocking
                    else "POSTURE HOLDS ON SUPPLIED INVENTORY"),
        "blocking_failures": blocking,
    }


def sorted_findings(results):
    findings = [r for r in results if r["verdict"] != "PASS"]
    return sorted(
        findings,
        key=lambda r: (VERDICT_ORDER[r["verdict"]],
                       SEVERITY_ORDER.get(r["severity"], 3),
                       r["id"]))


CAVEAT = ("Verdict covers only the supplied inventory, exactly as "
          "exported. Nothing was probed, scanned or verified live, "
          "and anything the export left out stays unexamined.")


def render_report(results, summary, pack):
    lines = []
    lines.append("Estate posture assessment")
    lines.append("=" * 60)
    lines.append("Rule pack: %s (version %s, updated %s)"
                 % (pack.get("pack_name", "rule pack"),
                    pack.get("pack_version", "unknown"),
                    pack.get("updated", "unknown")))
    lines.append("")
    lines.append("Area scores (pass share of known verdicts):")
    for area, score in summary["areas"].items():
        pct = score["score_percent"]
        shown = ("%d%%" % pct) if pct is not None else "no known verdicts"
        lines.append("  %-42s %s  (%d pass, %d fail, %d unknown)"
                     % (area, shown, score["pass"], score["fail"],
                        score["unknown"]))
    lines.append("")
    overall = summary["overall_percent"]
    lines.append("Overall posture: %s across %d rules "
                 "(%d pass, %d fail, %d unknown)."
                 % (("%d%%" % overall) if overall is not None
                    else "no known verdicts",
                    summary["total"], summary["passed"],
                    summary["failed"], summary["unknown"]))
    lines.append("Overall: %s" % summary["verdict"])
    findings = sorted_findings(results)
    if findings:
        lines.append("")
        lines.append("Findings (failures first, then unknowns):")
        for finding in findings:
            lines.append("  [%s] %s %s (%s, %s)"
                         % (finding["verdict"], finding["id"],
                            finding["title"], finding["area"],
                            finding["severity"]))
            lines.append("        %s" % finding["evidence"])
            lines.append("        Fix: %s" % finding["remediation"])
    lines.append("")
    lines.append(CAVEAT)
    return "\n".join(lines)


def build_json_report(results, summary, pack):
    return {
        "tool": "estate_posture_check",
        "rule_pack": {
            "name": pack.get("pack_name"),
            "version": pack.get("pack_version"),
            "updated": pack.get("updated"),
        },
        "areas": summary["areas"],
        "results": results,
        "findings": sorted_findings(results),
        "score": {
            "passed": summary["passed"],
            "failed": summary["failed"],
            "unknown": summary["unknown"],
            "total": summary["total"],
            "overall_percent": summary["overall_percent"],
        },
        "verdict": summary["verdict"],
        "caveat": CAVEAT,
    }


def load_inventory(path):
    with open(path, "r", encoding="utf-8") as handle:
        data = json.load(handle)
    if not isinstance(data, dict):
        raise ValueError("Top level of the inventory must be a JSON object.")
    return data


def main(argv=None):
    parser = argparse.ArgumentParser(
        description=(
            "Score a supplied estate inventory against the OVIA "
            "rule pack. Local only, non-intrusive; the inventory "
            "is operator-supplied and nothing is verified live."
        )
    )
    parser.add_argument(
        "--inventory",
        dest="inventory",
        default=None,
        help="Path to the operator-supplied inventory JSON file",
    )
    parser.add_argument(
        "inventory_path",
        nargs="?",
        default=None,
        help="Positional alternative to --inventory",
    )
    parser.add_argument(
        "--rules",
        dest="rules",
        default=None,
        help="Path to the rule pack JSON (default: rules.json "
             "beside this tool)",
    )
    parser.add_argument(
        "--json",
        dest="json_output",
        action="store_true",
        help="Print the report as JSON",
    )
    args = parser.parse_args(argv)

    path = args.inventory or args.inventory_path
    if not path:
        parser.print_help(sys.stderr)
        print("\nSupply an inventory file: --inventory path/to/inventory.json",
              file=sys.stderr)
        return 2

    rules_path = args.rules or str(default_rules_path())
    try:
        pack = load_rules(rules_path)
        inv = load_inventory(path)
        results = check_inventory(inv, pack)
    except (ValueError, OSError, json.JSONDecodeError) as exc:
        print("Error: %s" % exc, file=sys.stderr)
        return 2

    summary = summarise(results)
    if args.json_output:
        print(json.dumps(build_json_report(results, summary, pack),
                         indent=2))
    else:
        print(render_report(results, summary, pack))
    return 1 if summary["blocking_failures"] else 0


if __name__ == "__main__":
    sys.exit(main())
