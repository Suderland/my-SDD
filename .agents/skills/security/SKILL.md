---
name: security
description: Assess trust boundaries and enforce risk-based checks for login, permissions, API, database, uploads, user data, payments, secrets, dependencies and delivery. Use alongside any task type from design through verification.
---

# Security

1. Identify assets, actors and trust boundaries before changing code. Read project SECURITY.md if present. Treat frontend validation as UX. Enforce on a trusted boundary, deny by default and fail closed on permission errors.
2. Inspect the context manifest. Add missing controls explicitly at transition or in HARNESS.json. Review public exceptions and negative tests for unrelated principals, roles and tenants. Use maintained libraries and protocols. Never place secrets in source, test fixtures, Specs or logs.
3. Load only relevant references below. Map checks to versioned OWASP ASVS requirements when applicable. Keep stack-specific implementation in optional packs.
4. Before verification bind each control to a registered security check in security/<requirement>.json inside the feature. Use assets/security-report.schema.json and assets/security-review.template.md. PASS needs execution, FAIL and NOT_VERIFIED block. Document exclusions and expiring exceptions under project policy. Never weaken a control to pass CI.
5. Inspect actual receipts and remaining risks. A declaration alone never proves a test ran. Use assets/threat-model.template.md for changed trust boundaries.

## Load on demand

- [Autenticação](references/authentication.md)
- [Autorização](references/authorization.md)
- [Sessões](references/session-management.md)
- [Proteção de dados](references/data-protection.md)
- [Banco de dados](references/database-security.md)
- [Entradas e saídas](references/input-validation.md)
- [APIs](references/api-security.md)
- [Arquivos](references/file-upload.md)
- [Controle de abuso](references/rate-limiting.md)
- [Cadeia de fornecimento](references/supply-chain.md)
- [Navegador](references/security-headers.md)
- [Monitoramento](references/logging-monitoring.md)
- [Pagamentos](references/payment-security.md)
- [Entrega](references/deployment-security.md)
- [Ameaças](references/threat-modeling.md)
