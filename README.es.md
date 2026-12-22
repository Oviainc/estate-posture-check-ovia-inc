# Estate Posture Check, un original de OVIA

Puntúe la postura de seguridad de todo un parque a partir de un inventario suministrado por el operador: identidad, actualidad de parches, exposición de red, CI/CD, criptografía y agentes de IA en una sola ejecución, contra un paquete de reglas versionado. Local, sin conexión, no intrusivo: no se sondea nada, no se escanea nada en vivo, y nada de lo suministrado al verificador sale de la máquina.

Salida de ejemplo, sobre el ejemplo de parque débil incluido (recortada):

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

Ejecución: `python3 estate_posture_check.py --inventory samples/estate-weak.json`

## OVIA Inc Studio Lab

OVIA es un estudio y un laboratorio que diseña, construye y opera tecnología para cualquier persona, en cualquier dominio: sistemas que responden, aprenden, crean, sumergen, protegen y duran, todo gestionado de principio a fin.

Este repositorio contiene el verificador de postura de parque, la Evaluación en forma de producto: las comprobaciones viven en un paquete de reglas versionado junto al motor, de modo que los paquetes actualizados llegan a medida que aparecen nuevos críticos y controles, y el motor en sí nunca cambia. El inventario lo exporta y lo suministra el operador; el verificador no verifica nada en vivo, no sondea ningún host y no abre ninguna conexión de red.

Este verificador es la puerta de entrada gratuita. La cobertura de parque bajo licencia, con versiones actualizadas y clasificación en todo un parque, es la capa de pago que está detrás.

## Historia

Los once verificadores anteriores a este responden cada uno a una sola superficie: un boletín, un protocolo, una canalización. Este duodécimo lee el parque entero de una vez. Se construyó el 22 de diciembre de 2026 como una herramienta de evaluación vendible, actualizada continuamente y no intrusiva: un operador exporta un inventario del parque, el verificador lo puntúa contra el Paquete de reglas 1.0.0, 24 reglas, cuatro por área en seis áreas, e imprime los hallazgos con la corrección de cada uno. La base del paquete sigue casos que la flota ya cubre, la actualidad de parches de las pasarelas perimetrales y el MFA en el acceso remoto, tomados de los trabajos de NetScaler y Check Point entre otros. Un campo ausente del inventario devuelve UNKNOWN para su regla, nunca un aprobado, porque un hueco de exportación no es evidencia de un control.

Una evaluación de postura local, sin conexión y no intrusiva para todo un parque: identidad, actualidad de parches, exposición de red, CI/CD, criptografía y agentes de IA en una sola ejecución. Python 3, solo biblioteca estándar, sin acceso a la red. Nada de lo suministrado al verificador sale de la máquina.

**El inventario lo exporta y lo suministra el operador.** Un operador exporta o reúne un inventario JSON de su propio parque — ajustes de identidad, estado de parches, exposición de red, ajustes de canalización, estado criptográfico, controles de agentes — y entrega el archivo al verificador. El verificador no verifica nada en vivo: sin escaneo, sin sondeo, sin llamadas a API, sin uso de credenciales. Cada veredicto describe el inventario suministrado, exactamente como fue suministrado, y nada más allá.

## No intrusivo por diseño

- **Solo lectura.** El verificador lee un archivo de inventario y un archivo de paquete de reglas, e imprime un informe. No escribe nada, no cambia nada y no toca ningún sistema en vivo.
- **Sin red, sin subprocesos.** El código fuente no contiene módulos de red ni de lanzamiento de procesos, y una prueba de guarda lo verifica en cada ejecución de la suite de pruebas.
- **Sin explotación, nunca.** No hay sondeo, carga ni vía de explotación en la herramienta. La postura procede de los propios registros del operador, no de tocar el parque.
- **Desconocidos honestos.** Un campo ausente del inventario devuelve UNKNOWN para su regla — nunca un aprobado — porque un hueco de exportación no es evidencia de un control.

## Actualizado continuamente: el modelo del paquete de reglas

Las comprobaciones no viven en el código. Viven en `rules.json`, un paquete de reglas versionado que se sitúa junto al motor y lleva sus propios campos `pack_version` y `updated`, con un `CHANGELOG.md` que registra cada versión.

- OVIA emite paquetes actualizados a medida que llegan nuevos críticos y controles: una regla nueva, un umbral más estricto, una condición corregida.
- La herramienta nunca llama a casa. Nada se descarga, se comprueba ni se actualiza automáticamente.
- El operador aplica una actualización colocando el nuevo archivo `rules.json` junto a la herramienta, localmente. El motor carga el paquete que esté allí, de modo que la actualización surte efecto en la siguiente ejecución sin cambio de código ni reinstalación.
- Se puede suministrar un paquete distinto por ejecución con `--rules`.

La versión y la fecha del paquete se imprimen al inicio de cada informe, de modo que un informe siempre nombra la norma contra la que fue puntuado.

## Uso

```bash
python3 estate_posture_check.py --inventory path/to/inventory.json
python3 estate_posture_check.py path/to/inventory.json
python3 estate_posture_check.py --inventory path/to/inventory.json --json
python3 estate_posture_check.py --inventory path/to/inventory.json --rules path/to/rules.json
```

Los ejemplos resueltos se incluyen en `samples/`:

```bash
python3 estate_posture_check.py --inventory samples/estate-hardened.json
python3 estate_posture_check.py --inventory samples/estate-weak.json
python3 estate_posture_check.py --inventory samples/estate-partial.json
```

Códigos de salida: `1` cuando existe algún FAIL crítico o alto, `0` en caso contrario, `2` ante un error de uso o de entrada. Con `--json`, el informe se imprime como JSON analizable con resultados por regla, puntuaciones por área, la lista de hallazgos (FAIL primero, luego UNKNOWN), la puntuación y el veredicto.

## Veredictos esperados en los ejemplos

- **estate-hardened.json** — cada campo presente, cada valor aprobado. 24 PASS, 0 FAIL, 0 UNKNOWN; cada área al 100%; postura global 100%; veredicto POSTURE HOLDS ON SUPPLIED INVENTORY; código de salida `0`.
- **estate-weak.json** — cada campo presente, cada valor en fallo. 0 PASS, 24 FAIL, 0 UNKNOWN; cada área al 0%; postura global 0%; veredicto FINDINGS TO CLOSE; código de salida `1`.
- **estate-partial.json** — una exportación parcial: la sección CI/CD está ausente y faltan varios otros campos. 11 PASS, 0 FAIL, 13 UNKNOWN; las áreas con veredictos conocidos puntúan el 100% de lo conocido, CI/CD and Supply Chain no reporta veredictos conocidos; veredicto POSTURE HOLDS ON SUPPLIED INVENTORY sobre el registro conocido, con los 13 desconocidos listados como hallazgos a cerrar completando la exportación; código de salida `0`.

## Esquema del inventario

El nivel superior es un objeto JSON con seis secciones. Cada regla lee campos simples por ruta con puntos (por ejemplo `identity.mfa_on_remote_access`); un campo ausente devuelve UNKNOWN para su regla.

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

Notas de campo:

- `patch.edge_gateway_patch_status` — `current` cuando las pasarelas perimetrales (NetScaler, Check Point y pares) están en la versión corregida actual del proveedor, cualquier otra cosa en caso contrario.
- `network.router_firmware_status` — `current` en una línea de firmware y controlador actual y compatible.
- `crypto.key_exchange_state` — `ml-kem`, `hybrid`, `x25519-mlkem768` o `pq-ready` aprueban; un estado solo clásico como `classical` falla.
- `crypto.min_tls_version` — la cadena `"1.2"` o `"1.3"`.
- Los campos de días y porcentajes son números simples, leídos exactamente como se suministran.

## Las 24 reglas (paquete 1.0.0)

Cuatro reglas por área. Cada regla lleva una severidad (crítica, alta o media) y una corrección de una línea que se imprime con cada hallazgo.

**Identity and Access** — IA-01 MFA requerido para todos los usuarios (crítica); IA-02 MFA aplicado en el acceso remoto y las pasarelas (crítica); IA-03 SSO aplicado (alta); IA-04 revisión de cuentas privilegiadas en 90 días (alta).

**Patch and Vulnerability Currency** — PV-01 actualidad de parches de las pasarelas perimetrales al día (crítica); PV-02 parches críticos en 14 días (alta); PV-03 al menos el 95 por ciento de los servidores parcheados en 30 días (alta); PV-04 escaneo de vulnerabilidades al menos cada 30 días (media).

**Network and Remote Exposure** — NR-01 ningún RDP expuesto directamente a internet (crítica); NR-02 firmware de routers y puntos de acceso al día (alta); NR-03 interfaces de gestión no expuestas a internet (alta); NR-04 segmentación de la red interna en su sitio (media).

**CI/CD and Supply Chain** — CI-01 protección de ramas aplicada en las rutas de publicación (alta); CI-02 ningún token de CI de alcance amplio presente (alta); CI-03 acciones de terceros fijadas a un SHA de commit completo (media); CI-04 secretos de CI rotados en 90 días (media).

**Cryptography and Post-Quantum Readiness** — PQ-01 intercambio de claves listo para ML-KEM o híbrido (alta); PQ-02 ninguna raíz de confianza solo P-256 sin registrar (media); PQ-03 TLS mínimo 1.2 (alta); PQ-04 inventario de certificados revisado en 90 días (media).

**AI Agents and Automation** — AI-01 habilidades de agentes de terceros verificadas antes de instalar (alta); AI-02 permisos de los agentes limitados a la tarea (alta); AI-03 registro de actividad de los agentes activado (media); AI-04 aprobación humana requerida para acciones destructivas de los agentes (crítica).

## Veredictos y puntuación

Cada área puntúa como la proporción de aprobados de sus veredictos conocidos (PASS sobre PASS más FAIL; UNKNOWN nunca cuenta como aprobado y nunca entra en la proporción). La línea de postura global aplica el mismo cálculo a las 24 reglas. El informe se cierra con uno de dos veredictos:

- **POSTURE HOLDS ON SUPPLIED INVENTORY** — ningún FAIL crítico ni alto. Los FAIL medios y los UNKNOWN se imprimen igualmente completos.
- **FINDINGS TO CLOSE** — al menos un FAIL crítico o alto, listado completo con su corrección.

La salvedad se imprime con cada informe: el veredicto cubre solo el inventario suministrado, y nada fue sondeado, escaneado ni verificado en vivo.

## Límites documentados

- **Solo datos suministrados.** Datos de exportación erróneos o desactualizados producen un veredicto erróneo o desactualizado, y todo lo que la exportación omitió queda sin examinar, mostrado como UNKNOWN.
- **Postura, no detección.** El verificador no puede ver un compromiso activo, una sesión en vivo ni el comportamiento en tiempo de ejecución. Un veredicto favorable no es evidencia de que no haya un incidente en curso.
- **La actualidad del paquete es el paso del operador.** La herramienta nunca descarga actualizaciones. Un informe es tan actual como el paquete situado junto a la herramienta; la versión del paquete se imprime en cada informe para que la obsolescencia sea visible, nunca oculta.
- **Los umbrales viven en el paquete.** 90 días, 14 días, 95 por ciento y el resto son valores del paquete, declarados en `rules.json`, no enterrados en el código. Una norma interna más estricta es una edición del paquete, no un cambio de código.

## Pruebas

Las pruebas unitarias sin conexión cubren los veredictos del motor en los tres ejemplos, la regla de que UNKNOWN nunca es un aprobado, la carga del paquete de reglas incluido un paquete modificado intercambiado que cambia un veredicto, los códigos de salida, la salida JSON, y una prueba de guarda que verifica que el código del verificador no contiene módulos de red ni de lanzamiento de procesos:

```bash
python3 -m unittest test_estate_posture_check -v
```

¿Preguntas?

## La flota de verificadores

Doce verificadores de un solo propósito, cada uno gratuito para ejecutar y leer, cada uno la puerta de entrada de una revisión gestionada por OVIA:

- [agent-skill-vet](https://github.com/Oviainc/agent-skill-vet-ovia-inc): verificar una habilidad de agente antes de instalarla, sin ejecutarla.
- [java4shell-check](https://github.com/Oviainc/java4shell-check-ovia-inc): encontrar exposición a Log4Shell en parques Java.
- [sam-mcp-check](https://github.com/Oviainc/sam-mcp-check-ovia-inc): comprobar una configuración de servidor MCP antes de confiar en ella.
- [fuxa-check](https://github.com/Oviainc/fuxa-check-ovia-inc): comprobar un despliegue SCADA FUXA en busca de superficies expuestas.
- [gt13-checkpoint-check](https://github.com/Oviainc/gt13-checkpoint-check-ovia-inc): comprobar la postura de las pasarelas Check Point.
- [nfs2root-check](https://github.com/Oviainc/nfs2root-check-ovia-inc): encontrar exportaciones NFS que entregan root.
- [checkout-skimmer-scan](https://github.com/Oviainc/checkout-skimmer-scan-ovia-inc): escanear una página de pago en busca de inyecciones de skimmer.
- [cicd-posture-check](https://github.com/Oviainc/cicd-posture-check-ovia-inc): comprobar la postura de las canalizaciones CI/CD.
- [pqc-inventory-check](https://github.com/Oviainc/pqc-inventory-check-ovia-inc): inventariar la criptografía para el paso poscuántico.
- [router-exposure-check](https://github.com/Oviainc/router-exposure-check-ovia-inc): comprobar la exposición de routers desde el exterior.
- [netscaler-check](https://github.com/Oviainc/netscaler-check-ovia-inc): comprobar la postura de NetScaler frente a los avisos actuales.
- [estate-posture-check](https://github.com/Oviainc/estate-posture-check-ovia-inc): puntuar la postura de todo un parque a partir de un inventario suministrado por el operador.

## Licencia

Licencia: gratuito para ejecutar y leer. Cualquiera puede descargar, ejecutar y leer esta herramienta, incluso dentro de una empresa, sin coste alguno. La redistribución, la reventa, el alojamiento como servicio y la integración en un producto de pago requieren una licencia escrita de OVIA. La cobertura de parque bajo licencia, las versiones actualizadas y la clasificación en todo un parque son de pago. Copyright OVIA. Todos los demás derechos reservados.
