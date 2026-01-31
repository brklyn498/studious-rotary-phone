## 2025-12-23 - [Privilege Escalation in Mock Logic]
**Vulnerability:** The `INNVerificationView` in `apps.accounts` contained a mock implementation that accepted *any* 9-digit INN and verified the user as a "Business" account.
**Learning:** Mock implementations often prioritize convenience (accepting anything) over security, which can be dangerous if the mock logic leaks into environments where security testing occurs, or if developers rely on it and assume validation is happening elsewhere. Even mocks should fail securely by default.
**Prevention:** Always implement "allowlists" for mocks instead of "allow all". Ensure mocks return errors for unknown inputs, mirroring the behavior of real strict APIs.

## 2026-01-31 - [IntegrityError DoS in Lazy Creation]
**Vulnerability:** The `BusinessProfileView` used `get_or_create(..., defaults={'inn': ''})` to lazily create business profiles. Since `inn` has a `unique=True` constraint, only one user could have an empty profile. Subsequent users accessing this endpoint triggered a 500 `IntegrityError`, causing an Application Denial of Service.
**Learning:** Lazy object creation (`get_or_create`) is dangerous when combined with unique fields and default values. Unique constraints apply to default values (like empty strings) just as they do to real data.
**Prevention:** Avoid `get_or_create` for unique fields unless the default value is truly unique (e.g., UUID) or nullable (if supported). Use explicit creation flows or `get_object_or_404` for retrieval.
