# Alta y compilación de un tenant nuevo en Agntia Pro

> Lectura de código sobre `main` (commit local `8257d669`). Sin ejecutar tests, scripts ni despliegues.
> Todo lo que sigue está contrastado con archivos y símbolos reales; lo que la documentación promete y el código no hace se marca como hueco.

---

## 0. Qué significa "compilar" hoy (y qué no)

Hay **dos compiladores reales** en el repo, y ninguno es el que describen los documentos de `docs/vertical_slice/`.

### Camino A — bundle versionado (el más completo)

`clientes/<slug>/vertical-slice.json` → `pnpm provision:slice plan|apply|check`

Pasa por:

- `scripts/provision-vertical-slice.ts` (`applyProvision`, `planProvision`, `checkProvision`)
- `scripts/lib/vertical-slice-bundle.ts` (`parseVerticalSliceBundle`, `planVerticalSlice`, `bundleToAgencyProfile`)
- `scripts/lib/agency-bootstrap.ts` (`bootstrapAgency`)

Escribe tenant, perfil, schema de negocio, SOPs, personas de plantilla, cuentas humanas, memberships y un diario reanudable. Es el único camino que crea la empresa entera de una vez y deja estado `incomplete`/`complete`.

### Camino B — agencia clásica

`clientes/<slug>/agency.json` → `pnpm bootstrap:agency --admin=<email>`

Pasa por `scripts/bootstrap-agency.ts` → `bootstrapAgency`. Crea registro, membership, memorias de perfil, business-schema y SOPs. Limitación comprobada: las SOPs están importadas de `clientes/agntia/sops.ts`, no de la carpeta del cliente; `--profile` solo cambia el perfil.

### Camino C — API + provisión parcial

`POST /api/admin/tenants` + `POST /api/admin/tenants/:id/members` → `pnpm provision-client clientes/<slug>`

`scripts/provision-client.ts` **no crea el tenant, ni el registro, ni la membership**. Exige un admin ya existente y solo carga SOPs (`POST /api/sops`), usuarios (`POST /api/auth/users`) y roles (`POST /api/agent/roles`). No sube `docs/`, no lee `memorias.json` y no copia `skills/`.

### Lo que no existe

`docs/vertical_slice/01-ARQUITECTURA.md` y `06-COMPILADOR-METODO.md` citan `apps/server/src/engine/compiler/validate-bundle.ts`, `compile-bundle.ts` y `bootstrap-tenant.ts`. Esa carpeta **no existe** en `main`. Son especificación, no implementación. El compilador real es el trío de scripts de arriba.

---

## 1. La ficha de intake: todo lo que hay que pedir

### Bloque A — Identidad y acceso

| Dato | Por qué | Dónde acaba |
|---|---|---|
| Slug / `tenantId` | Clave de todo el aislamiento | `system/tenant-membership/<slug>`, prefijo `<slug>:` |
| Nombre visible | Panel, cabecera, memorias | `profile.displayName`, `displayName` |
| Dominio | Referencia comercial; hoy no enruta | `profile.domain`, registro |
| Email del owner | Crea la primera cuenta y la membership | `system/users`, `user-tenants`, `tenant-membership/default` |
| Personas humanas (nombre + email) | Cuentas y actores de la empresa | `persons[]` → `system/users` |
| Roles de esas personas (`owner`/`admin`/`member`) | Autorización de empresa | `memberships[]` → `user-tenants` |

### Bloque B — Perfil comercial

| Dato | Campo |
|---|---|
| Qué vende | `profile.offer` |
| A quién se lo vende | `profile.icp` |
| Paquetes y precios | `profile.pricing[]` = `{name, price, includes}` |
| Tono | `profile.tone` |
| Límites y prohibiciones | `profile.boundaries[]` |

### Bloque C — Modelo de negocio

- Áreas/dominios de la empresa.
- Entidades que maneja (lead, cliente, factura, proyecto…).
- Relaciones y cardinalidad.
- Estados por entidad.
- Fuentes de datos.
- Qué necesita cada área para funcionar.

Hoy esto se declara en `ontology.json`, pero el runtime solo carga `clientes/default/ontology.json`; el schema que de verdad usan las SOPs es `business-schemas` (fijo de agencia: `lead`, `client`, `invoice`, `call`).

### Bloque D — Operación

- Procesos/SOPs: id, nombre, categoría, trigger, pasos y herramienta por paso, `allowedTools`.
- Automatizaciones: `{id, sopId, trigger}`.
- Plantillas de email/WhatsApp/propuesta.

### Bloque E — Agentes y personas

- Roles de agente (los 16 personajes de `agentes.json`): id, nombre, tono, avatar, objetivo, ROI, SOPs, memorias (identidad/dominio/preferencias/historial).
- Personas funcionales (`persona.json`): id, `displayName`, `role`, personalidad, capacidades, idioma, `metadata.enabled`.
- Quién responde a quién (`reportsTo`, `peers`).

### Bloque F — Conocimiento

- Documentos a indexar (`docs/`).
- Memorias base (`memorias.json`).
- Skills (`skills/`).
- Comunicación (`communication-cards.json`).

### Bloque G — Canales y gobierno

- Conexiones: `{id, provider, kind: oauth|api_key|dataset, required}`. **Nunca secretos en el bundle.**
- WhatsApp: proveedor, instancia/host, destinatarios permitidos.
- Credenciales de Google, email, pagos y voz: por entorno, no por bundle.
- Cuotas: tokens/día, tareas activas, tareas/hora, eventos/día, turnos activos, coste €/día.
- Modelos fast/slow/embeddings y capacidades del kernel.
- Zona (`zone`).

### Mínimo que exige el bundle actual

Para que `parseVerticalSliceBundle` acepte hoy un `vertical-slice.json`:

- `schema: "VERTICAL_SLICE_BUNDLE_V1"`, `version >= 1`.
- `template`: `id` opaco (16+), `slug` válido, `name`.
- `operationKey` opaco, distinto del slug y del id.
- `zone` no vacío.
- `profile.displayName` no vacío.
- **Exactamente 2 personas**, **exactamente 3 membresías** (una con `owner`), **exactamente 1 automatización**, **al menos 1 conexión**.
- Sin claves de secreto en ningún nivel (`apiKey`, `token`, `password`, `secret`, `credentials`…).

Esa rigidez (2/3/1) es la primera cosa que hay que decidir si el cliente nuevo no es un vertical slice de demo: o se amplía el contrato, o se usa el camino B/API.

---

## 2. Los 30 aspectos más importantes (léxico + ubicación)

> `→` indica dónde vive el dato en el árbol del repo o en el store.

### Identidad y acceso

| # | Aspecto | Léxico en el código | Dónde va |
|---|---|---|---|
| 1 | `tenantId` / slug | `template.slug`, `tenantId`, `SLUG`, `TENANT_REGISTRY_ID_V1`, `^[a-z0-9][a-z0-9-]{0,63}$` | `clientes/<slug>/`; `system/tenant-membership/<slug>` |
| 2 | Nombre visible | `profile.displayName`, `displayName`, `normalizeCompanyName`, `NOMBRE_DUPLICADO` | `vertical-slice.json#profile` o `agency.json`; registro |
| 3 | Dominio | `profile.domain`, `domain` | `agency.json` / registro; hoy no hay resolución por `Host` |
| 4 | Estado / kill switch | `TenantState`, `tenant-state`, `suspended`, `suspendedReason`, `/suspend`, `/resume` | `system/tenant-state/<tenantId>`; se lee en `tenant-principal.ts`, `engine/service.ts`, `company-routes.ts` |
| 5 | Owner | `options.owner`, `setMembership`, `addMembership(..., "owner")` | `<userId>/tenant-membership/default`; `<userId>/user-tenants/<tenantId>` |
| 6 | Personas humanas | `persons[]`, `BundlePerson`, `personId`, `email`, `ensureActors`, `ACTOR_SIN_EMAIL` | `vertical-slice.json#persons`; `system/users` |
| 7 | Membresías y roles | `memberships[]`, `BundleRole` (`owner/admin/member`), `user-tenants`, `findMembership`, `membershipsFor`, `TenantRoleId` | `vertical-slice.json#memberships`; `<userId>/user-tenants/<tenantId>` |
| 8 | Admin y cuentas | `config.json` (`adminEmail/adminPassword/adminName`), `users.json`, `POST /api/auth/users`, `admin:create` | `clientes/<slug>/config.json`, `users.json`; `system/users` |

### Perfil y modelo

| # | Aspecto | Léxico en el código | Dónde va |
|---|---|---|---|
| 9 | Oferta | `profile.offer`, `agencia-oferta`, hecho `oferta` | bundle/`agency.json`; `memories` + profile facts |
| 10 | ICP | `profile.icp`, `agencia-icp`, hecho `icp` | ídem |
| 11 | Precios | `profile.pricing[]` (`name`, `price`, `includes`), `agencia-precios` | ídem |
| 12 | Tono y límites | `profile.tone`, `profile.boundaries[]`, `agencia-tono`, `agencia-limites`, hecho `tono` | ídem |
| 13 | Ontología | `ontology.json`, `ONTOLOGY_BUNDLE_LOAD_V1`, `ontologyBundleSchema`, `tenantScope`, `entities`, `relations`, `capabilities`, `frozen` | `clientes/<slug>/ontology.json`; hoy solo se carga `clientes/default/ontology.json` |
| 14 | Business schema | `business-schemas`, `agencySchema()`, `BusinessSchema`, `query_business`, `WorkspaceGenerator` | `<tenant>:<owner>/business-schemas/default`; `PUT /api/admin/tenants/:id/business-schema` |

### Operación

| # | Aspecto | Léxico en el código | Dónde va |
|---|---|---|---|
| 15 | SOPs | `sopSchema`, `SOP`, `SOPStep`, `allowedTools`, `steps[].tool`, `sops`, `POST /api/sops` | `clientes/<slug>/sops/*.json`; kind `sops` |
| 16 | Automatizaciones | `automations[]`, `automation.sopId`, `trigger` (`cron`, `manual`, `api`, `email_subject`, `email_body_match`) | `vertical-slice.json#automations`; `sops` + worker |
| 17 | Roles de agente (16) | `agentRoleSchema`, `AgentRole`, `AgentRoleMemory`, `agent-roles`, `agentes.json` | `clientes/<slug>/agentes.json`; kind `agent-roles` |
| 18 | Personas de agente | `agentPersonaSchema`, `AgentPersona`, `persona.json`, `persona-instances`, `PersonaActivation`, `metadata.enabled`, `reportsTo` | `clientes/<slug>/personas/<id>/persona.json` o `clientes/_template/personas/`; `system/persona-instances/<tenant>:<persona>` |

### Conocimiento

| # | Aspecto | Léxico en el código | Dónde va |
|---|---|---|---|
| 19 | Memorias y hechos | `AgentMemory`, `MemoryCategory`, `memories`, `publishProfileFact`, `seedProfileFacts`, `recall_memory` | `clientes/<slug>/memorias.json` (no cableado); kind `memories`; profile facts |
| 20 | Documentos / RAG | `Files`, `RagService`, `rag-sources`, `rag-chunks`, `POST /api/files`, `POST /api/rag` | `clientes/<slug>/docs/`; `dataDir/tenants/<tenant>/files`; `rag-*` |
| 21 | Skills | `skillId`, `skills/`, `computer_command`, `PROVISION_NO_GLOBAL_SKILL_COPY_V1` | `clientes/<slug>/skills/`; no se copian al template global |
| 22 | Communication cards | `communication-cards.json`, `CommunicationCard` | `clientes/<slug>/communication-cards.json`; solo hay test, no carga en runtime |

### Canales y gobierno

| # | Aspecto | Léxico en el código | Dónde va |
|---|---|---|---|
| 23 | Conexiones | `connections[]`, `BundleConnection`, `kind`: `oauth`/`api_key`/`dataset`, `findSecretPaths` | `vertical-slice.json#connections`; son referencias, no secretos |
| 24 | WhatsApp | `provisionWhatsAppConnection`, `WHATSAPP_*`, `allowedRecipients`, `generation`, `TOKEN_ENCRYPTION_KEY` | `scripts/provision-whatsapp.ts`; conexión cifrada |
| 25 | Google / email / pagos / voz | `GOOGLE_CLIENT_ID/SECRET`, `RESEND_API_KEY`, `EMAIL_FROM`, `STRIPE_API_KEY/WEBHOOK_SECRET`, `VAPI_*` | `.env` / Doppler del deployment; Google hoy es por owner, no por tenant |
| 26 | Cuotas | `TenantQuota`, `guardrail-quotas`, `GuardrailService.setQuota`, `/api/admin/guardrails/:tenantId/quota` | `<tenant>/guardrail-quotas/default` |
| 27 | Config LLM y capacidades | `tenantConfigSchema`, `ProviderSpec`, `TenantCapabilities`, `EnvTenantConfigResolver`, `FAST_LLM_*`, `SLOW_LLM_*`, `RAG`, `BUSINESS_GRAPH` | `.env`; `DatabaseTenantConfigResolver` existe pero no se instancia |
| 28 | Workspace | `workspaceSpecSchema`, `WorkspaceSpec`, `WorkspaceGenerator.generateForTenant` | Se deriva del `business-schemas` en runtime; no hay fichero de cliente |
| 29 | Registro de instalación | `operationKey`, `vertical-slice-installations`, `InstallationRecord`, `steps`, `reservationId`, `version`, `BUNDLE_OBSOLETO`, `RESERVA_CONFLICTO` | `system/vertical-slice-installations/<operationKey>` |
| 30 | Backup / export / baja | `backup-tenant.ts`, `dataDir/tenants/<tenantId>/`, `audit-entries`, `DELETE /api/admin/tenants/:id` | Backup solo de `files` y `browser-profiles`; audit exportable; el delete no borra datos del tenant |

---

## 3. Por qué archivos pasa cada tipo de información

| Información | Entra por | Se valida / transforma en | Se escribe en | Se lee en runtime en |
|---|---|---|---|---|
| Identidad de la empresa | `vertical-slice.json` o `agency.json` | `parseVerticalSliceBundle` / `bootstrapAgency` | `system/tenant-membership/<slug>` | `admin-tenants.ts`, `company-routes.ts`, `index.ts` |
| Owner y cuentas | `--owner`, `config.json`, `users.json` | `UserService`, `ensureActors` | `system/users`, `user-tenants`, `tenant-membership/default` | `tenant.ts`, `tenant-principal.ts`, middleware de auth |
| Membresías y roles | `memberships[]` | `BundleRole`, `TenantService.addMembership` | `<userId>/user-tenants/<tenantId>` | `company-routes.ts`, `auth-routes.ts`, `tenant-principal.ts` |
| Perfil comercial | `profile.*` | `bundleToAgencyProfile`, `profileMemories` | `memories` (`agencia-*`) + profile facts | kernel/chat (`recall_memory`), `bootstrapAgency` |
| Ontología | `ontology.json` | `ontologyBundleSchema` | Solo lectura al arrancar | `app.ts` (hoy solo `default`) |
| Schema de negocio | `agency.json` (implícito) o API admin | `agencySchema()`, `businessSchema` | `business-schemas` | `query_business`, `WorkspaceGenerator` |
| SOPs | `sops/*.json` | `sopSchema` / `POST /api/sops` | `sops` | `sop-executor.ts`, `sop-triggers.ts`, worker |
| Automatizaciones | `automations[]` | plan y `bundle.automations.map(sopId)` | personas (`sopIds`) y `sops` | `worker`, `dispatchScheduled` |
| Roles de agente | `agentes.json` | `agentRoleSchema` + `POST /api/agent/roles` | `agent-roles` | `conversation.ts`, `model.ts`, `sop-executor.ts` |
| Personas de agente | `personas/<id>/persona.json` | `agentPersonaSchema`, `loader.ts` | `PersonaRegistry` o `persona-instances` | chat, `resolveSkin`, `loadInstalledPersonas` |
| Memorias | `memorias.json` (no cableado) | — | `memories` | `recall_memory`, context engine |
| Documentos | `docs/` | `POST /api/files` + `POST /api/rag` | `dataDir/tenants/<tenant>/files`, `rag-sources`, `rag-chunks` | `RagService`, chat |
| Skills | `skills/` | No se compilan | Se quedan en `clientes/<slug>/skills/` | `computer_command` si se referencian por `skillId` |
| Cards | `communication-cards.json` | Sin loader | — | Solo test `r04-a01` |
| Conexiones | `connections[]` | `BundleConnection`, `findSecretPaths` | Referencia en bundle; secreto en entorno/conexión | `connections`, `whatsapp-outbound` |
| WhatsApp | `provision-whatsapp.ts` | `provisionWhatsAppConnection` | Conexión cifrada + generación | `whatsapp-outbound.ts`, webhooks |
| Cuotas | API admin | `TenantQuota` | `guardrail-quotas` | `GuardrailService.check` |
| Config LLM | `.env` | `EnvTenantConfigResolver` | Caché en proceso | kernel, `RagService`, LLM |
| Instalación | `vertical-slice.json` | `planVerticalSlice`, `applyProvision` | `vertical-slice-installations` | `checkProvision`, operador |
| Auditoría / backup | Acciones y `backup-tenant.ts` | `audit-entries`, copia de ficheros | `dataDir/.../backups`, `audit-entries` | `admin-routes.ts` |

---

## 4. Secuencia operativa real

```bash
# 1. Crear el owner (si no existe)
pnpm admin:create -- --email owner@cliente.com --password '...'

# 2. Alta completa por bundle (recomendada si encaja en el contrato)
DATABASE_URL=... pnpm provision:slice plan  --bundle clientes/<slug>/vertical-slice.json
DATABASE_URL=... pnpm provision:slice apply --bundle clientes/<slug>/vertical-slice.json --owner owner@cliente.com
DATABASE_URL=... pnpm provision:slice check --bundle clientes/<slug>/vertical-slice.json

# 3. O alta clásica de agencia
pnpm bootstrap:agency --admin=owner@cliente.com --profile=clientes/<slug>/agency.json

# 4. Provisión parcial por API (SOPs, usuarios, roles)
pnpm provision-client clientes/<slug>

# 5. Canal WhatsApp
node --import tsx scripts/provision-whatsapp.ts --tenant=<slug> --owner=<userId> \
  --instance=<instancia> --base-url=https://... --recipients=... [--apply]

# 6. Cuota
POST /api/admin/guardrails/<slug>/quota

# 7. Smoke
pnpm beta:smoke
```

---

## 5. Huecos comprobados (lo que hoy no se compila)

1. **`apps/server/src/engine/compiler/` no existe.** Los tres módulos que citan los docs son especificación.
2. **`provision-client` no crea el tenant** ni el registro ni la membership; exige un admin ya logueado.
3. **`provision-client` no sube `docs/` al RAG**, no lee `memorias.json` y no copia `skills/`, aunque su README lo diga.
4. **`bootstrap-agency` está atado a `clientes/agntia/sops.ts`**: el `--profile` cambia el perfil, no las SOPs.
5. **Bundle rígido**: exactamente 2 personas, 3 membresías y 1 automatización. Un cliente real no encaja sin ampliar el contrato.
6. **Business schema fijo de agencia** (`lead`, `client`, `invoice`, `call`). Un cliente de otro sector necesita sobrescribirlo por API o ampliar `agencySchema()`.
7. **Config LLM por tenant no cableada**: `app.ts` usa `EnvTenantConfigResolver`; `DatabaseTenantConfigResolver` no se instancia.
8. **Ontología por tenant no cargada**: `app.ts` lee siempre `clientes/default/ontology.json`.
9. **Communication cards sin loader**: solo aparecen en un test.
10. **Branding no existe en servidor**: el nombre sale del registro; colores, logo y tema son globales o del andamiaje de UI.
11. **Sin enrutado por dominio**: `domain` se guarda y no se usa para resolver tenant.
12. **La cuota por API no acepta `fastCallsPerHour` ni `slowCallsPerHour`**, aunque `TenantQuota` los tenga.
13. **Backup incompleto**: copia `files` y `browser-profiles`, no las filas de la DB.
14. **El signup público no crea el registro del tenant**: solo usuario y membership; la empresa no aparece en `/api/admin/tenants`.
15. **Dos convenciones de owner para el business schema**: el bootstrap escribe bajo `<tenant>:<owner>` y `WorkspaceGenerator` lee bajo `<tenant>`; conviene unificar antes de escalar.

---

## 6. Reglas de oro del bundle

- El bundle es **dato de plantilla**: perfil, zona, personas, membresías, automatizaciones y referencias de conexión. Nunca secretos.
- `template.id` es opaco; `operationKey` es opaca y distinta del slug y del id.
- Un nombre ya reclamado por otra plantilla se rechaza (`NOMBRE_DUPLICADO`); nunca se reasigna.
- Una instalación en versión superior bloquea (`BUNDLE_OBSOLETO`).
- Reaplicar es idempotente y reanudable: `steps` (`tenant` → `actors` → `complete`) y `reservationId`.
- Las conexiones se **referencian**, no se instalan: el secreto lo pone el operador.
- Los SOPs editados a mano no se pisan (`customized`, `divergencias`).
- Los ids de memoria son estables: reejecutar no duplica.

---

## 7. Evidencia rápida

```bash
ls apps/server/src/engine/compiler                        # no existe
grep -n "parseVerticalSliceBundle\|planVerticalSlice" scripts/lib/vertical-slice-bundle.ts
grep -n "bootstrapAgency\|persona-instances\|business-schemas" scripts/lib/agency-bootstrap.ts
grep -n "tenant-membership\|user-tenants" apps/server/src/engine/tenant.ts
grep -n "docs\|memorias\|skills" scripts/provision-client.ts
grep -n "tenantState(\|suspended" apps/server/src/tenant-principal.ts apps/server/src/engine/service.ts
grep -n "EnvTenantConfigResolver\|DatabaseTenantConfigResolver" apps/server/src/app.ts apps/server/src/kernel/config/database-resolver.ts
grep -n "tenant-membership" apps/server/src/auth-signup.ts   # no aparece el registro
```
