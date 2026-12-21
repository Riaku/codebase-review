# data

Databases, replication, distributed data, queues, async pipelines, and data/ETL platforms.

## Detection signals

- Migration directories (Alembic, Flyway, Prisma, Goose, Atlas)
- DB clients/drivers in dependencies (PostgreSQL, MySQL, MongoDB, Redis clients)
- Queue clients (Kafka, RabbitMQ, SQS, Celery, Sidekiq, Bull)
- CDC/streaming tooling (Debezium, Flink)
- Data-pipeline tooling (Airflow `dags/` directories, dbt projects, Spark jobs, AWS Glue, Dataflow)

## Stack quick-map

- Any SQL-backed service → database
- Queues/workers present → messaging-async
- Multiple datastores or replication/sharding configured → distributed-systems
- ETL/ELT jobs, dbt models, or a warehouse load → data-pipelines
- Warehouse or lake holds personal data → compliance-privacy
- Test fixtures or seed data present → testing-strategy
- Models trained or evaluated on repo data → ai-llm
