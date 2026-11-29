# G0/G1 compatibility validation

Record the donor baseline, G0 traceability audit, and observed runtime compatibility checks for AGOS-platform.

```mermaid
flowchart LR
  Baseline --> Traceability["G0 traceability"] --> Fixes["Compatibility fixes"] --> Tests["SQLite + PostgreSQL"] --> Wheel["Independent wheel"]
```

## Observed validation results

| Check | Outcome |
| --- | --- |
| Original `8c42803217a677da0523cc7b64c1027b06d3ebe4` install with Django 5.2.19 | FAIL: declared `Django <5.2` |
| Approved ADR history | Reconciled from `76591bd` into `dev-ai` |
| G0 traceability matrix (AS-001 through AS-012) | PASS: mapped in [G0 traceability matrix](g0-traceability-matrix.md) |
| Python 3.14.4 / Django 5.2.19 editable install + `pip check` | PASS |
| `manage.py check` and `makemigrations --check --dry-run` (SQLite) | PASS: no issues, no migration drift |
| `pytest` regression suite (SQLite) | PASS: 47 passed, 1 PostgreSQL-only concurrency test skipped |
| Fresh PostgreSQL 18.6 `manage.py check`, `migrate`, `makemigrations --check --dry-run` | PASS: all `channels` and `apps_auth` migrations applied cleanly |
| PostgreSQL 18.6 upgrade path (`channels.0001_initial` + legacy grants -> `dev-ai`) | PASS: canonical allow/deny grants preserved, legacy names removed, no drift |
| `pytest` full suite on PostgreSQL 18.6 (`DATABASE_URL`, including `test_pg_concurrency.py`) | PASS: 48 passed, 0 warnings, clean test DB teardown |
| `python -m build` (wheel and sdist `0.1.1`) | PASS |
| Independent wheel install in clean venv (`/tmp/agos-services-wheel-venv`) | PASS: `check`, `migrate`, `makemigrations --check --dry-run`, `mount_mcp`, and tests |
| Docker image rebuild (`docker info` / `/var/run/docker.sock`) | BLOCKED: `/var/run/docker.sock` does not exist; Docker daemon not running |

These checks validate G0/G1 runtime, PostgreSQL, and independent packaging compatibility on Python 3.14.4 and Django 5.2.19. They do not certify G2+ transport-independent execution, G3+ security/governance controls, or production readiness. No external provider operations were enabled.

## Next

Review [G0 traceability matrix](g0-traceability-matrix.md) and continue transport-independent core work under the AGOS-platform integration plan.
