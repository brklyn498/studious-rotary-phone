## 2025-12-23 - [Privilege Escalation in Mock Logic]
**Vulnerability:** The `INNVerificationView` in `apps.accounts` contained a mock implementation that accepted *any* 9-digit INN and verified the user as a "Business" account.
**Learning:** Mock implementations often prioritize convenience (accepting anything) over security, which can be dangerous if the mock logic leaks into environments where security testing occurs, or if developers rely on it and assume validation is happening elsewhere. Even mocks should fail securely by default.
**Prevention:** Always implement "allowlists" for mocks instead of "allow all". Ensure mocks return errors for unknown inputs, mirroring the behavior of real strict APIs.

## 2025-12-25 - [DoS via Default Unique Values]
**Vulnerability:** `BusinessProfileView` used `get_or_create` with a default empty string for `inn`, which is a `unique` field. This meant only one user could have an unverified profile (empty INN), causing `IntegrityError` (500) for all subsequent users attempting to access the endpoint.
**Learning:** Using `get_or_create` with static defaults for fields with unique constraints creates a race condition/singleton state that can be exploited for Denial of Service.
**Prevention:** Avoid `get_or_create` when default values might violate unique constraints. Use `get_object_or_404` for retrieval-only endpoints, or ensure defaults are unique (e.g. UUIDs) if creation is intended.
