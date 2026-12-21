---
categories: [secrets-crypto]
domains: [backend]
---

# Weak Crypto Primitives in Application Code

**MUST NOT** use DES, RC4, MD5, SHA-1, ECB mode, or hand-rolled ciphers in application code; standardize on AES-GCM or ChaCha20-Poly1305 via maintained libraries.

**Why:** Broken primitives are publicly broken — collisions, key recovery, and pattern leakage turn "encrypted" data into readable data.

**Detect:** `DES`, `RC4`, `ECB`, `md5(`, `sha1(` in security paths, `Cipher.getInstance("DES")`, custom XOR/"encryption" functions. Also check: [explicit-cipher-transformation] grep for transformation strings without a mode (Cipher.getInstance("AES")), for /ECB/, and for manual CBC built on a bare block cipher; [hash-output-sizing] grep for `sha1`, `md5`, and truncated digests (`digest()[:16]`, `substr($hash, 0, 16)`) in integrity or identifier code.; [security-bits-floor] grep key configuration for `key_size`, RSA moduli under 3072 bits, and short curves; testssl.sh grade for negotiated strength.; [ephemeral-key-agreement] Static ECDH, `TLS_RSA_*` suites, or a shared symmetric key reused across sessions.

**References:** OWASP Cryptographic Storage Cheat Sheet, CWE-327, NIST SP 800-131A
