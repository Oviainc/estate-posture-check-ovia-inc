# Rule Pack Changelog

The rule pack (rules.json) is versioned separately from the
engine. An entry lands here with every pack release, newest
first. The engine reads whichever pack sits beside it, so a new
pack takes effect the moment the file is replaced — no code
change, no reinstall.

## 1.0.0 — 2026-12-22

Initial pack: 24 rules, four per area across six areas
(Identity and Access; Patch and Vulnerability Currency; Network
and Remote Exposure; CI/CD and Supply Chain; Cryptography and
Post-Quantum Readiness; AI Agents and Automation).

Grounding for the first release:

- Edge gateway patch currency and MFA on remote access follow
  the NetScaler (CTX697305) and Check Point SmartConsole cases
  the fleet already covers.
- CI token scope, branch protection, action pinning and secret
  rotation follow the CI/CD posture checker evidence model.
- Key exchange state (P-256-only roots against ML-KEM and hybrid
  readiness) follows the post-quantum inventory checker.
- Router firmware currency follows the MediaTek mt_wifi case;
  the fixed path is a current driver line (mt76 via OpenWrt).
- Third-party agent skill vetting follows the agent skill vet
  checker evidence model.
