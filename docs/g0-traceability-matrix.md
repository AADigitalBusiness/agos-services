# G0 traceability matrix

Map AGOS platform requirements AS-001 through AS-012 to observed `agos-services` artifacts, gaps, dispositions, and delivery gates.

```mermaid
flowchart LR
  Req["AS-001..AS-012"] --> Audit["G0 code and test audit"]
  Audit --> Gaps["GAP-AS-01..GAP-AS-07"]
  Gaps --> Gates["G1..G7 execution gates"]
```

## Baseline audited

- Repository: `AADigitalBusiness/agos-services`, branch `dev-ai` (starting commit `0038a3b8`, validated on `dev-ai-wp02-pg-compat`).
- Runtime baseline: Python `3.14.4`, Django `5.2.19`, `psycopg` `3.3.9`, PostgreSQL `18.6`, and SQLite.

## Requirement traceability (AS-001 through AS-012)

| Requirement | Observed files and symbols | Gap ID | Current disposition | Target gates |
| --- | --- | --- | --- | --- |
| AS-001 (Runtime, models, migrations) | `pyproject.toml`, `config/settings.py`, `agos_services/apps/channels/models.py`, `agos_services/apps/channels/migrations/0001_initial.py`, `agos_services/apps/channels/migrations/0002_namespaced_shopify_tools.py`, `agos_services/apps/auth/models.py`, `agos_services/apps/auth/migrations/0001_initial.py`, `tests/test_app_label_compatibility.py`, `tests/test_installable_package.py` | GAP-AS-01, GAP-AS-07 | Python 3.14.4 / Django 5.2.19 / PostgreSQL 18.6 migrations and test DB routing verified; base dependency trimming (`djangorestframework`, `django-oauth-toolkit`, `uvicorn`, `gunicorn`, `redis`) tracked for G2/G7; Docker image rebuild is `BLOCKED` without daemon. | G1, G4, G7 |
| AS-002 (Namespaced registration and discovery) | `agos_services/service_registry.py` (`SERVICE_NAME`, `ServiceDefinition`, `ServiceRegistry`, `discover_services`), `agos_services/apps/mcp_server/server.py`, `tests/test_service_registry.py`, `tests/test_service_namespaces.py` | GAP-AS-02 | Canonical `provider.resource.action` validation, duplicate rejection, and opt-in `AGOS_ENABLE_SERVICE_DISCOVERY` implemented; handlers remain coupled to async MCP `Context` until transport-neutral core contracts land. | G2 |
| AS-003 (Transport-independent execution) | `agos_services/service_registry.py`, `agos_services/apps/mcp_server/server.py`, `agos_services/apps/mcp_server/tools.py`, `agos_services/apps/mcp_server/views.py`, `agos_services/apps/mcp_server/management/commands/run_mcp_server.py`, `docs/07-decisions/0002-transport-independent-execution.md` | GAP-AS-02 | MCP is the active execution transport (`MCPInfoView` is informational only); transport-neutral execution engine and HTTP/CLI parity remain target work. | G2, G6 |
| AS-004 (Fail-closed authn/authz before I/O) | `agos_services/apps/channels/models.py` (`MCPClient`, `ToolPermission`), `agos_services/apps/mcp_server/middleware.py` (`PrivilegeGate`), `agos_services/apps/mcp_server/identity.py` (`client_from_context`), `agos_services/apps/mcp_server/transport.py` (`bind_session_principal`), `tests/test_mcp_server.py`, `tests/test_mcp_tool_identity.py`, `tests/test_pg_concurrency.py` | GAP-AS-03 | Active client and exact tool-name denial before provider calls verified; tenant/target/operation dimensions and rate-limit enforcement (`rate_limit_rpm`) remain unimplemented. | G3 |
| AS-005 (AAD-nodes identity and scope resolution) | `docs/requirements/08-governance.md` | GAP-AS-04 | No `aad_nodes` Node/Edge resolution contract exists in `agos_services/`; fail-closed target resolution contract scheduled for G3/G4. | G3, G4, G5 |
| AS-006 (Agents-OS policy and approval integration) | `docs/requirements/08-governance.md`, `docs/requirements/09-validation-matrix.md` | GAP-AS-04 | No `Agents-OS` policy or human-approval hook exists in `agos_services/`; must be integrated before remote mutations without temporary permissive adapters. | G3, G4, G5 |
| AS-007 (Scoped internal credentials and redaction) | `agos_services/apps/auth/models.py` (`ShopifyStoreSession`), `agos_services/apps/auth/services.py` (`ShopifyAuthService`), `agos_services/apps/auth/views.py`, `agos_services/apps/shopify_api/client.py` (`ShopifyGraphQLClient.get_client_for_store`), `agos_services/apps/channels/admin.py`, `agos_services/apps/channels/serializers.py`, `tests/test_auth.py` | GAP-AS-03 | `AGOS_ENABLE_SHOPIFY_TOOLS` is opt-in (`False` recommended for host); `MCPClient.token` and `ShopifyStoreSession.access_token` are stored raw and `get_client_for_store` lacks tenant scoping. Secret redaction, hashing/scoping, and rotation belong to G3. | G3 |
| AS-008 (Coder read-only discovery adapter) | `docs/requirements/06-provider-services.md` | GAP-AS-05 | Shopify is the only implemented provider (`agos_services/apps/shopify_api/`); no Coder adapter exists yet. Implement read-only discovery first in G4. | G4 |
| AS-009 (Scoped Coder lifecycle, file, process ops) | `docs/requirements/06-provider-services.md` | GAP-AS-05 | No Coder mutation, file, or terminal capabilities exist; gated behind G3 governance and G4 read-only acceptance. | G5 |
| AS-010 (Attributable sanitized execution evidence) | `agos_services/apps/mcp_server/middleware.py`, `docs/requirements/03-execution.md` | GAP-AS-04 | Only Python `logger.warning` exists on denial; structured correlation IDs, outcome categories, and sanitized evidence persistence belong to G3-G5. | G3, G4, G5 |
| AS-011 (MCP, API, and CLI transport parity) | `agos_services/apps/mcp_server/transport.py`, `agos_services/asgi.py` (`mount_mcp`), `agos_services/urls.py`, `agos_services/apps/channels/urls.py`, `agos_services/apps/channels/views.py`, `agos_services/apps/mcp_server/management/commands/run_mcp_server.py`, `tests/test_mcp_transport_auth.py`, `tests/test_mcp_session_isolation.py`, `docs/07-decisions/0003-single-process-sse-deployment.md` | GAP-AS-06 | Single-process MCP SSE principal binding and session isolation are tested; `stdio` fails closed without ASGI principal; DRF endpoints manage client/grant records only; multi-transport parity and ChatGPT client testing belong to G6. | G6 |
| AS-012 (Operational isolation and safe recovery) | `config/urls.py` (`health_check`), `Dockerfile`, `docker-compose.yml`, `docker-compose.runtime.yml`, `agos_services/apps/mcp_server/middleware.py`, `tests/test_health.py`, `tests/test_gateway_boundaries.py`, `tests/test_pg_concurrency.py` | GAP-AS-03, GAP-AS-07 | `MCP_AUTH_REQUIRED` cannot be disabled; PostgreSQL uniqueness and revocation concurrency verified; rate limiting, idempotent mutation guards, and Docker rebuild (`BLOCKED`) remain open. | G3, G5, G7 |

## Unresolved architectural and security items

1. Transport-independent execution boundary and typed service contracts (`GAP-AS-02`, G2).
2. Tenant/target permission scoping, token hashing/rotation, credential redaction, and rate-limit enforcement (`GAP-AS-03`, G3).
3. `AAD-nodes` and `Agents-OS` fail-closed integration contracts and structured execution evidence (`GAP-AS-04`, G3-G5).
4. Optional dependency isolation so host projects do not inherit unused transport/admin packages (`GAP-AS-07`, G2/G7).
5. Container rebuild verification (`BLOCKED` locally without Docker daemon socket `/var/run/docker.sock`).

## Next

Review the observed runtime results in [G0/G1 compatibility validation](g0-g1-validation.md) and the cross-module [validation matrix](requirements/09-validation-matrix.md).
