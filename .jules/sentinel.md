## 2025-12-23 - [Privilege Escalation in Mock Logic]
**Vulnerability:** The `INNVerificationView` in `apps.accounts` contained a mock implementation that accepted *any* 9-digit INN and verified the user as a "Business" account.
**Learning:** Mock implementations often prioritize convenience (accepting anything) over security, which can be dangerous if the mock logic leaks into environments where security testing occurs, or if developers rely on it and assume validation is happening elsewhere. Even mocks should fail securely by default.
**Prevention:** Always implement "allowlists" for mocks instead of "allow all". Ensure mocks return errors for unknown inputs, mirroring the behavior of real strict APIs.

## 2025-12-23 - [DoS via Implicit Resource Creation]
**Vulnerability:** The `BusinessProfileView` automatically tried to create a blank Business Profile on GET requests if one didn't exist. Since `inn` (Tax ID) must be unique, the first user claimed the empty string `""` INN, causing `IntegrityError` (500) for all subsequent users attempting to access their profile.
**Learning:** `get_or_create` with default empty values on unique fields creates a race condition/singleton state that blocks other users. GET requests should generally be idempotent and safe, not side-effecting (creation).
**Prevention:** Avoid `get_or_create` in GET handlers unless the unique constraints are fully covered by the user scope (e.g., OneToOneField alone). For fields like `inn` that must be unique globally, never auto-create with a default value.
