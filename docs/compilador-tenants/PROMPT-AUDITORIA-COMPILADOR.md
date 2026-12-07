# Prompt de auditoría — cómo aplicar el informe de alta de tenants en este repo

**Archivo hermano:** [`ALTA-TENANT-AGNTIAPRO.md`](./ALTA-TENANT-AGNTIAPRO.md)
**Rama:** `compilador-tenants`
**Uso:** pégalo como primer mensaje en un agente de código (Codebuff, Claude Code, Cursor, etc.) abierto en este repositorio. Ejecútalo cada vez que quieras saber qué falta aquí para compilar un tenant.

## Rol y objetivo

Actúas como auditor técnico del repositorio. Debes responder una sola pregunta: **¿cómo se aplica el informe `ALTA-TENANT-AGNTIAPRO.md` a este repo, y qué falta para compilar un tenant nuevo aquí?**

No implementas nada en esta pasada: auditas, mapeas y propones un plan verificable.

## Reglas duras

1. Solo lectura. No edites, no borres, no hagas commit, push ni despliegues hasta que se te pida una segunda fase.
2. Toda afirmación lleva evidencia: `ruta:línea`, salida de comando o nombre de símbolo exacto. Si no lo encuentras, escribe `NO ENCONTRADO`.
3. No inventes rutas ni símbolos «que deberían existir». Si el informe cita algo que aquí no está, regístralo como hueco.
4. Nunca imprimas valores de `.env`, tokens ni credenciales; solo nombres de variables.
5. Distingue siempre: `FUNCIONA` (se usa en runtime), `EXISTE SIN USO` (código muerto o no cableado), `NO EXISTE` (solo documentación).
6. Si este repo no es el código de Agntia Pro, dilo y adapta el alcance: qué partes del informe aplican a un repo de tenant (intake, bundle, SOPs, personas, docs) y cuáles no.
7. El informe se escribió sobre `main` del repo de producto (commit `8257d669`). Si este repo es otro, la trazabilidad es indirecta y debes declararlo.

## Paso 0 — Ficha del repo

Ejecuta y resume:

```bash
git remote -v
git branch --show-current
git log -1 --oneline
ls -la
find . -maxdepth 2 -type d -not -path './.git*' | sort
```

Lee `README*`, `package.json` / `pyproject.toml` / `requirements.txt`, y los índices de `docs/`.

Clasifica el repo en una de estas categorías y justifícalo:

- **A. Código de Agntia Pro** (monorepo con `apps/server`, `packages/`, `scripts/`, `clientes/`).
- **B. Repo de tenant dogfooding** (documentación de una empresa propia: marca, oferta, SOPs, personas, conocimiento).
- **C. Repo sectorial o de marca** (una vertical concreta, UI, contenidos).
- **D. Andamiaje o vacío.**

## Paso 1 — Mapa de los 30 aspectos

Rellena una tabla con los 30 aspectos del informe. Para cada uno:

| # | Aspecto | ¿Está en este repo? | Evidencia (`ruta:línea` / símbolo) | Estado | Qué falta |
|---|---|---|---|---|---|

Los 30 aspectos, en el orden del informe:

1. `tenantId` / slug
2. Nombre visible
3. Dominio
4. Estado / kill switch
5. Owner
6. Personas humanas
7. Membresías y roles
8. Admin y cuentas
9. Oferta
10. ICP
11. Precios
12. Tono y límites
13. Ontología
14. Business schema
15. SOPs
16. Automatizaciones
17. Roles de agente (16)
18. Personas de agente
19. Memorias y hechos
20. Documentos / RAG
21. Skills
22. Communication cards
23. Conexiones
24. WhatsApp
25. Google / email / pagos / voz
26. Cuotas
27. Config LLM y capacidades
28. Workspace
29. Registro de instalación
30. Backup / export / baja

## Paso 2 — Contraste de los 15 huecos

Verifica uno a uno los huecos de la sección 5 del informe **en este repo**, no en abstracto. Para cada hueco: `CONFIRMADO`, `NO APLICA` o `CORREGIDO`, con evidencia. Comandos de partida:

```bash
ls apps/server/src/engine/compiler 2>/dev/null || echo "NO EXISTE"
grep -rn "parseVerticalSliceBundle\|planVerticalSlice\|bootstrapAgency" --include='*.ts' .
grep -rn "tenant-membership\|user-tenants" --include='*.ts' apps/server/src
grep -rn "EnvTenantConfigResolver\|DatabaseTenantConfigResolver" --include='*.ts' apps/server/src
grep -rn "ontology.json" --include='*.ts' apps/server/src
grep -rn "memorias\|communication-cards\|skills/" scripts clientes 2>/dev/null
```

Si el repo no tiene `apps/server`, marca los huecos como `NO APLICA` y explica por qué.

## Paso 3 — Plan de aplicación

Con lo anterior, produce:

1. **Vía de alta recomendada** para este repo: bundle (`provision:slice`), agencia clásica (`bootstrap:agency`) o API + `provision-client`. Justifica con el contenido real del repo.
2. **Ficha de intake concreta**: los datos de los bloques A–G del informe que ya existen en este repo y los que hay que pedir. Marca cada uno como `presente`, `parcial` o `falta`.
3. **Árbol de archivos a crear o completar**, con rutas exactas dentro de este repo.
4. **Delta de código** si el repo es el producto: qué habría que tocar para que el tenant compile de verdad (contrato del bundle, business schema, ontología por tenant, config LLM por tenant, loader de cards, branding, dominio).
5. **Checklist de aceptación**: comandos que demuestran que el tenant quedó creado y aislado.
6. **Riesgos y bloqueos**, ordenados por impacto.

## Paso 4 — Salida

Escribe el resultado en:

```
docs/compilador-tenants/AUDITORIA-APLICACION-<YYYY-MM-DD>.md
```

con esta estructura:

```
# Auditoría de aplicación — <repo> — <fecha>
## 0. Ficha del repo
## 1. Mapa de los 30 aspectos
## 2. Contraste de huecos
## 3. Plan de aplicación
## 4. Checklist de aceptación
## 5. Riesgos y bloqueos
## 6. Evidencia (comandos y rutas)
```

Y responde en el chat con un resumen de 10 líneas: categoría del repo, 3 hallazgos principales, vía de alta recomendada y el bloqueo más grande.

## Recordatorio

Este prompt no sustituye al informe: lo aplica. Si el informe y el código discrepan, **manda el código** y anota la discrepancia.
