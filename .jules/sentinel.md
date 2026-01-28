## 2025-12-23 - [Privilege Escalation in Mock Logic]
**Vulnerability:** The `INNVerificationView` in `apps.accounts` contained a mock implementation that accepted *any* 9-digit INN and verified the user as a "Business" account.
**Learning:** Mock implementations often prioritize convenience (accepting anything) over security, which can be dangerous if the mock logic leaks into environments where security testing occurs, or if developers rely on it and assume validation is happening elsewhere. Even mocks should fail securely by default.
**Prevention:** Always implement "allowlists" for mocks instead of "allow all". Ensure mocks return errors for unknown inputs, mirroring the behavior of real strict APIs.

## 2026-01-28 - [Business Profile DoS via Default Values]
**Vulnerability:** The `BusinessProfileView` automatically created profiles with empty strings for unique fields (`inn=''`) if a profile didn't exist. This allowed the first user to claim the empty INN, causing `IntegrityError` (DoS) for all subsequent users attempting to access the endpoint.
**Learning:** `get_or_create` is dangerous when used with default values for fields that have `UNIQUE` constraints. Lazy creation of resources should only happen if the unique identifiers are guaranteed to be unique (e.g., user ID), not for business logic fields like tax IDs.
**Prevention:** Avoid side-effects (database writes) in `GET` requests. Use `get_object_or_404` for retrieval and separate explicit `POST` endpoints for creation with proper validation.
