## 2025-12-23 - [Privilege Escalation in Mock Logic]
**Vulnerability:** The `INNVerificationView` in `apps.accounts` contained a mock implementation that accepted *any* 9-digit INN and verified the user as a "Business" account.
**Learning:** Mock implementations often prioritize convenience (accepting anything) over security, which can be dangerous if the mock logic leaks into environments where security testing occurs, or if developers rely on it and assume validation is happening elsewhere. Even mocks should fail securely by default.
**Prevention:** Always implement "allowlists" for mocks instead of "allow all". Ensure mocks return errors for unknown inputs, mirroring the behavior of real strict APIs.

## 2026-02-05 - BusinessProfile DoS Fix
**Vulnerability:** `BusinessProfileView` used `get_or_create` with `inn=''` (empty string) as a default. Since `inn` is unique, this caused `IntegrityError` (500) for the second user accessing the view, as `inn=''` already existed.
**Learning:** Avoid `get_or_create` on models with unique fields if the default value for those fields is constant (like `''`). It works for the first user but crashes for everyone else.
**Prevention:** Use `get_object_or_404` for retrieval. Handle creation explicitly via POST/CreateView, ensuring unique fields are validated and provided.
