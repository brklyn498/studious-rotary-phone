## 2025-12-23 - [Privilege Escalation in Mock Logic]
**Vulnerability:** The `INNVerificationView` in `apps.accounts` contained a mock implementation that accepted *any* 9-digit INN and verified the user as a "Business" account.
**Learning:** Mock implementations often prioritize convenience (accepting anything) over security, which can be dangerous if the mock logic leaks into environments where security testing occurs, or if developers rely on it and assume validation is happening elsewhere. Even mocks should fail securely by default.
**Prevention:** Always implement "allowlists" for mocks instead of "allow all". Ensure mocks return errors for unknown inputs, mirroring the behavior of real strict APIs.

## 2025-12-24 - [Insecure Default Configuration in Production]
**Vulnerability:** The production settings (`backend/config/settings/production.py`) inherited a default insecure `SECRET_KEY` from `base.py` without validation, allowing the application to start in production mode with a known secret key if the environment variable was missing.
**Learning:** Default values in base settings can be dangerous "footguns". While convenient for development, they can silently undermine production security if not explicitly overridden or validated.
**Prevention:** In production settings, explicitly validate that critical secrets (like `SECRET_KEY`) are present and distinct from development defaults. Use `ImproperlyConfigured` to crash early if the environment is insecure.
