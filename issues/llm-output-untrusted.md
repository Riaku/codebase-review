---
categories: [ai-llm, security-practices]
domains: [backend, governance]
---

# Treat LLM output as untrusted input (sanitize before HTML/SQL/shell/URL sinks)

**MUST** sanitize or parameterize every LLM output before it reaches an HTML, SQL, shell, or URL sink.

**Why:** A coerced model emitting markup or queries delivers stored XSS and injection through a path teams assume is safe.

**Detect:** model response rendered via |safe / innerHTML or concatenated into queries or subprocess args. Also check: [agent-output-trust-per-hop] grep inter-agent handoffs for output forwarded to another agent or a sink without re-validation at the consumer (`messages.append(tool_result)`, `publish(agent_output)`).; [output-filter-bypass] locate where the guardrail sits relative to the tool call, query, or response sink, and whether anything else blocks the harmful action.

**References:** OWASP LLM05:2025, CWE-79, CWE-89, CWE-78
