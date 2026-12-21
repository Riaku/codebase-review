---
categories: [seo-web-quality]
domains: [frontend]
---

# Robots.txt & noindex Governance

**MUST** treat robots.txt as a crawl-traffic control, never a security control, and keep `noindex` meta/X-Robots-Tag policy deliberate per environment (staging MUST be noindex).

**Why:** robots.txt does not hide URLs (crawlers still see linked URLs), and a missing staging `noindex` leaks pre-release content into the index.

**Detect:** fetch `/robots.txt` on every environment; grep responses for `X-Robots-Tag`; check staging for `noindex, nofollow`; verify admin/internal paths are noindex not just disallowed. Also check: [ai-crawler-user-agent-policy] `curl -s https://example.com/robots.txt | grep -i '^user-agent: .*\(gptbot\|claudebot\|ccbot\|google-extended\|perplexitybot\)'`; flag a public content site whose robots.txt has only the `*` group, and an AI group...

**References:** Google Search Central robots.txt docs, robots.txt Exclusion Standard RFC 9309, CWE-538
