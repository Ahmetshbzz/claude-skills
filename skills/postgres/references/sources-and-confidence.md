# Sources and confidence

Last primary-source review: 2026-08-27. PostgreSQL 18.6 was current in the 18 line at review time. Verify the deployed server, extensions, provider, roles, and pooler.

## Primary sources

- [PostgreSQL versioning policy](https://www.postgresql.org/support/versioning/) — supported majors and current minors.
- [PostgreSQL 18 documentation](https://www.postgresql.org/docs/18/) — matching release manual.
- [Date and time types](https://www.postgresql.org/docs/current/datatype-datetime.html) — timestamp semantics.
- [Constraints](https://www.postgresql.org/docs/18/ddl-constraints.html) — uniqueness, foreign keys, and indexing considerations.
- [Configuration functions](https://www.postgresql.org/docs/18/functions-admin.html) — `set_config` and session/transaction settings.
- [Row security](https://www.postgresql.org/docs/current/ddl-rowsecurity.html) — owners, bypass, policy semantics, and race considerations.
- [`SECURITY DEFINER`](https://www.postgresql.org/docs/current/sql-createfunction.html) — trusted `search_path` requirements.
- [Backup and restore](https://www.postgresql.org/docs/current/backup.html) — logical/physical/PITR mechanisms.

## Confidence

- High: SQL and plans executed against the deployed version, roles, data distribution, and pool mode.
- Medium: official PostgreSQL behavior not yet tested under provider/pooler/extension constraints.
- Low: index, key, partition, migration, or performance advice without production-like measurement.
- Reverify on minor/major, extension, pooler, role, schema, data distribution, or managed-service changes.
