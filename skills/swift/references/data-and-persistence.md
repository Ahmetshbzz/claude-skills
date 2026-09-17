# Data and persistence (SwiftData first)

## Contents
- Storage decision table
- SwiftData setup and modeling
- Queries
- Inheritance
- Migrations
- Concurrency: @ModelActor
- CloudKit sync
- Core Data interop
- Keychain

## Storage decision table

| Data | Store |
|---|---|
| Domain objects, relationships, queries | SwiftData |
| Tokens, credentials, anything secret | Keychain |
| Small scalar preferences | UserDefaults / `@AppStorage` |
| Large blobs (media, exports) | Files in the app container; store URLs or identifiers in SwiftData |
| Cross-device sync of user data | SwiftData plus CloudKit, or CloudKit directly for shared and public databases |
| Cache that may vanish | `URLCache` or the Caches directory |

## SwiftData setup and modeling

```swift
@Model
final class Trip {
  #Unique<Trip>([\.externalID])
  #Index<Trip>([\.startDate])

  var externalID: UUID
  var name: String
  var startDate: Date
  @Relationship(deleteRule: .cascade, inverse: \Stop.trip)
  var stops: [Stop] = []
  @Attribute(.externalStorage) var coverImage: Data?

  init(externalID: UUID = UUID(), name: String, startDate: Date) { … }
}

@main struct MyApp: App {
  var body: some Scene {
    WindowGroup { ContentView() }
      .modelContainer(for: Trip.self)     // expand to [Trip.self, …] as schema grows
  }
}
```

- Models are classes; keep them data-shaped (computed helpers fine, services out).
- `#Unique` for natural keys (upsert semantics), `#Index` for hot query fields.
- `.externalStorage` for big binary attributes; relationships always declare delete rules and inverses explicitly.

## Queries

```swift
struct TripsView: View {
  @Query(filter: #Predicate<Trip> { $0.startDate > .now },
         sort: \Trip.startDate) private var upcoming: [Trip]
}
```

- `@Query` for view-driven fetches (live-updating); `FetchDescriptor` + `modelContext.fetch` for imperative work (`fetchLimit`, `propertiesToFetch`, batching).
- `#Predicate` is type-checked Swift — keep predicates simple; complex graph filtering often belongs in memory after a narrow fetch.
- Write through `modelContext`; autosave is on in the main context — explicit `try modelContext.save()` at transaction boundaries you care about.

## Inheritance

`@Model` classes can subclass other `@Model` classes:

```swift
@Model class Trip { var name: String; var startDate: Date; … }

@available(iOS 26, *)
@Model final class BusinessTrip: Trip {
  var costCenter: String
  var approver: String?
}
```

- Queries on the superclass return the full hierarchy; filter by subtype with `is`
  checks or casts inside predicates.
- Use it only for true is-a hierarchies with shared queries ("all trips regardless
  of kind"). If subtypes are never queried together, prefer composition or
  protocols — deep hierarchies make every query pay the polymorphism cost.
- Requires a schema generation that supports inheritance. Gate with availability
  and include it in your migration plan.

## Migrations

- Additive changes (new optional/defaulted properties) migrate lightweight — still test with a copy of a real store.
- Anything structural: `VersionedSchema` + `SchemaMigrationPlan` with `.lightweight`/`.custom` stages:

```swift
enum MigrationPlan: SchemaMigrationPlan {
  static var schemas: [any VersionedSchema.Type] { [SchemaV1.self, SchemaV2.self] }
  static var stages: [MigrationStage] {
    [.custom(fromVersion: SchemaV1.self, toVersion: SchemaV2.self,
             willMigrate: nil,
             didMigrate: { ctx in /* backfill new fields */ try ctx.save() })]
  }
}
```

- Never rename/retype a property without a versioned schema — silent data loss. Keep V1 types frozen in code for as long as users can upgrade from them.

## Concurrency: @ModelActor

ModelContext is not Sendable; off-main work gets its own actor + context:

```swift
@ModelActor
actor Importer {
  func importTrips(from data: Data) throws -> Int {
    let dtos = try JSONDecoder().decode([TripDTO].self, from: data)
    for dto in dtos { modelContext.insert(Trip(dto: dto)) }
    try modelContext.save()
    return dtos.count
  }
}

let importer = Importer(modelContainer: container)   // pass container, not context
let count = try await importer.importTrips(from: payload)
```

Pass model **identifiers** (`PersistentIdentifier`) across actors, never live model objects. UI reads happen on the main context; background writes propagate automatically.

## CloudKit sync

- `ModelConfiguration(cloudKitDatabase: .automatic)` syncs the private DB. CloudKit rules apply: all properties optional or defaulted, all relationships optional, no unique constraints — design the schema for this from day one if sync is on the roadmap.
- Deterministic conflict policy (last-writer-wins per field is the default; model merge-sensitive data as append-only events if that's not acceptable).
- Shared/public databases or fine-grained control → drop to CKSyncEngine/CloudKit directly.

## Core Data interop

Same store format. Keep Core Data when you depend on `NSFetchedResultsController`-scale list performance, on abstract or complex managed-object features SwiftData does not yet cover, or on an existing mature stack — do not rewrite working persistence for fashion. New apps: SwiftData.

## Keychain

Use one small typed Keychain boundary or a vetted dependency; never scatter `SecItem*` dictionaries through product code. Implement update-first upsert semantics so a failed replacement cannot destroy the existing secret. Test duplicate item, access control, protected-data lock, biometric change, access group, restore, migration, rotation, and failure between update/add steps.

`ThisDeviceOnly` unless you explicitly want iCloud Keychain sync; `kSecAttrAccessGroup` for app-group/extension sharing; biometric-gated items via `SecAccessControl`.
