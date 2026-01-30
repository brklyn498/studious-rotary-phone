## 2025-12-23 - [Privilege Escalation in Mock Logic]
**Vulnerability:** The `INNVerificationView` in `apps.accounts` contained a mock implementation that accepted *any* 9-digit INN and verified the user as a "Business" account.
**Learning:** Mock implementations often prioritize convenience (accepting anything) over security, which can be dangerous if the mock logic leaks into environments where security testing occurs, or if developers rely on it and assume validation is happening elsewhere. Even mocks should fail securely by default.
**Prevention:** Always implement "allowlists" for mocks instead of "allow all". Ensure mocks return errors for unknown inputs, mirroring the behavior of real strict APIs.

## 2026-01-30 - [Insecure Default Configuration Persistence]
**Vulnerability:** `SECRET_KEY` in `production.py` fell back to a hardcoded insecure default from `base.py` because it was not explicitly required to be present in environment variables.
**Learning:** Default values in base settings can be dangerous "footguns" for production if they are valid but insecure. Inheritance patterns (importing `*` from base) obscure which settings are actually effective.
**Prevention:** In production settings, explicitly validate critical security variables using `os.environ.get()` and raise `ImproperlyConfigured` if they are missing or match the insecure default. Don't rely on implicit overriding.
