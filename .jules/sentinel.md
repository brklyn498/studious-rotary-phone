## 2025-12-23 - [Privilege Escalation in Mock Logic]
**Vulnerability:** The `INNVerificationView` in `apps.accounts` contained a mock implementation that accepted *any* 9-digit INN and verified the user as a "Business" account.
**Learning:** Mock implementations often prioritize convenience (accepting anything) over security, which can be dangerous if the mock logic leaks into environments where security testing occurs, or if developers rely on it and assume validation is happening elsewhere. Even mocks should fail securely by default.
**Prevention:** Always implement "allowlists" for mocks instead of "allow all". Ensure mocks return errors for unknown inputs, mirroring the behavior of real strict APIs.

## 2026-01-16 - [Mock Logic Leak in Production]
**Vulnerability:** The `INNVerificationView` mock logic was active in all environments, including production (`DEBUG=False`), allowing attackers to verify business accounts using test INNs.
**Learning:** Development-only features (mocks, debug tools) must be explicitly gated behind `if settings.DEBUG` or feature flags. Implicit assumptions that "this is just a mock" can lead to critical bypasses in production.
**Prevention:** Use explicit checks like `if not settings.DEBUG: raise NotImplementedError` at the entry point of any mock-only view or function. Add tests that explicitly verify the feature is DISABLED in production mode.
