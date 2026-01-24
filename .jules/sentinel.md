## 2025-12-23 - [Privilege Escalation in Mock Logic]
**Vulnerability:** The `INNVerificationView` in `apps.accounts` contained a mock implementation that accepted *any* 9-digit INN and verified the user as a "Business" account.
**Learning:** Mock implementations often prioritize convenience (accepting anything) over security, which can be dangerous if the mock logic leaks into environments where security testing occurs, or if developers rely on it and assume validation is happening elsewhere. Even mocks should fail securely by default.
**Prevention:** Always implement "allowlists" for mocks instead of "allow all". Ensure mocks return errors for unknown inputs, mirroring the behavior of real strict APIs.

## 2026-01-24 - [DoS via Implicit Resource Creation]
**Vulnerability:** The `BusinessProfileView` endpoint (`GET /users/me/business/`) implicitly created a new `BusinessProfile` with an empty INN if one didn't exist. Since `inn` is a unique field, this caused an `IntegrityError` (500 Server Error) for any subsequent user attempting to access the endpoint without a profile, effectively blocking them.
**Learning:** `get_or_create` should be used with extreme caution in GET requests, especially when default values involve unique fields. GET requests should be idempotent and generally side-effect free. Implicit creation of resources with invalid/empty unique keys creates easy DoS vectors.
**Prevention:** Avoid side effects in GET requests. If a resource doesn't exist, return 404. Require explicit creation via POST with proper validation of unique fields.
