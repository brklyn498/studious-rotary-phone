## 2025-12-23 - [Privilege Escalation in Mock Logic]
**Vulnerability:** The `INNVerificationView` in `apps.accounts` contained a mock implementation that accepted *any* 9-digit INN and verified the user as a "Business" account.
**Learning:** Mock implementations often prioritize convenience (accepting anything) over security, which can be dangerous if the mock logic leaks into environments where security testing occurs, or if developers rely on it and assume validation is happening elsewhere. Even mocks should fail securely by default.
**Prevention:** Always implement "allowlists" for mocks instead of "allow all". Ensure mocks return errors for unknown inputs, mirroring the behavior of real strict APIs.

## 2026-01-27 - [DoS via Default Values in get_or_create]
**Vulnerability:** The `BusinessProfileView` used `get_or_create` with default empty strings (`inn=''`) for a unique field (`inn`). This meant only one unverified user could exist in the system at a time; subsequent users triggered an `IntegrityError`, causing a Denial of Service.
**Learning:** `get_or_create` is convenient but dangerous when used with default values for fields with `unique=True` constraints. If the default value isn't unique per user, it creates a race condition or a single-slot resource that blocks everyone else.
**Prevention:** Avoid `get_or_create` for unique fields unless the default value is guaranteed to be unique (e.g., UUID) or if the field allows NULLs and you specifically want to handle that. For required unique fields, force explicit creation via POST/PUT with validation.
