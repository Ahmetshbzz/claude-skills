# Next.js App Router — Patterns

## Server Actions

```ts
"use server";
import { z } from "zod";
import { revalidateTag } from "next/cache";
import { redirect } from "next/navigation";

const CreatePostSchema = z.object({
  title: z.string().min(1).max(200),
  content: z.string().min(10),
});

export async function createPost(formData: FormData) {
  const parsed = CreatePostSchema.safeParse(Object.fromEntries(formData));
  if (!parsed.success) {
    return { error: "validation failed", fields: parsed.error.flatten().fieldErrors };
  }
  const user = await getCurrentUser();
  if (!user) return { error: "unauthorized" };

  await db.insert(posts).values({ ...parsed.data, authorId: user.id });

  revalidateTag("posts");
  redirect(`/blog`);
}
```

Never put `redirect()` inside a try/catch in a Server Action — it signals by throwing, and catching it turns a redirect into an error.

## Streaming with Suspense

```tsx
export default async function BlogPage() {
  return (
    <div>
      <Suspense fallback={<FeaturedPostSkeleton />}>
        <FeaturedPost />  {/* slow — arrives later */}
      </Suspense>
      <Suspense fallback={<PostListSkeleton />}>
        <PostList />      {/* fast — arrives first */}
      </Suspense>
    </div>
  );
}
```

## Partial prerendering

```ts
// next.config.ts
const config: NextConfig = {
  experimental: {
    ppr: "incremental",
    reactCompiler: true,
  },
};
```

```tsx
export const experimental_ppr = true;

export default function HomePage() {
  return (
    <>
      <Hero />  {/* static */}
      <Suspense fallback={<UserBar />}>
        <UserGreeting />  {/* dynamic — reads cookies() */}
      </Suspense>
    </>
  );
}
```

## next-intl routing

```ts
// i18n/routing.ts
export const routing = defineRouting({
  locales: ["tr", "en"],
  defaultLocale: "tr",
  localePrefix: "as-needed",
});
```

```ts
// middleware.ts
import createMiddleware from "next-intl/middleware";
export default createMiddleware(routing);
export const config = { matcher: ["/((?!api|_next|_vercel|.*\\..*).*)"] };
```

## Data fetching patterns

```ts
// React cache — deduplicated within one request
export const getPost = cache(async (slug: string) => {
  return db.query.posts.findFirst({ where: eq(posts.slug, slug), with: { author: true } });
});

// The "use cache" directive
export async function getPublishedPosts() {
  "use cache";
  return db.query.posts.findMany({
    where: eq(posts.published, true),
    orderBy: desc(posts.createdAt),
  });
}
```

## Middleware — auth and i18n

```ts
export async function middleware(request: NextRequest) {
  const { pathname } = request.nextUrl;
  const pathWithoutLocale = pathname.replace(/^\/(tr|en)/, "");

  if (PROTECTED_PATHS.some((p) => pathWithoutLocale.startsWith(p))) {
    const token = request.cookies.get("auth_token")?.value;
    if (!token || !(await verifyJwt(token))) {
      return NextResponse.redirect(new URL("/login", request.url));
    }
  }

  return intlMiddleware(request);
}
```

Middleware runs on the edge runtime — bcrypt and heavy cryptography do not work there.

## Drizzle schema example

```ts
export const posts = pgTable("posts", {
  id: uuid("id").defaultRandom().primaryKey(),
  slug: text("slug").notNull().unique(),
  title: text("title").notNull(),
  content: text("content").notNull(),
  published: boolean("published").default(false).notNull(),
  authorId: uuid("author_id").references(() => users.id).notNull(),
  createdAt: timestamp("created_at").defaultNow().notNull(),
});
```

## Common traps

1. **`"use client"` placed too high** — it turns the whole subtree into client components. Put it on interactive leaves only.
2. **An async Client Component** — a TypeScript error. Only Server Components may be async.
3. **`params` and `searchParams` are promises** — await them.
4. **The `NEXT_PUBLIC_` prefix exposes a value to the client** — secrets stay server-side.
5. **`cookies()` is async** — await it.
6. **Fetch defaults to `no-store`** — set caching explicitly with `cache: "force-cache"` or a revalidate interval.
7. **Parallel route slots** — a `@modal` slot must be passed through the root layout.
