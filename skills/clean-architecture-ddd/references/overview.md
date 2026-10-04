# Clean Architecture + DDD — Overview

## Layered dependency flow

```
+-----------------------------------------+
|  Infrastructure / Adapter               |  (HTTP, DB, Kafka, Email)
|  - implements port interfaces           |
+--------------------+--------------------+
                     | depends on
+--------------------v--------------------+
|  Application (Use Cases)                |  (Commands, Queries, Handlers)
|  - orchestrates domain                  |
+--------------------+--------------------+
                     | depends on
+--------------------v--------------------+
|  Domain (Business Logic)                |  (Aggregates, VO, Events, Services)
|  - NO outer imports                     |
+-----------------------------------------+
```

**The iron rule:** the domain imports nothing. The arrow never reverses — that is dependency inversion.

## Bounded context

A large system is divided into small domains. Each context has its own ubiquitous language, model, and database.

```
E-Commerce Platform
|- Ordering Context          (Order, OrderLine, Cart)
|- Catalog Context           (Product, Category, Inventory)
|- Pricing Context           (Price, Discount, Promotion)
|- Payments Context          (Payment, Refund, PaymentMethod)
|- Shipping Context          (Shipment, Carrier, TrackingNumber)
|- Customer Context          (Customer, Address, Profile)
|- Notification Context      (Email, SMS, Push)
```

Between contexts:
- No direct references
- Event-driven integration: `OrderSubmitted` is consumed by Shipping and Notification
- Each context owns its database

## Clean Architecture folder layout (language-agnostic)

```
src/
├── domain/                          # Core - imports nothing
│   ├── order/
│   │   ├── order.go                # Aggregate root
│   │   ├── order_line.go           # Child entity
│   │   ├── events.go               # Domain events
│   │   └── repository.go           # Interface (port)
│   └── shared/
│       ├── money.go                # Shared VO
│       └── event.go                # DomainEvent interface
├── application/                     # Use cases
│   ├── order/
│   │   ├── commands/
│   │   └── queries/
├── infrastructure/                  # Connections to the outside world
│   ├── persistence/postgres/
│   ├── messaging/kafka/
│   └── http/
└── cmd/api/main.go                  # Wire everything
```

## Trade-offs

| Pattern | Use it | Do not use it |
|---|---|---|
| DDD tactical patterns | Complex business logic, core domain | CRUD app, prototype |
| CQRS | Read-heavy, distinct read and write models | Read roughly equals write, simple model |
| Event Sourcing | Audit plus temporal queries plus eventual consistency is acceptable | CRUD, team not ready |
| Clean Architecture | Systems that will live six months or more | A script, one person, one week |
| Bounded Contexts | Team of 5+, three or more subdomains | One domain, two people |
