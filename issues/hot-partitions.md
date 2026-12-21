---
categories: [database]
domains: [data]
---

# Hot Partitions

**MUST** distribute write load across distributed shards or write-saturated partitions so no single shard/partition absorbs a disproportionate share of traffic.

**Why:** In distributed datastores (DynamoDB, Cassandra, sharded Postgres) or write-saturated tables, keying on a monotonic value like today's date sends every current write to one node/partition while others idle. (For single-node Postgres retention, `PARTITION BY RANGE (ts)` is standard until write contention justifies hash sub-partitioning.)

**Detect:** Look for distributed shard/partition keys built solely from `CURRENT_DATE`, timestamps, or auto-increment IDs with no salting/hash sub-partitioning on high-write tables, and check per-partition write metrics for skew.

**Bad:**
```sql
CREATE TABLE events (
    id bigserial,
    created_at timestamptz,
    payload jsonb
) PARTITION BY RANGE (created_at);
-- every insert today hits one partition
```

**Good:**
```sql
CREATE TABLE events (
    id bigserial,
    user_id bigint,
    created_at timestamptz,
    payload jsonb
) PARTITION BY RANGE (created_at);
-- Postgres allows one strategy per table: range on created_at, then hash each
-- child on user_id so a day's writes spread over N sub-partitions
CREATE TABLE events_2026_10 PARTITION OF events
    FOR VALUES FROM ('2026-10-01') TO ('2026-11-01')
    PARTITION BY HASH (user_id);
CREATE TABLE events_2026_10_p0 PARTITION OF events_2026_10
    FOR VALUES WITH (MODULUS 4, REMAINDER 0);
CREATE TABLE events_2026_10_p1 PARTITION OF events_2026_10
    FOR VALUES WITH (MODULUS 4, REMAINDER 1);
CREATE TABLE events_2026_10_p2 PARTITION OF events_2026_10
    FOR VALUES WITH (MODULUS 4, REMAINDER 2);
CREATE TABLE events_2026_10_p3 PARTITION OF events_2026_10
    FOR VALUES WITH (MODULUS 4, REMAINDER 3);
```

**References:** AWS Well-Architected hot-partition guidance, Azure Storage partition keys, Cassandra monotonic-key anti-patterns
