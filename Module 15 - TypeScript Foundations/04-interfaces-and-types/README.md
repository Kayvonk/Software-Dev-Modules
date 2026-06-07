# Interfaces and Type Aliases

## What You'll Learn
- The difference between `interface` and `type`
- Optional (`?`) and `readonly` properties
- Extending interfaces and creating intersection types
- Index signatures for dynamic property names
- Discriminated unions for safe exhaustive matching
- When to use `interface` vs `type`

## Explanation

### Interfaces vs Type Aliases

Both `interface` and `type` define shapes for TypeScript to check against. The syntax is slightly different:

```typescript
interface UserInterface {
  id: number;
  name: string;
}

type UserType = {
  id: number;
  name: string;
};
```

For plain object shapes, they are mostly interchangeable. The differences matter in specific situations:

| Feature | `interface` | `type` |
|---|---|---|
| Extending | `extends` keyword | `&` intersection |
| Declaration merging | Yes — same interface declared twice merges | No — error if declared twice |
| Union types | No | Yes: `type A = B \| C` |
| Tuple types | No | Yes: `type T = [string, number]` |
| Primitive aliases | No | Yes: `type ID = string` |
| Mapped/conditional types | No | Yes |

### Optional Properties

Mark a property with `?` to make it optional. Its type becomes `T | undefined`:

```typescript
interface Profile {
  name: string;
  bio?: string;  // string | undefined
}
```

When accessing optional properties, TypeScript forces you to check for `undefined` (with strict mode):
```typescript
if (profile.bio) {
  console.log(profile.bio.toUpperCase()); // safe
}
// Or use optional chaining:
console.log(profile.bio?.toUpperCase());
```

### Readonly Properties

`readonly` prevents reassignment after the object is created. This is a compile-time check only — it doesn't freeze the object at runtime.

```typescript
interface Config {
  readonly apiKey: string; // can't reassign after creation
  timeout: number;         // can reassign
}
```

For arrays, `readonly T[]` (or `ReadonlyArray<T>`) prevents mutation:
```typescript
const ids: readonly number[] = [1, 2, 3];
// ids.push(4); // Error: Property 'push' does not exist on type 'readonly number[]'
```

### Extending Interfaces

Interfaces compose through `extends`. The child gets all parent properties:

```typescript
interface Animal { name: string; }
interface Dog extends Animal { breed: string; }
// Dog has: name AND breed
```

Multiple inheritance is allowed:
```typescript
interface Logger { log(msg: string): void; }
interface Formatter { format(data: unknown): string; }
interface Service extends Logger, Formatter { start(): void; }
```

### Intersection Types (`&`)

Type aliases use `&` to combine types. The result must satisfy all of them:

```typescript
type Admin = { role: "admin"; permissions: string[] };
type AdminUser = User & Admin; // has ALL User AND ALL Admin properties
```

Intersections vs extensions both achieve combination, but `&` works with any type, not just interfaces.

### Index Signatures

When you know the value type but not the key names:

```typescript
interface Cache {
  [key: string]: string; // any string key → string value
}

const cache: Cache = { greeting: "hello", farewell: "bye" };
```

A common pattern is `Record<string, ValueType>` (a generic utility type) which is equivalent.

### Discriminated Unions

A discriminated union is a union where each member has a **literal-typed field** (the discriminant) that uniquely identifies it. This enables exhaustive type narrowing:

```typescript
type Result<T> =
  | { status: "success"; data: T }
  | { status: "error"; message: string; code: number };

function handle<T>(result: Result<T>) {
  switch (result.status) {
    case "success": return result.data; // TypeScript knows: { status, data }
    case "error":   return result.message; // TypeScript knows: { status, message, code }
  }
}
```

This pattern is everywhere in TypeScript codebases — Redux actions, API responses, state machines.

### Declaration Merging (interfaces only)

You can declare the same interface multiple times and TypeScript merges all declarations:

```typescript
interface Config { timeout: number; }
interface Config { retries: number; }
// Now Config has BOTH timeout and retries
```

This is used to augment third-party library types without modifying their source:
```typescript
// Extend Express's Request object with your custom properties
interface Express.Request {
  user?: User;
}
```

Type aliases cannot be merged — redeclaring a `type` is an error.

## Key Concepts

- **interface**: defines object shapes; supports declaration merging and `extends`
- **type alias**: more flexible — can name unions, tuples, primitives, mapped types
- **optional (`?`)**: property may be absent; type becomes `T | undefined`
- **readonly**: prevents reassignment at compile time
- **intersection (`&`)**: combines types — result must satisfy all of them
- **discriminated union**: union with a literal tag field — enables exhaustive narrowing
- **index signature**: `[key: string]: T` — allows any string key with a known value type

## Try It

```bash
npx ts-node index.ts
```

1. Create a discriminated union for API responses: `{ status: "loading" } | { status: "success"; data: User[] } | { status: "error"; message: string }`
2. Write a component renderer that handles each status with a `switch` statement
3. Add a new status to the union and watch TypeScript catch all the unhandled cases
4. Try using `extends` on a `type` alias — observe the error

## Summary

Interfaces define object shapes and support extension and declaration merging. Type aliases are more flexible — they can name anything TypeScript can express, including unions, tuples, and primitives. For objects, prefer interfaces when you expect extension or are writing a public API. Use type aliases for unions, tuples, and complex composed types. Discriminated unions are one of TypeScript's most powerful patterns — they give you exhaustive type checking across all branches.
