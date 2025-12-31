## 2025-12-31 - [Mock Logic in Production]
**Vulnerability:** The `INNVerificationView` mock logic (used for development verification) was accessible in production environments because it lacked a `DEBUG` mode check. This allowed any user to verify as a business using hardcoded test INNs.
**Learning:** Development shortcuts (mocks) often leak into production if not explicitly guarded. Relying on "I'll replace this later" comments is insufficient.
**Prevention:** Always wrap mock/debug logic in `if settings.DEBUG:` blocks or use dependency injection to swap implementations based on environment.
