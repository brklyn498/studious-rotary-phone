## 2025-12-23 - [Privilege Escalation in Mock Logic]
**Vulnerability:** The `INNVerificationView` in `apps.accounts` contained a mock implementation that accepted *any* 9-digit INN and verified the user as a "Business" account.
**Learning:** Mock implementations often prioritize convenience (accepting anything) over security, which can be dangerous if the mock logic leaks into environments where security testing occurs, or if developers rely on it and assume validation is happening elsewhere. Even mocks should fail securely by default.
**Prevention:** Always implement "allowlists" for mocks instead of "allow all". Ensure mocks return errors for unknown inputs, mirroring the behavior of real strict APIs.

## 2026-01-21 - [Mock Logic Active in Production]
**Vulnerability:** `INNVerificationView` mock logic was accessible in production (`DEBUG=False`), allowing any user to verify a business account using hardcoded test INNs.
**Learning:** Developers often forget to wrap development-only logic (mocks, seeders) in `if settings.DEBUG` blocks, assuming it won't be called or relying on implicit environment separation.
**Prevention:** Explicitly guard all mock/test logic with `if not settings.DEBUG: raise ...` or use dependency injection to swap implementations based on environment.
