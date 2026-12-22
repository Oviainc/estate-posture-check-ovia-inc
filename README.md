# Estate Posture Check, an OVIA original

Score a whole estate's security posture from an operator-supplied inventory: identity, patch currency, network exposure, CI/CD, cryptography and AI agents in one run, against a versioned rule pack. Local, offline, non-intrusive: nothing is probed, nothing is scanned live, and nothing supplied to the checker leaves the machine.

Sample output, on the bundled weak estate sample (trimmed):

```text
Estate posture assessment
============================================================
Rule pack: OVIA Estate Posture Rule Pack (version 1.0.0, updated 2026-12-22)

Area scores (pass share of known verdicts):
  Identity and Access                        0%  (0 pass, 4 fail, 0 unknown)
  Patch and Vulnerability Currency           0%  (0 pass, 4 fail, 0 unknown)
  Network and Remote Exposure                0%  (0 pass, 4 fail, 0 unknown)
  CI/CD and Supply Chain                     0%  (0 pass, 4 fail, 0 unknown)
  Cryptography and Post-Quantum Readiness    0%  (0 pass, 4 fail, 0 unknown)
  AI Agents and Automation                   0%  (0 pass, 4 fail, 0 unknown)

Overall posture: 0% across 24 rules (0 pass, 24 fail, 0 unknown).
Overall: FINDINGS TO CLOSE
```

Run it: `python3 estate_posture_check.py --inventory samples/estate-weak.json`

## OVIA Inc Studio Lab

OVIA is a studio and a lab that designs, builds and runs technology for anyone, in any domain: systems that answer, learn, create, immerse, secure and last, all of it managed end to end.

This repository carries the estate posture checker, the Assessment in product form: the checks live in a versioned rule pack beside the engine, so updated packs land as new criticals and controls appear and the engine itself never changes. The inventory is exported and supplied by the operator; the checker verifies nothing live, probes no host and opens no network connection.

This checker is the free front door. Licensed estate coverage, with updated builds and triage across a full estate, is the paid layer behind it.

## Story

The eleven checkers ahead of this one each answer a single surface: one bulletin, one protocol, one pipeline. This twelfth reads the whole estate at once. It was built on December 22, 2026 as a sellable, continually updated, non-intrusive assessment tool: an operator exports an inventory of the estate, the checker scores it against Rule Pack 1.0.0, 24 rules, four per area across six areas, and prints findings with the fix for each one. The pack's grounding follows cases the fleet already covers, edge gateway patch currency and MFA on remote access from the NetScaler and Check Point work among them. A field missing from the inventory returns UNKNOWN for its rule, never a pass, because an export gap is not evidence of a control.


A local, offline, non-intrusive posture assessment for a whole
estate: identity, patch currency, network exposure, CI/CD,
cryptography and AI agents in one run. Python 3, standard
library only, no network access. Nothing supplied to the
checker leaves the machine.

**The inventory is operator-exported and operator-supplied.**
An operator exports or assembles a JSON inventory of the
operator's own estate — identity settings, patch state, network
exposure, pipeline settings, crypto state, agent controls —
and hands the file to the checker. The checker verifies
nothing live: no scanning, no probing, no API calls, no
credential use. Every verdict describes the supplied
inventory, exactly as supplied, and nothing beyond it.

## Non-intrusive by design

- **Read-only.** The checker reads one inventory file and one
  rule pack file, and prints a report. It writes nothing,
  changes nothing and touches no live system.
- **No network, no subprocess.** The source carries no network
  or process-spawning modules, and a guard test asserts that on
  every run of the test suite.
- **No exploitation, ever.** There is no probe, payload or
  exploit path in the tool. Posture comes from the operator's
  own records, not from touching the estate.
- **Honest unknowns.** A field missing from the inventory
  returns UNKNOWN for its rule — never a pass — because an
  export gap is not evidence of a control.

## Continually updated: the rule pack model

The checks do not live in the code. They live in
`rules.json`, a versioned rule pack that sits beside the
engine and carries its own `pack_version` and `updated`
fields, with a `CHANGELOG.md` recording every release.

- OVIA issues updated packs as new criticals and controls
  land: a new rule, a tightened threshold, a corrected
  condition.
- The tool never phones home. Nothing is fetched, checked or
  updated automatically.
- The operator applies an update by placing the new
  `rules.json` file beside the tool, locally. The engine loads
  whatever pack sits there, so the update takes effect on the
  next run with no code change and no reinstall.
- A different pack can be supplied per run with `--rules`.

The pack version and date print at the top of every report, so
a report always names the standard it was scored against.

## Usage

```bash
python3 estate_posture_check.py --inventory path/to/inventory.json
python3 estate_posture_check.py path/to/inventory.json
python3 estate_posture_check.py --inventory path/to/inventory.json --json
python3 estate_posture_check.py --inventory path/to/inventory.json --rules path/to/rules.json
```

Worked examples ship in `samples/`:

```bash
python3 estate_posture_check.py --inventory samples/estate-hardened.json
python3 estate_posture_check.py --inventory samples/estate-weak.json
python3 estate_posture_check.py --inventory samples/estate-partial.json
```

Exit codes: `1` when any critical or high FAIL exists, `0`
otherwise, `2` on a usage or input error. With `--json`, the
report prints as parseable JSON with per-rule results, per-area
scores, the findings list (FAIL first, then UNKNOWN), the
score and the verdict.

## Expected verdicts on the samples

- **estate-hardened.json** — every field present, every value
  passing. 24 PASS, 0 FAIL, 0 UNKNOWN; every area at 100%;
  overall posture 100%; verdict POSTURE HOLDS ON SUPPLIED
  INVENTORY; exit code `0`.
- **estate-weak.json** — every field present, every value
  failing. 0 PASS, 24 FAIL, 0 UNKNOWN; every area at 0%;
  overall posture 0%; verdict FINDINGS TO CLOSE; exit
  code `1`.
- **estate-partial.json** — a partial export: the CI/CD
  section is absent and several other fields are missing.
  11 PASS, 0 FAIL, 13 UNKNOWN; areas with known verdicts score
  100% of known, CI/CD and Supply Chain reports no known
  verdicts; verdict POSTURE HOLDS ON SUPPLIED INVENTORY on the
  known record, with the 13 unknowns listed as findings to
  close by completing the export; exit code `0`.

## Inventory schema

Top level is one JSON object with six sections. Every rule
reads plain fields by dotted path (for example
`identity.mfa_on_remote_access`); a missing field returns
UNKNOWN for its rule.

```json
{
  "identity": {
    "mfa_required_all_users": true,
    "mfa_on_remote_access": true,
    "sso_enforced": true,
    "privileged_review_days": 30
  },
  "patch": {
    "edge_gateway_patch_status": "current",
    "critical_patch_sla_days": 7,
    "servers_patched_within_30_days_percent": 98,
    "vuln_scan_interval_days": 14
  },
  "network": {
    "rdp_exposed_to_internet": false,
    "router_firmware_status": "current",
    "management_interfaces_exposed": false,
    "internal_segmentation": true
  },
  "cicd": {
    "branch_protection_enforced": true,
    "broad_token_scopes_present": false,
    "actions_pinned_to_sha": true,
    "secret_rotation_days": 45
  },
  "crypto": {
    "key_exchange_state": "hybrid",
    "p256_only_roots_present": false,
    "min_tls_version": "1.3",
    "certificate_inventory_days": 30
  },
  "ai": {
    "third_party_skills_vetted": true,
    "agent_permissions_scoped": true,
    "agent_activity_logging": true,
    "human_approval_for_destructive_actions": true
  }
}
```

Field notes:

- `patch.edge_gateway_patch_status` — `current` when edge
  gateways (NetScaler, Check Point and peers) sit on the
  vendor's current fixed build, anything else otherwise.
- `network.router_firmware_status` — `current` on a current
  supported firmware and driver line.
- `crypto.key_exchange_state` — `ml-kem`, `hybrid`,
  `x25519-mlkem768` or `pq-ready` pass; a classical-only state
  such as `classical` fails.
- `crypto.min_tls_version` — the string `"1.2"` or `"1.3"`.
- Day and percent fields are plain numbers, read exactly as
  supplied.

## The 24 rules (pack 1.0.0)

Four rules per area. Each rule carries a severity (critical,
high or medium) and a one-line remediation that prints with
every finding.

**Identity and Access** — IA-01 MFA required for all users
(critical); IA-02 MFA enforced on remote access and gateways
(critical); IA-03 SSO enforced (high); IA-04 privileged
account review within 90 days (high).

**Patch and Vulnerability Currency** — PV-01 edge gateway
patch currency current (critical); PV-02 critical patches
within 14 days (high); PV-03 at least 95 percent of servers
patched within 30 days (high); PV-04 vulnerability scan at
least every 30 days (medium).

**Network and Remote Exposure** — NR-01 no RDP exposed
directly to the internet (critical); NR-02 router and access
point firmware current (high); NR-03 management interfaces
not exposed to the internet (high); NR-04 internal network
segmentation in place (medium).

**CI/CD and Supply Chain** — CI-01 branch protection enforced
on release paths (high); CI-02 no broad-scope CI tokens
present (high); CI-03 third-party actions pinned to a full
commit SHA (medium); CI-04 CI secrets rotated within 90 days
(medium).

**Cryptography and Post-Quantum Readiness** — PQ-01 key
exchange ML-KEM ready or hybrid (high); PQ-02 no P-256-only
trust roots unrecorded (medium); PQ-03 minimum TLS 1.2
(high); PQ-04 certificate inventory reviewed within 90 days
(medium).

**AI Agents and Automation** — AI-01 third-party agent skills
vetted before install (high); AI-02 agent permissions scoped
to the task (high); AI-03 agent activity logging enabled
(medium); AI-04 human approval required for destructive agent
actions (critical).

## Verdicts and score

Each area scores as the pass share of its known verdicts
(PASS over PASS plus FAIL; UNKNOWN never counts as a pass and
never enters the share). The overall posture line applies the
same math across all 24 rules. The report closes with one of
two verdicts:

- **POSTURE HOLDS ON SUPPLIED INVENTORY** — no critical and
  no high FAIL. Medium FAILs and UNKNOWNs still print in full.
- **FINDINGS TO CLOSE** — at least one critical or high FAIL,
  listed in full with its remediation.

The caveat prints with every report: the verdict covers only
the supplied inventory, and nothing was probed, scanned or
verified live.

## Documented limits

- **Supplied data only.** Wrong or stale export data produces
  a wrong or stale verdict, and anything the export left out
  stays unexamined, shown as UNKNOWN.
- **Posture, not detection.** The checker cannot see an active
  compromise, a live session or runtime behaviour. A holding
  verdict is not evidence that no incident is under way.
- **Pack currency is the operator's step.** The tool never
  fetches updates. A report is only as current as the pack
  beside the tool; the pack version prints on every report so
  staleness is visible, never hidden.
- **Thresholds live in the pack.** 90 days, 14 days, 95
  percent and the rest are pack values, stated in
  `rules.json`, not buried in code. A tighter house standard
  is a pack edit, not a code change.

## Tests

Offline unit tests cover engine verdicts on all three samples,
the UNKNOWN-never-pass rule, rule-pack loading including a
swapped-in modified pack changing a verdict, exit codes, JSON
output, and a guard test asserting the checker source carries
no network or process-spawning modules:

```bash
python3 -m unittest test_estate_posture_check -v
```

Got questions?

## The checker fleet

Twelve single-purpose checkers, each one free to run and read, each one the front door of a managed OVIA review:

- [agent-skill-vet](https://github.com/Oviainc/agent-skill-vet-ovia-inc): vet an agent skill before install, without running it.
- [java4shell-check](https://github.com/Oviainc/java4shell-check-ovia-inc): find Log4Shell exposure in Java estates.
- [sam-mcp-check](https://github.com/Oviainc/sam-mcp-check-ovia-inc): check an MCP server configuration before it is trusted.
- [fuxa-check](https://github.com/Oviainc/fuxa-check-ovia-inc): check a FUXA SCADA deployment for exposed surfaces.
- [gt13-checkpoint-check](https://github.com/Oviainc/gt13-checkpoint-check-ovia-inc): check Check Point gateway posture.
- [nfs2root-check](https://github.com/Oviainc/nfs2root-check-ovia-inc): find NFS exports that hand out root.
- [checkout-skimmer-scan](https://github.com/Oviainc/checkout-skimmer-scan-ovia-inc): scan a checkout page for skimmer injections.
- [cicd-posture-check](https://github.com/Oviainc/cicd-posture-check-ovia-inc): check CI/CD pipeline posture.
- [pqc-inventory-check](https://github.com/Oviainc/pqc-inventory-check-ovia-inc): inventory cryptography for the post-quantum move.
- [router-exposure-check](https://github.com/Oviainc/router-exposure-check-ovia-inc): check router exposure from the outside.
- [netscaler-check](https://github.com/Oviainc/netscaler-check-ovia-inc): check NetScaler posture against current advisories.
- [estate-posture-check](https://github.com/Oviainc/estate-posture-check-ovia-inc): score a whole estate's posture from an operator-supplied inventory.

Licensing: Free to run and read. Anyone may download, run and read this checker, including inside a company, at no charge. Redistribution, resale, hosting as a service, and embedding in a paid product need a written OVIA licence. Licensed estate coverage, updated builds and triage across a full estate are paid. Copyright OVIA. All other rights reserved.
