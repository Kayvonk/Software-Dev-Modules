# Generics

## What You'll Learn
- What generics are and why they exist
- Generic functions, classes, and interfaces
- Constraining type parameters with `extends`
- Multiple type parameters
- The built-in utility types: Partial, Required, Readonly, Pick, Omit, Record, ReturnType, Parameters

## Explanation

### The Problem Generics Solve

Without generics, you have two bad options when writing reusable code:

**Option 1 — Write separate functions for every type:**
```typescript
function getFirstString(arr: string[]): string | undefined { return arr[0]; }
function getFirstNumber(arr: number[]): number | undefined { return arr[0]; }
// Now write one for boolean, User, Message, ...
```

**Option 2 — Use `any` (loses all type safety):**
```typescript
function getFirst(arr: any[]): any { return arr[0]; }
const first = getFirst(["a", "b"]);
first.doesntExist(); // No error — TypeScript gave up
```

**Option 3 — Generics (one function, full type safety):**
```typescript
function getFirst<T>(arr: T[]): T | undefined { return arr[0]; }
const first = getFirst(["a", "b"]); // T inferred as string → first is string | undefined
```

Generics let you write the algorithm once and use it safely with any type.

### Type Inference with Generics

TypeScript usually infers the type parameter from the arguments — you rarely need to write it explicitly:

```typescript
// Explicit (verbose):
const result = getFirst<string>(["a", "b"]);

// Inferred (idiomatic):
const result = getFirst(["a", "b"]); // TypeScript figures out T = string
```

Only specify the type parameter explicitly when TypeScript can't infer it from context.

### Constraints with `extends`

Use `extends` to restrict what types `T` can be:

```typescript
// T must have a name property
function greet<T extends { name: string }>(thing: T): string {
  return `Hello, ${thing.name}!`;
}

greet({ name: "Alice", age: 28 }); // Fine — has name
greet({ age: 28 });                 // Error — missing name
```

The constraint `T extends { name: string }` means: "T can be any type as long as it has at least a `name: string` property." T can have MORE properties — that's fine.

### The `keyof` Constraint Pattern

One of the most common generic patterns:

```typescript
function getProperty<T, K extends keyof T>(obj: T, key: K): T[K] {
  return obj[key];
}
```

- `K extends keyof T` — K must be a key of T
- `T[K]` — the return type is the type of that property

This gives you type-safe property access:
```typescript
const user = { id: 1, name: "Alice" };
getProperty(user, "id");   // returns number
getProperty(user, "name"); // returns string
getProperty(user, "foo");  // Error: "foo" is not a key of user
```

### Built-in Utility Types

These utility types come with TypeScript — no imports needed:

| Utility | What it does | Common use |
|---|---|---|
| `Partial<T>` | All properties become optional | Update payloads |
| `Required<T>` | All properties become required | Ensuring completeness |
| `Readonly<T>` | All properties become readonly | Immutable data |
| `Pick<T, K>` | Keep only specified keys | View models, projections |
| `Omit<T, K>` | Remove specified keys | Creation types (omit id/createdAt) |
| `Record<K, V>` | Object with keys K and values V | Lookup maps |
| `ReturnType<F>` | The return type of a function | Reusing inferred types |
| `Parameters<F>` | The parameter types as a tuple | Wrapper functions |
| `NonNullable<T>` | Removes null and undefined | After null checks |
| `Awaited<T>` | Unwraps Promise types | Async return types |

Real-world example — building an API:
```typescript
interface User { id: string; name: string; email: string; createdAt: Date; }

type CreateUserInput = Omit<User, "id" | "createdAt">; // what the client sends
type UpdateUserInput = Partial<Pick<User, "name" | "email">>; // what can be changed
type PublicUser = Omit<User, "email">; // what you return publicly
```

### Generic Interfaces for API Patterns

A pattern seen everywhere in real TypeScript codebases:

```typescript
interface ApiResponse<T> {
  data: T;
  status: number;
  message: string;
}

// Every endpoint returns a typed response
async function getUser(id: string): Promise<ApiResponse<User>> { ... }
async function getMessages(): Promise<ApiResponse<Message[]>> { ... }
```

`T` gets substituted at the call site — TypeScript knows exactly what `response.data` contains.

## Key Concepts

- **Generic**: a type parameter `<T>` that gets filled in at the call site
- **Type inference**: TypeScript infers T from arguments — no explicit annotation needed
- **Constraint** (`extends`): restricts what types T can be
- **`keyof T`**: the union of all key names of type T
- **`T[K]`**: the type of property K of type T (indexed access type)
- **Utility types**: built-in generic types for common transformations (Partial, Pick, Omit, etc.)

## Try It

```bash
npx ts-node index.ts
```

1. Create a `Queue<T>` class — unlike a stack (LIFO), a queue is FIFO (first in, first out)
2. Try passing the wrong type to a constrained generic function — read the error
3. Use `Pick<Message, "id" | "content">` to create a preview type and verify TypeScript enforces it
4. Use `ReturnType<typeof someFunction>` to create a type for a function's return value

## Summary

Generics let you write algorithms once and use them safely with any type. The type parameter `<T>` acts like a variable for types — it gets filled in wherever the generic is used, giving TypeScript full type information without sacrificing reusability. Constraints (`T extends X`) limit what types are allowed. The built-in utility types (Partial, Pick, Omit, Record, etc.) are generics you use constantly — they transform existing types rather than creating new ones from scratch.
