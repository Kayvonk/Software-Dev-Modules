# Basic Types in TypeScript

## What You'll Learn
- TypeScript's primitive types: string, number, boolean, null, undefined
- Escape hatches: `any` and the safer `unknown`
- Special types: `never` and `void`
- Arrays, tuples, and type assertions
- Type narrowing — how TypeScript tracks types through conditionals
- Structural typing (duck typing) explained

## Explanation

### The Core Primitives

TypeScript maps directly to JavaScript's primitive types but catches mismatches at compile time:

| Type | Example | Notes |
|---|---|---|
| `string` | `"hello"` | All text |
| `number` | `42`, `3.14` | No int/float distinction |
| `boolean` | `true`, `false` | Only true or false |
| `null` | `null` | Explicitly absent |
| `undefined` | `undefined` | Not yet assigned |

With `"strict": true`, null and undefined are **not** assignable to other types. This is what eliminates the famous `"Cannot read property of undefined"` crashes — TypeScript forces you to check for null before using a value.

### TypeScript's Type System Is Structural

This is one of the most important things to understand about TypeScript. It uses **structural typing** (also called duck typing): if a value has the right shape, it is the right type — regardless of what it is "named."

```typescript
interface Point { x: number; y: number; }

// This never says "I am a Point"
const myObject = { x: 10, y: 20, label: "origin" };

// But TypeScript accepts it because it has x and y
function usePoint(p: Point) { ... }
usePoint(myObject); // Fine!
```

This is different from Java or C# (nominal typing), where you must explicitly declare `implements Point`. In TypeScript, compatibility is based entirely on shape.

### `any` vs `unknown`

Both accept any value, but they behave very differently:

```typescript
let a: any = "hello";
a.foo.bar(); // No error — TypeScript gives up entirely

let b: unknown = "hello";
b.foo.bar(); // Error: Object is of type 'unknown'
// You must check the type first:
if (typeof b === "string") {
  b.toUpperCase(); // Now TypeScript knows it's safe
}
```

**Rule:** Prefer `unknown` over `any` whenever you have a value whose type you don't know. `any` is an escape hatch that defeats the purpose of TypeScript. Reserve it for migrating JavaScript code.

### Type Narrowing

TypeScript tracks the possible types of a variable as it flows through `if` statements, `switch` cases, and other control flow. This is called **narrowing**:

```typescript
function process(value: string | number) {
  if (typeof value === "string") {
    // TypeScript narrows: value is string here
    return value.toUpperCase();
  }
  // TypeScript narrows: value is number here
  return value.toFixed(2);
}
```

Common narrowing techniques:
- `typeof x === "string"` — primitive type checks
- `x instanceof Date` — class/constructor checks
- `if (x)` — truthiness (removes null/undefined)
- `"field" in x` — property existence check
- Tagged/discriminated unions (covered in lesson 04)

### Tuples vs Arrays

Arrays hold any number of elements of one type. Tuples hold a fixed number of elements where each position has a specific type:

```typescript
const scores: number[] = [95, 87, 92, 100]; // any length, all numbers
const entry: [string, number] = ["Alice", 28]; // exactly 2 elements, specific types
```

Tuples are useful for things like coordinate pairs, key-value pairs, or CSV rows where position has semantic meaning.

### `never` — Exhaustiveness Checking

The `never` type is most useful for ensuring you've handled every case in a union:

```typescript
type Shape = "circle" | "square" | "triangle";

function area(shape: Shape) {
  switch (shape) {
    case "circle": return Math.PI * 5 * 5;
    case "square": return 5 * 5;
    case "triangle": return 0.5 * 5 * 5;
    default:
      const check: never = shape; // Error if Shape has an unhandled case
  }
}
```

If you later add `"hexagon"` to `Shape` but forget to add the case, the `default` branch errors: `Type '"hexagon"' is not assignable to type 'never'`.

## Key Concepts

- **Structural typing**: TypeScript checks shape, not name — if it has the right properties, it's the right type
- **Type inference**: TypeScript often figures out types without explicit annotations
- **Strict null checks**: null and undefined must be explicitly allowed in a type
- **`any`**: disables type checking — avoid it
- **`unknown`**: accepts any value but forces type checking before use
- **`never`**: the type of impossible values — useful for exhaustiveness checks
- **Type narrowing**: TypeScript tracks types through control flow

## Try It

```bash
npx ts-node index.ts
```

1. Change `unknown` to `any` on the `userInput` variable — observe that TypeScript stops complaining about using it without checking
2. Add a new value to the `Direction` union and see the exhaustiveness check fail
3. Try assigning `null` to a `string` variable with strict mode enabled
4. Create a `[string, number, boolean]` tuple and try to assign values in the wrong order

## Summary

TypeScript's basic types cover every JavaScript value. The key design choice that makes TypeScript unusual is **structural typing**: types are compatible based on shape, not name. Enable `"strict": true` to get null checks, implicit-any prevention, and all the other checks that make TypeScript worth using. Use `unknown` instead of `any` when you have values whose types are genuinely unknown — it forces you to check before you use.
