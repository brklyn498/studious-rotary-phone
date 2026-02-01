## 2025-12-23 - [Privilege Escalation in Mock Logic]
**Vulnerability:** The `INNVerificationView` in `apps.accounts` contained a mock implementation that accepted *any* 9-digit INN and verified the user as a "Business" account.
**Learning:** Mock implementations often prioritize convenience (accepting anything) over security, which can be dangerous if the mock logic leaks into environments where security testing occurs, or if developers rely on it and assume validation is happening elsewhere. Even mocks should fail securely by default.
**Prevention:** Always implement "allowlists" for mocks instead of "allow all". Ensure mocks return errors for unknown inputs, mirroring the behavior of real strict APIs.

## 2026-02-01 - [DoS via Auto-Creation of Invalid Unique Fields]
**Vulnerability:** `BusinessProfileView` used `get_or_create` with an empty string for the unique `inn` field (`defaults={'inn': ''}`). This allowed the first user to create a broken profile, but caused an `IntegrityError` (500) for all subsequent users, creating a Denial of Service condition for the endpoint.
**Learning:** `get_or_create` is convenient but dangerous if default values violate database constraints (like uniqueness). Auto-creating "placeholder" records for unique entities is an anti-pattern that leads to collisions.
**Prevention:** Do not auto-create records with invalid or placeholder data for unique fields. Use `get_object_or_404` for retrieval, and force explicit creation flows (POST/PUT) that validate required unique fields.
