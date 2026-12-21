---
categories: [secrets-crypto]
domains: [backend]
---

# bcrypt & Argon2

**SHOULD** use Argon2id (preferred) or bcrypt with cost ≥12 for password hashing; MD5, SHA-1, and bare SHA-256 are unacceptable for credentials.

**Why:** Fast general-purpose hashes let GPUs test billions of guesses per second, cracking weak passwords in hours after a database breach.

**Detect:** `hashlib.md5`, `sha1(` on password fields, `bcrypt.gensalt(rounds=` below 12, absence of `argon2` in dependencies. Also check: [password-salting] Hardcoded `salt =` constants, `md5(password + SALT)`, bcrypt/argon2 calls without per-user salt handling, same hash for duplicate passwords in DB dumps.; [hashing-vs-encryption] `AES`, `encrypt(` near `password` fields, `Fernet`, `cryptography.fernet` applied to user credentials, ORM column named `encrypted_password`.; [kdf-input-handling] grep `password[:N]`, `substr(password`, `md5(password)`, `sha1(password)` inside the hashing helper, and client-side hashing before the request is sent.

**References:** OWASP Password Storage Cheat Sheet, CWE-916, NIST SP 800-63B §5.1.1.2
