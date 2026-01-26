## 2025-12-23 - [Privilege Escalation in Mock Logic]
**Vulnerability:** The `INNVerificationView` in `apps.accounts` contained a mock implementation that accepted *any* 9-digit INN and verified the user as a "Business" account.
**Learning:** Mock implementations often prioritize convenience (accepting anything) over security, which can be dangerous if the mock logic leaks into environments where security testing occurs, or if developers rely on it and assume validation is happening elsewhere. Even mocks should fail securely by default.
**Prevention:** Always implement "allowlists" for mocks instead of "allow all". Ensure mocks return errors for unknown inputs, mirroring the behavior of real strict APIs.

## 2026-01-26 - [DoS via Auto-Creation of Unique Constraint Records]
**Vulnerability:** `BusinessProfileView` used `get_or_create` with default empty strings for unique fields (`inn`), allowing one user to claim the 'empty' state and causing IntegrityErrors for all subsequent users.
**Learning:** Avoid `get_or_create` with defaults that violate unique constraints if multiple records could use those defaults. Use explicit creation flows or handle existence checks safely.
**Prevention:** Return 404 for missing resources instead of auto-creating invalid/empty ones, especially when unique constraints are involved.
