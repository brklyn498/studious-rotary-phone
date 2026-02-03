## 2025-12-23 - [Privilege Escalation in Mock Logic]
**Vulnerability:** The `INNVerificationView` in `apps.accounts` contained a mock implementation that accepted *any* 9-digit INN and verified the user as a "Business" account.
**Learning:** Mock implementations often prioritize convenience (accepting anything) over security, which can be dangerous if the mock logic leaks into environments where security testing occurs, or if developers rely on it and assume validation is happening elsewhere. Even mocks should fail securely by default.
**Prevention:** Always implement "allowlists" for mocks instead of "allow all". Ensure mocks return errors for unknown inputs, mirroring the behavior of real strict APIs.

## 2026-02-03 - [IntegrityError DoS in Business Profiles]
**Vulnerability:** `BusinessProfileView` used `get_or_create` with empty default values for unique fields (`inn`), causing `IntegrityError` (500 Internal Server Error) when multiple users without profiles accessed the endpoint. This acted as a Denial of Service. Additionally, `INNVerificationView` failed to handle unique constraint violations for concurrent INN verifications.
**Learning:** Using `get_or_create` with default values for `unique=True` fields is dangerous if the default value is constant (e.g., empty string). It guarantees a collision for the second record.
**Prevention:** Avoid `get_or_create` for unique fields unless the default value is also unique (e.g., UUID). Use `get_object_or_404` for retrieval and separate creation logic. explicitly handle `IntegrityError` or check existence before creating records with user-supplied unique data.
