# Schema Design

## Contents
- Primary keys
- Data types
- Constraints
- Generated columns
- Normalization

## Primary keys

```sql
-- UUIDv7 (PG18 native) — time-ordered, good B-tree locality
CREATE TABLE events (
  id uuid DEFAULT uuidv7() PRIMARY KEY,
  tenant_id uuid NOT NULL,
  created_at timestamptz NOT NULL DEFAULT now()
);

-- bigint identity — fastest inserts, single-DB, no ID leakage
CREATE TABLE users (id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY);
```
- **UUIDv7**: useful when IDs cross service/DB boundaries and time ordering improves index locality. Public opacity is not authorization and embedded time can be sensitive.
- **bigint identity**: single DB, max insert throughput, no leakage concern.
- UUIDv4 remains valid when random identifiers and compatibility matter; benchmark write locality for hot tables. Prefer `GENERATED ALWAYS AS IDENTITY` over `SERIAL` for new sequence-backed designs.

## Data types

```sql
amount_minor bigint        NOT NULL,
currency     text          NOT NULL CHECK (currency ~ '^[A-Z]{3}$'),
created_at  timestamptz   NOT NULL DEFAULT now(),  -- ALWAYS tz-aware
name        text          NOT NULL,   -- text, not varchar(n) unless length is a business rule
country     char(2)       NOT NULL,   -- fixed-length code, when length IS the constraint
metadata    jsonb,                    -- schemaless extension data; index with GIN
tags        text[],                   -- small, ordered, no FK needed
```
Enums vs lookup tables:
```sql
CREATE TYPE order_status AS ENUM ('pending','confirmed','shipped','cancelled'); -- stable set
-- ALTER TYPE ... ADD VALUE is safe (no rewrite); renaming/removing rewrites the type.
```
Use a lookup table when values change at runtime or need descriptions/metadata/joins.

## Constraints

```sql
-- Add an FK index when delete/update/join/query workloads require it; FKs are not auto-indexed.
ALTER TABLE orders ADD CONSTRAINT fk_tenant FOREIGN KEY (tenant_id) REFERENCES tenants(id);
CREATE INDEX ON orders (tenant_id);            -- mandatory

ALTER TABLE accounts ADD CONSTRAINT chk_balance CHECK (balance >= 0);
ALTER TABLE users ADD CONSTRAINT uq_email UNIQUE (email);

-- no overlapping ranges
ALTER TABLE bookings ADD CONSTRAINT excl EXCLUDE USING GIST (room_id WITH =, during WITH &&);
-- PG18 temporal form:
CREATE TABLE room_bookings (room_id int, during daterange, PRIMARY KEY (room_id, during WITHOUT OVERLAPS));
```
Encode invariants as constraints — the database is the last line of defense.

## Generated columns

```sql
-- virtual (PG18 default): computed on read, no storage
price_with_tax numeric GENERATED ALWAYS AS (price_cents * (1 + tax_rate)) VIRTUAL
-- stored: computed on write, indexable
tsv tsvector GENERATED ALWAYS AS (to_tsvector('english', body)) STORED
```
Both: only immutable functions; `now()` is stable and `random()` is volatile, so neither is allowed. No subqueries, no cross-row refs. Index only `STORED`.

## Normalization

Normalize by default. Denormalize only when (1) profiling proves a JOIN is the bottleneck, (2) the data is append-only/rarely updated (stale denormalization is a consistency bug), and (3) a materialized view won't do. Keep the domain model (entities/aggregates) separate from the DB row shape — map explicitly (see `go-backend`); don't reuse one struct for domain + DB + API.
