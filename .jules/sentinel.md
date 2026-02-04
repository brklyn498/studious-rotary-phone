## 2025-12-23 - [Privilege Escalation in Mock Logic]
**Vulnerability:** The `INNVerificationView` in `apps.accounts` contained a mock implementation that accepted *any* 9-digit INN and verified the user as a "Business" account.
**Learning:** Mock implementations often prioritize convenience (accepting anything) over security, which can be dangerous if the mock logic leaks into environments where security testing occurs, or if developers rely on it and assume validation is happening elsewhere. Even mocks should fail securely by default.
**Prevention:** Always implement "allowlists" for mocks instead of "allow all". Ensure mocks return errors for unknown inputs, mirroring the behavior of real strict APIs.

## 2026-02-04 - [DoS via `get_or_create` Default Values]
**Vulnerability:** The `BusinessProfileView` used `get_or_create` with an empty string default for the unique `inn` field. This allowed one user to create a profile with `inn=''`, but subsequent users caused an `IntegrityError` (Server 500) when the system attempted to create another profile with the same empty INN, resulting in a Denial of Service.
**Learning:** Using `get_or_create` on models with unique constraints requires careful consideration of the default values. If the default value for a unique field is constant (like `''`), it can only be used once globally.
**Prevention:** Avoid using `get_or_create` with constant defaults for unique fields. Use `get_object_or_404` for retrieval if the object is expected to exist, or handle the unique constraint violation explicitly.
