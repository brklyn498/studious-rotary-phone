## 2025-12-23 - [Privilege Escalation in Mock Logic]
**Vulnerability:** The `INNVerificationView` in `apps.accounts` contained a mock implementation that accepted *any* 9-digit INN and verified the user as a "Business" account.
**Learning:** Mock implementations often prioritize convenience (accepting anything) over security, which can be dangerous if the mock logic leaks into environments where security testing occurs, or if developers rely on it and assume validation is happening elsewhere. Even mocks should fail securely by default.
**Prevention:** Always implement "allowlists" for mocks instead of "allow all". Ensure mocks return errors for unknown inputs, mirroring the behavior of real strict APIs.

## 2026-01-19 - [Unsecured Mock Logic in Production]
**Vulnerability:** The `INNVerificationView` mock implementation was accessible in production because it lacked a check for `settings.DEBUG`. This allowed potential attackers to use known test credentials to verify business accounts in a production environment.
**Learning:** Mock implementations often serve as backdoors if not explicitly gated. Simply "intending" to replace them with real logic is not enough; the code must actively prevent mock execution in production.
**Prevention:** Always wrap mock logic in `if settings.DEBUG:` blocks or use dependency injection that provides a "fail-safe" implementation (e.g., one that raises `NotImplementedError`) when in production mode.
