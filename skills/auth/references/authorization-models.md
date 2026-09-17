# Authorization Models

## Contents
- RBAC vs ABAC vs ReBAC
- Policy engines
- Deny-by-default enforcement
- Multi-tenant authz + RLS

## RBAC vs ABAC vs ReBAC

| | RBAC | ABAC | ReBAC |
|---|---|---|---|
| Policy unit | role → permission | attribute conditions | subject–relation–object graph |
| Example | `admin` can `delete:post` | `dept == resource.dept AND time < 17:00` | `alice is editor of doc:Q3` |
| Strength | simple, auditable | expressive | hierarchies, sharing, file-system-like |
| Weakness | role explosion when fine-grained | policy authoring + attribute freshness | graph query overhead |

For new systems, OWASP leans toward ABAC/ReBAC for fine-grained object-level decisions; RBAC is fine for simple product roles.

## Policy engines

- **OpenFGA** (Zanzibar-inspired, CNCF) — relationship tuples `(user, relation, object)` + a model DSL. Best for document/file sharing, org hierarchies, multi-tenant role hierarchies.
  ```
  type document
    relations
      define owner: [user]
      define editor: [user]
      define viewer: [user, editor, organization#member]
  // tuple: user:alice  owner  document:report-q3  → can view via owner→editor→viewer
  ```
- **AWS Cedar** — readable RBAC+ABAC DSL, formally verified; Amazon Verified Permissions is the managed form. Good for app-level policies in AWS shops.
- **OPA / Rego** — declarative policy over JSON input; infrastructure-wide (k8s admission, gateways) more than per-object app authz; Rego has a learning curve.

Choose ReBAC (OpenFGA) for sharing/hierarchy, ABAC/Cedar for attribute/context rules, RBAC for simple roles. You can combine (RBAC for coarse, ReBAC for object-level).

## Deny-by-default enforcement

Every request starts forbidden; access is explicitly granted. **Check at the resource, not just the route** — a user allowed `GET /documents/*` is not automatically allowed every document.
```go
func Authz(check Checker) Middleware {
  return func(next http.Handler) http.Handler {
    return http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
      ok, err := check.Allowed(r.Context(), userFrom(r), r.Method, resourceFrom(r))
      if err != nil || !ok { http.Error(w, "forbidden", http.StatusForbidden); return }
      next.ServeHTTP(w, r)
    })
  }
}
```
And at the data layer: `WHERE id=$1 AND tenant_id=$2 AND owner_id=$3` — never `WHERE id=$1` alone (IDOR).

## Multi-tenant authz + RLS

- Put `tenant_id` and the **current-tenant** roles/permissions in the access token (re-issue on tenant switch — don't carry every tenant's roles).
- Validate `tenant_id` from the token at the API edge; scope every query by it.
- Enforce at the DB with Postgres **RLS** (`FORCE`, `SET LOCAL app.current_tenant_id`) as defense-in-depth — see the `postgres` skill. A missing app-side filter then cannot return cross-tenant data, though it can still expose every row visible within the current tenant.
- Never trust a client-supplied tenant id. Use UUIDs (not sequential ids) for public-facing identifiers to resist enumeration. Log tenant context; alert on mismatches.
