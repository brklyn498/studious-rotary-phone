## 2025-12-23 - [Privilege Escalation in Mock Logic]
**Vulnerability:** The `INNVerificationView` in `apps.accounts` contained a mock implementation that accepted *any* 9-digit INN and verified the user as a "Business" account.
**Learning:** Mock implementations often prioritize convenience (accepting anything) over security, which can be dangerous if the mock logic leaks into environments where security testing occurs, or if developers rely on it and assume validation is happening elsewhere. Even mocks should fail securely by default.
**Prevention:** Always implement "allowlists" for mocks instead of "allow all". Ensure mocks return errors for unknown inputs, mirroring the behavior of real strict APIs.

## 2026-01-22 - [Unhandled Unique Constraint in Registration]
**Vulnerability:** The `UserCreateSerializer` allowed `inn` input for business users but relied on database-level unique constraints for `BusinessProfile`. Registering a duplicate INN caused an unhandled `IntegrityError` (500 Server Error).
**Learning:** Database constraints are the last line of defense, not the first. Reliance on them for user input validation leads to poor UX (500 errors) and potential DoS vectors if error handling is resource-intensive.
**Prevention:** Always explicitly validate unique fields in the serializer's `validate` method using `exists()` checks before attempting to save, ensuring a proper 400 Bad Request response.
