---
categories: [mobile]
domains: [mobile]
---

# Mobile Secure Storage (Keychain/Keystore)

**MUST NOT** store tokens, credentials, or PII in SharedPreferences, UserDefaults, plaintext files, or web localStorage; use Keychain (iOS) or EncryptedSharedPreferences backed by the Keystore (Android).

**Why:** Rooted or backed-up devices expose world-readable storage, handing attackers live session tokens and personal data.

**Detect:** grep `SharedPreferences`, `UserDefaults`, `localStorage` near `token`, `password`, `api_key`; check for `kSecAttrAccessible` (`*ThisDeviceOnly` for secrets) / `EncryptedSharedPreferences`; check `AndroidManifest.xml` for `android:allowBackup="true"` (or missing `android:allowBackup="false"` / `dataExtractionRules`) and iOS sensitive files missing `isExcludedFromBackup`.

**References:** OWASP MASVS-STORAGE-1, OWASP MASVS-STORAGE-2, CWE-922, CWE-312, NIST SP 800-63B
