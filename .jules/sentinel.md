## 2025-12-23 - [Privilege Escalation in Mock Logic]
**Vulnerability:** The `INNVerificationView` in `apps.accounts` contained a mock implementation that accepted *any* 9-digit INN and verified the user as a "Business" account.
**Learning:** Mock implementations often prioritize convenience (accepting anything) over security, which can be dangerous if the mock logic leaks into environments where security testing occurs, or if developers rely on it and assume validation is happening elsewhere. Even mocks should fail securely by default.
**Prevention:** Always implement "allowlists" for mocks instead of "allow all". Ensure mocks return errors for unknown inputs, mirroring the behavior of real strict APIs.

## 2026-01-25 - [DoS via Lazy Creation]
**Vulnerability:** `BusinessProfileView` used `get_or_create` with empty default values (`inn=''`) for a OneToOne field. Because `inn` has a unique constraint, the first user claimed the empty INN, and subsequent users triggered an `IntegrityError` (500 Server Error) causing a denial of service for that endpoint.
**Learning:** Lazy creation (`get_or_create`) is risky when the model has unique constraints other than the primary key/lookup field. If the defaults violate these constraints (e.g., duplicates), it creates a race condition or a persistent error state.
**Prevention:** Avoid `get_or_create` for profile creation if unique fields are required. Prefer explicit creation flows (registration/verification) and use `get_object_or_404` for retrieval. Validate uniqueness in serializers before creation.
