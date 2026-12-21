---
categories: [resilience]
domains: [reliability]
---

# Circuit Breakers

**MUST** open the circuit to a failing dependency after an error threshold, fail through a cool-off, then half-open probe before closing.

**Why:** Endless calls into a dying service waste caller threads and prolong its recovery.

**Detect:** grep `CircuitBreaker`, `resilience4j.circuitbreaker`, `failure_threshold`, `open_duration`; absence on outbound calls is the finding. Also check: [circuit-breaker-state-alerting] Grep breaker wiring and exporters for a state callback or gauge (`onStateChange`, `state_transition`, `circuit_breaker_state`, `resilience4j.circuitbreaker.state`, Hystrix `circuitBreaker.*` events) and alert rules...

**References:** Fowler CircuitBreaker, resilience4j docs, AWS Well-Architected REL11-BP04, CWE-1098
