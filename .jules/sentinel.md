## 2025-12-23 - [Privilege Escalation in Mock Logic]
**Vulnerability:** The `INNVerificationView` in `apps.accounts` contained a mock implementation that accepted *any* 9-digit INN and verified the user as a "Business" account.
**Learning:** Mock implementations often prioritize convenience (accepting anything) over security, which can be dangerous if the mock logic leaks into environments where security testing occurs, or if developers rely on it and assume validation is happening elsewhere. Even mocks should fail securely by default.
**Prevention:** Always implement "allowlists" for mocks instead of "allow all". Ensure mocks return errors for unknown inputs, mirroring the behavior of real strict APIs.

## 2026-01-20 - [Mock Logic Exposure in Production]
**Vulnerability:** The `INNVerificationView` mock implementation was accessible in production because it lacked a `DEBUG` mode check.
**Learning:** Mock implementations inside views are dangerous if not strictly gated. Django tests default to `DEBUG=False`, which can mask the fact that your "dev-only" logic might be running in production if you only test "happy paths" in dev mode.
**Prevention:** Always wrap mock/dev-only logic in `if settings.DEBUG:` blocks. When testing dev-only features, explicitly use `@override_settings(DEBUG=True)` and be aware of middleware side effects (like Debug Toolbar).
