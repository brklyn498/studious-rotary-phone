## 2025-12-23 - [Privilege Escalation in Mock Logic]
**Vulnerability:** The `INNVerificationView` in `apps.accounts` contained a mock implementation that accepted *any* 9-digit INN and verified the user as a "Business" account.
**Learning:** Mock implementations often prioritize convenience (accepting anything) over security, which can be dangerous if the mock logic leaks into environments where security testing occurs, or if developers rely on it and assume validation is happening elsewhere. Even mocks should fail securely by default.
**Prevention:** Always implement "allowlists" for mocks instead of "allow all". Ensure mocks return errors for unknown inputs, mirroring the behavior of real strict APIs.

## 2026-01-29 - [DoS via Unique Constraint on Default Values]
**Vulnerability:** `BusinessProfileView.get_object` used `get_or_create` with default `inn=''`. Since `inn` is unique, only one empty profile could exist. Subsequent users triggering this view (e.g., checking status) caused a 500 IntegrityError, effectively denying service to the feature.
**Learning:** `get_or_create` is dangerous when used with unique fields that have a fixed default value (like empty string). It assumes the default state is shareable or unique per user, but database constraints apply globally.
**Prevention:** Do not use `get_or_create` for unique resources where the default state violates uniqueness. Use `get_object_or_404` or specific lookup logic, and ensure creation only happens with valid, unique data.
