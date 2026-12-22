# Estate Posture Check, un original OVIA

Évaluez la posture de sécurité d'un parc entier à partir d'un inventaire fourni par l'opérateur : identité, actualité des correctifs, exposition réseau, CI/CD, cryptographie et agents IA en une seule exécution, contre un pack de règles versionné. Local, hors ligne, non intrusif : rien n'est sondé, rien n'est scanné en direct, et rien de ce qui est fourni au vérificateur ne quitte la machine.

Exemple de sortie, sur l'exemple de parc faible fourni (tronqué) :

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

Exécution : `python3 estate_posture_check.py --inventory samples/estate-weak.json`

## OVIA Inc Studio Lab

OVIA est un studio et un laboratoire qui conçoit, construit et exploite la technologie pour tout le monde, dans tout domaine : des systèmes qui répondent, apprennent, créent, immergent, sécurisent et durent, le tout géré de bout en bout.

Ce dépôt contient le vérificateur de posture de parc, l'Évaluation sous forme de produit : les vérifications vivent dans un pack de règles versionné placé à côté du moteur, de sorte que les packs mis à jour arrivent à mesure que de nouveaux critiques et contrôles apparaissent, et le moteur lui-même ne change jamais. L'inventaire est exporté et fourni par l'opérateur ; le vérificateur ne vérifie rien en direct, ne sonde aucun hôte et n'ouvre aucune connexion réseau.

Ce vérificateur est la porte d'entrée gratuite. La couverture de parc sous licence, avec des versions mises à jour et un triage sur un parc complet, est la couche payante qui se trouve derrière.

## Histoire

Les onze vérificateurs qui précèdent celui-ci répondent chacun à une seule surface : un bulletin, un protocole, un pipeline. Ce douzième lit le parc entier d'un coup. Il a été construit le 22 décembre 2026 comme un outil d'évaluation vendable, continuellement mis à jour et non intrusif : un opérateur exporte un inventaire du parc, le vérificateur le note contre le Pack de règles 1.0.0, 24 règles, quatre par domaine sur six domaines, et imprime les constats avec le correctif pour chacun. L'ancrage du pack suit des cas que la flotte couvre déjà, l'actualité des correctifs des passerelles de bordure et le MFA sur l'accès distant, tirés des travaux NetScaler et Check Point entre autres. Un champ absent de l'inventaire renvoie UNKNOWN pour sa règle, jamais un succès, parce qu'un trou d'export n'est pas une preuve de contrôle.

Une évaluation de posture locale, hors ligne et non intrusive pour un parc entier : identité, actualité des correctifs, exposition réseau, CI/CD, cryptographie et agents IA en une seule exécution. Python 3, bibliothèque standard uniquement, aucun accès réseau. Rien de ce qui est fourni au vérificateur ne quitte la machine.

**L'inventaire est exporté et fourni par l'opérateur.** Un opérateur exporte ou assemble un inventaire JSON de son propre parc — paramètres d'identité, état des correctifs, exposition réseau, paramètres de pipeline, état cryptographique, contrôles des agents — et remet le fichier au vérificateur. Le vérificateur ne vérifie rien en direct : aucun scan, aucune sonde, aucun appel d'API, aucun usage d'identifiants. Chaque verdict décrit l'inventaire fourni, exactement comme fourni, et rien au-delà.

## Non intrusif par conception

- **Lecture seule.** Le vérificateur lit un fichier d'inventaire et un fichier de pack de règles, et imprime un rapport. Il n'écrit rien, ne change rien et ne touche aucun système en direct.
- **Aucun réseau, aucun sous-processus.** La source ne contient aucun module réseau ni de lancement de processus, et un test garde le vérifie à chaque exécution de la suite de tests.
- **Aucune exploitation, jamais.** Il n'y a ni sonde, ni charge, ni voie d'exploitation dans l'outil. La posture vient des propres registres de l'opérateur, pas d'un contact avec le parc.
- **Inconnus honnêtes.** Un champ absent de l'inventaire renvoie UNKNOWN pour sa règle — jamais un succès — parce qu'un trou d'export n'est pas une preuve de contrôle.

## Continuellement mis à jour : le modèle du pack de règles

Les vérifications ne vivent pas dans le code. Elles vivent dans `rules.json`, un pack de règles versionné qui se place à côté du moteur et porte ses propres champs `pack_version` et `updated`, avec un `CHANGELOG.md` qui consigne chaque version.

- OVIA publie des packs mis à jour à mesure que de nouveaux critiques et contrôles arrivent : une nouvelle règle, un seuil resserré, une condition corrigée.
- L'outil n'appelle jamais la maison. Rien n'est récupéré, vérifié ou mis à jour automatiquement.
- L'opérateur applique une mise à jour en plaçant le nouveau fichier `rules.json` à côté de l'outil, localement. Le moteur charge le pack qui s'y trouve, de sorte que la mise à jour prend effet à l'exécution suivante, sans changement de code et sans réinstallation.
- Un pack différent peut être fourni à chaque exécution avec `--rules`.

La version et la date du pack s'impriment en tête de chaque rapport, de sorte qu'un rapport nomme toujours la norme contre laquelle il a été noté.

## Usage

```bash
python3 estate_posture_check.py --inventory path/to/inventory.json
python3 estate_posture_check.py path/to/inventory.json
python3 estate_posture_check.py --inventory path/to/inventory.json --json
python3 estate_posture_check.py --inventory path/to/inventory.json --rules path/to/rules.json
```

Des exemples commentés sont fournis dans `samples/` :

```bash
python3 estate_posture_check.py --inventory samples/estate-hardened.json
python3 estate_posture_check.py --inventory samples/estate-weak.json
python3 estate_posture_check.py --inventory samples/estate-partial.json
```

Codes de sortie : `1` lorsqu'un FAIL critique ou élevé existe, `0` sinon, `2` en cas d'erreur d'usage ou d'entrée. Avec `--json`, le rapport s'imprime en JSON analysable avec les résultats par règle, les scores par domaine, la liste des constats (FAIL d'abord, puis UNKNOWN), le score et le verdict.

## Verdicts attendus sur les exemples

- **estate-hardened.json** — chaque champ présent, chaque valeur réussie. 24 PASS, 0 FAIL, 0 UNKNOWN ; chaque domaine à 100 % ; posture globale 100 % ; verdict POSTURE HOLDS ON SUPPLIED INVENTORY ; code de sortie `0`.
- **estate-weak.json** — chaque champ présent, chaque valeur en échec. 0 PASS, 24 FAIL, 0 UNKNOWN ; chaque domaine à 0 % ; posture globale 0 % ; verdict FINDINGS TO CLOSE ; code de sortie `1`.
- **estate-partial.json** — un export partiel : la section CI/CD est absente et plusieurs autres champs manquent. 11 PASS, 0 FAIL, 13 UNKNOWN ; les domaines avec des verdicts connus notent 100 % du connu, CI/CD and Supply Chain ne rapporte aucun verdict connu ; verdict POSTURE HOLDS ON SUPPLIED INVENTORY sur le registre connu, avec les 13 inconnus listés comme constats à fermer en complétant l'export ; code de sortie `0`.

## Schéma d'inventaire

Le niveau supérieur est un objet JSON avec six sections. Chaque règle lit des champs simples par chemin pointé (par exemple `identity.mfa_on_remote_access`) ; un champ absent renvoie UNKNOWN pour sa règle.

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

Notes de champ :

- `patch.edge_gateway_patch_status` — `current` lorsque les passerelles de bordure (NetScaler, Check Point et pairs) sont sur la version corrigée courante du fournisseur, autre chose sinon.
- `network.router_firmware_status` — `current` sur une ligne de micrologiciel et de pilote courante et prise en charge.
- `crypto.key_exchange_state` — `ml-kem`, `hybrid`, `x25519-mlkem768` ou `pq-ready` réussissent ; un état purement classique comme `classical` échoue.
- `crypto.min_tls_version` — la chaîne `"1.2"` ou `"1.3"`.
- Les champs de jours et de pourcentages sont des nombres simples, lus exactement comme fournis.

## Les 24 règles (pack 1.0.0)

Quatre règles par domaine. Chaque règle porte une gravité (critique, élevée ou moyenne) et un correctif d'une ligne qui s'imprime avec chaque constat.

**Identity and Access** — IA-01 MFA requis pour tous les utilisateurs (critique) ; IA-02 MFA appliqué sur l'accès distant et les passerelles (critique) ; IA-03 SSO appliqué (élevée) ; IA-04 revue des comptes privilégiés sous 90 jours (élevée).

**Patch and Vulnerability Currency** — PV-01 actualité des correctifs des passerelles de bordure à jour (critique) ; PV-02 correctifs critiques sous 14 jours (élevée) ; PV-03 au moins 95 pour cent des serveurs corrigés sous 30 jours (élevée) ; PV-04 scan de vulnérabilités au moins tous les 30 jours (moyenne).

**Network and Remote Exposure** — NR-01 aucun RDP exposé directement à Internet (critique) ; NR-02 micrologiciel des routeurs et points d'accès à jour (élevée) ; NR-03 interfaces de gestion non exposées à Internet (élevée) ; NR-04 segmentation du réseau interne en place (moyenne).

**CI/CD and Supply Chain** — CI-01 protection de branche appliquée sur les chemins de publication (élevée) ; CI-02 aucun jeton CI à portée large présent (élevée) ; CI-03 actions tierces épinglées à un SHA de commit complet (moyenne) ; CI-04 secrets CI renouvelés sous 90 jours (moyenne).

**Cryptography and Post-Quantum Readiness** — PQ-01 échange de clés prêt ML-KEM ou hybride (élevée) ; PQ-02 aucune racine de confiance P-256 seule non consignée (moyenne) ; PQ-03 TLS minimum 1.2 (élevée) ; PQ-04 inventaire des certificats revu sous 90 jours (moyenne).

**AI Agents and Automation** — AI-01 compétences d'agents tierces vérifiées avant installation (élevée) ; AI-02 permissions des agents limitées à la tâche (élevée) ; AI-03 journalisation de l'activité des agents activée (moyenne) ; AI-04 approbation humaine requise pour les actions destructrices des agents (critique).

## Verdicts et score

Chaque domaine note la part de succès de ses verdicts connus (PASS sur PASS plus FAIL ; UNKNOWN ne compte jamais comme un succès et n'entre jamais dans la part). La ligne de posture globale applique le même calcul sur les 24 règles. Le rapport se ferme sur l'un des deux verdicts :

- **POSTURE HOLDS ON SUPPLIED INVENTORY** — aucun FAIL critique ni élevé. Les FAIL moyens et les UNKNOWN s'impriment quand même en entier.
- **FINDINGS TO CLOSE** — au moins un FAIL critique ou élevé, listé en entier avec son correctif.

La réserve s'imprime avec chaque rapport : le verdict ne couvre que l'inventaire fourni, et rien n'a été sondé, scanné ou vérifié en direct.

## Limites documentées

- **Données fournies seulement.** Des données d'export erronées ou périmées produisent un verdict erroné ou périmé, et tout ce que l'export a omis reste inexaminé, affiché comme UNKNOWN.
- **Posture, pas détection.** Le vérificateur ne peut voir ni une compromission active, ni une session en direct, ni un comportement d'exécution. Un verdict qui tient n'est pas une preuve qu'aucun incident n'est en cours.
- **L'actualité du pack est l'étape de l'opérateur.** L'outil ne récupère jamais de mises à jour. Un rapport n'est actuel qu'à hauteur du pack placé à côté de l'outil ; la version du pack s'imprime sur chaque rapport, de sorte que l'obsolescence est visible, jamais cachée.
- **Les seuils vivent dans le pack.** 90 jours, 14 jours, 95 pour cent et le reste sont des valeurs du pack, énoncées dans `rules.json`, pas enfouies dans le code. Une norme maison plus serrée est une modification du pack, pas du code.

## Tests

Des tests unitaires hors ligne couvrent les verdicts du moteur sur les trois exemples, la règle UNKNOWN-jamais-un-succès, le chargement du pack de règles y compris un pack modifié échangé qui change un verdict, les codes de sortie, la sortie JSON, et un test garde qui vérifie que la source du vérificateur ne contient aucun module réseau ni de lancement de processus :

```bash
python3 -m unittest test_estate_posture_check -v
```

Des questions ?

## La flotte de vérificateurs

Douze vérificateurs à but unique, chacun gratuit à exécuter et à lire, chacun la porte d'entrée d'une revue OVIA gérée :

- [agent-skill-vet](https://github.com/Oviainc/agent-skill-vet-ovia-inc) : vérifier une compétence d'agent avant installation, sans l'exécuter.
- [java4shell-check](https://github.com/Oviainc/java4shell-check-ovia-inc) : trouver l'exposition Log4Shell dans les parcs Java.
- [sam-mcp-check](https://github.com/Oviainc/sam-mcp-check-ovia-inc) : vérifier une configuration de serveur MCP avant qu'on lui fasse confiance.
- [fuxa-check](https://github.com/Oviainc/fuxa-check-ovia-inc) : vérifier un déploiement SCADA FUXA pour ses surfaces exposées.
- [gt13-checkpoint-check](https://github.com/Oviainc/gt13-checkpoint-check-ovia-inc) : vérifier la posture des passerelles Check Point.
- [nfs2root-check](https://github.com/Oviainc/nfs2root-check-ovia-inc) : trouver les exports NFS qui livrent root.
- [checkout-skimmer-scan](https://github.com/Oviainc/checkout-skimmer-scan-ovia-inc) : scanner une page de paiement pour les injections de skimmer.
- [cicd-posture-check](https://github.com/Oviainc/cicd-posture-check-ovia-inc) : vérifier la posture des pipelines CI/CD.
- [pqc-inventory-check](https://github.com/Oviainc/pqc-inventory-check-ovia-inc) : inventorier la cryptographie pour le passage post-quantique.
- [router-exposure-check](https://github.com/Oviainc/router-exposure-check-ovia-inc) : vérifier l'exposition des routeurs depuis l'extérieur.
- [netscaler-check](https://github.com/Oviainc/netscaler-check-ovia-inc) : vérifier la posture NetScaler contre les avis courants.
- [estate-posture-check](https://github.com/Oviainc/estate-posture-check-ovia-inc) : noter la posture d'un parc entier à partir d'un inventaire fourni par l'opérateur.

## Licence

Licence : gratuit à exécuter et à lire. Toute personne peut télécharger, exécuter et lire cet outil, y compris au sein d'une entreprise, sans frais. La redistribution, la revente, l'hébergement en tant que service et l'intégration dans un produit payant requièrent une licence écrite d'OVIA. La couverture de parc sous licence, les versions mises à jour et le triage sur l'ensemble d'un parc sont payants. Copyright OVIA. Tous les autres droits réservés.
