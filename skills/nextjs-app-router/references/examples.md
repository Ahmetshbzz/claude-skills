# Next.js App Router — Code Examples

## Server Component — blog post

```tsx
// app/[locale]/blog/[slug]/page.tsx
export default async function BlogPost({
  params,
}: {
  params: Promise<{ slug: string; locale: string }>;
}) {
  const { slug } = await params;
  const post = await getPost(slug);
  if (!post) notFound();

  return (
    <article className="prose max-w-3xl mx-auto">
      <h1>{post.title}</h1>
      <MDXRemote source={post.content} />
    </article>
  );
}

export async function generateMetadata({ params }: { params: Promise<{ slug: string }> }) {
  const { slug } = await params;
  const post = await getPost(slug);
  return {
    title: post?.title ?? "Post not found",
    description: post?.excerpt,
    openGraph: { title: post?.title, images: [post?.coverImage] },
  };
}
```

`params` is a promise in current Next.js — awaiting it is required, and `generateMetadata` receives the same promise shape.

## Client Component — like button

```tsx
"use client";

export function LikeButton({ postId, initialCount }: Props) {
  const [count, setCount] = useState(initialCount);
  const [pending, setPending] = useState(false);

  return (
    <button
      disabled={pending}
      onClick={async () => {
        setPending(true);
        setCount(c => c + 1);  // optimistic
        await likePost(postId);
        setPending(false);
      }}
    >
      {count}
    </button>
  );
}
```

The component is a leaf, so `"use client"` reaches only this subtree rather than the page.

## Server Action with useActionState

```tsx
"use client";
import { useActionState } from "react";
import { useFormStatus } from "react-dom";
import { createPost } from "@/lib/actions";

export function NewPostForm() {
  const [state, action, isPending] = useActionState(createPost, null);

  return (
    <form action={action}>
      <input name="title" aria-invalid={!!state?.fields?.title} />
      {state?.fields?.title && <p className="text-destructive">{state.fields.title}</p>}
      <SubmitButton />
    </form>
  );
}

function SubmitButton() {
  const { pending } = useFormStatus();
  return <button disabled={pending}>{pending ? "..." : "Publish"}</button>;
}
```

The form works without JavaScript — the action is a server function, and React upgrades it to a client-side submission when JS is available.

## Route handler

```ts
// app/api/posts/[slug]/route.ts
export async function GET(
  _req: NextRequest,
  { params }: { params: Promise<{ slug: string }> }
) {
  const { slug } = await params;
  const post = await getPost(slug);
  if (!post) return NextResponse.json({ error: "not found" }, { status: 404 });
  return NextResponse.json(post);
}

export async function POST(req: NextRequest) {
  const body = await req.json();
  const parsed = CreatePostSchema.safeParse(body);
  if (!parsed.success) {
    return NextResponse.json({ errors: parsed.error.flatten() }, { status: 400 });
  }
  const post = await createPostInDB(parsed.data);
  return NextResponse.json(post, { status: 201 });
}
```

Every route handler that accepts a body validates it. `await req.json()` returns `unknown` in spirit — treating it as typed is the bug this pattern prevents.

## next-intl — server and client

```tsx
// Server Component
import { getTranslations } from "next-intl/server";

export default async function Page() {
  const t = await getTranslations("home");
  return <h1>{t("title")}</h1>;
}

// Client Component
"use client";
import { useTranslations } from "next-intl";

export function Header() {
  const t = useTranslations("header");
  return <nav>{t("menu.about")}</nav>;
}
```

## Drizzle — client and query

```ts
// lib/db/client.ts
import "server-only";
import { drizzle } from "drizzle-orm/postgres-js";
import postgres from "postgres";
import * as schema from "./schema";

const client = postgres(process.env.DATABASE_URL!, {
  max: 10,
  prepare: false,  // required under PgBouncer transaction pooling
});
export const db = drizzle(client, { schema });

// lib/db/queries.ts
import { cache } from "react";
export const getPost = cache(async (slug: string) => {
  return db.query.posts.findFirst({
    where: eq(posts.slug, slug),
    with: { author: true },
  });
});
```

`import "server-only"` makes it a build error to import the database client from a client component — a guardrail worth having.

## loading.tsx and error.tsx

```tsx
// app/[locale]/blog/loading.tsx
export default function Loading() {
  return <BlogPageSkeleton />;
}

// app/[locale]/blog/error.tsx
"use client";
export default function Error({ error, reset }: { error: Error; reset: () => void }) {
  useEffect(() => { Sentry.captureException(error); }, [error]);
  return (
    <div className="text-center py-16">
      <h2>Something went wrong</h2>
      <button onClick={reset}>Try again</button>
    </div>
  );
}
```

The error boundary must be a Client Component — it needs the reset callback and an effect to report.
