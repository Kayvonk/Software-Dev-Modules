# Advanced Types in TypeScript

## What You'll Learn
- Mapped types — transform every property of a type
- Conditional types — choose types based on conditions
- The `infer` keyword — extract types from within other types
- Template literal types — combine string literal types
- The `satisfies` operator — validate without widening
- `keyof` and `typeof` in type positions

## Explanation

### Mapped Types

Mapped types iterate over the keys of a type and transform them. They are the basis of all the built-in utility types:

```typescript
// The general form:
type Transform<T> = {
  [K in keyof T]: NewValueType;
};
```

Modifiers you can add or remove:
```typescript
type AllOptional<T>  = { [K in keyof T]?: T[K] };    // add optional
type AllRequired<T>  = { [K in keyof T]-?: T[K] };   // remove optional
type AllReadonly<T>  = { readonly [K in keyof T]: T[K] };  // add readonly
type AllMutable<T>   = { -readonly [K in keyof T]: T[K] }; // remove readonly
```

You can also remap the keys using `as`:
```typescript
// Prefix every key with "get"
type Getters<T> = {
  [K in keyof T as `get${Capitalize<string & K>}`]: () => T[K];
};
// { getName: () => string; getAge: () => number; ... }
```

### Conditional Types

```typescript
T extends U ? TypeIfTrue : TypeIfFalse
```

The power is in how they **distribute** over unions. When T is a union, the conditional type is applied to each member separately:

```typescript
type IsString<T> = T extends string ? "yes" : "no";

type A = IsString<string>;          // "yes"
type B = IsString<number>;          // "no"
type C = IsString<string | number>; // "yes" | "no" — distributes!
```

This distribution is what makes `Filter` and `Exclude` work:
```typescript
type Exclude<T, U> = T extends U ? never : T;
// Exclude<string | number | boolean, number>
// = (string extends number ? never : string) | (number extends number ? never : number) | (boolean extends number ? never : boolean)
// = string | never | boolean
// = string | boolean  (never is removed from unions automatically)
```

### The `infer` Keyword

`infer` lets you capture a type variable inside a conditional type:

```typescript
// Extract the element type of an array
type ElementType<T> = T extends Array<infer E> ? E : never;
//                                        ^ captured as E

type Item = ElementType<string[]>; // string
```

Real uses of `infer`:
```typescript
// Extract return type
type ReturnType<F> = F extends (...args: any[]) => infer R ? R : never;

// Extract Promise value
type Awaited<T> = T extends Promise<infer V> ? Awaited<V> : T; // recursive

// Extract first parameter
type FirstParam<F> = F extends (first: infer P, ...rest: any[]) => any ? P : never;

// Extract constructor parameter types
type ConstructorParams<T> = T extends new (...args: infer P) => any ? P : never;
```

### Template Literal Types

Template literal types work exactly like template literal strings, but at the type level:

```typescript
type Color = "red" | "green" | "blue";
type Theme = "light" | "dark";
type ThemeColor = `${Theme}-${Color}`;
// "light-red" | "light-green" | "light-blue" | "dark-red" | "dark-green" | "dark-blue"
```

Combined with built-in string manipulation types:
```typescript
type Greeting = `Hello, ${Capitalize<"world">}`; // "Hello, World"
// Capitalize, Uncapitalize, Uppercase, Lowercase
```

Practical use — type-safe CSS variables:
```typescript
type CssVar = `--${string}`;
const valid: CssVar = "--primary-color"; // ok
const invalid: CssVar = "primary-color"; // Error: must start with --
```

### The `satisfies` Operator

The difference between `:` (type annotation) and `satisfies`:

```typescript
// With annotation — TypeScript widens types to match the annotation
const config: Record<string, string | number> = {
  host: "localhost",
  port: 3000,
};
config.host; // type: string | number — lost the fact it's a string!

// With satisfies — validates the type but keeps the inferred types
const config2 = {
  host: "localhost",
  port: 3000,
} satisfies Record<string, string | number>;
config2.host; // type: string — preserved!
config2.port; // type: number — preserved!
config2.host.toUpperCase(); // Works! TypeScript knows it's a string
```

Use `satisfies` when you want type validation but need the narrow inferred types in the rest of your code.

### `keyof` and `typeof`

```typescript
// keyof — the union of property names of a type
type Keys = keyof { name: string; age: number }; // "name" | "age"

// typeof — the TypeScript type of a JavaScript value
const point = { x: 10, y: 20 };
type Point = typeof point; // { x: number; y: number }

// Combined — get the value types of an object
const STATUS = { Active: 1, Inactive: 2, Pending: 3 } as const;
type StatusValue = (typeof STATUS)[keyof typeof STATUS]; // 1 | 2 | 3
```

## Key Concepts

- **Mapped types**: transform every property of a type — basis of Partial, Required, Readonly, etc.
- **Conditional types**: `T extends U ? X : Y` — choose types based on conditions; distributes over unions
- **`infer`**: capture a type variable inside a conditional type
- **Template literal types**: combine string literals to create precise string types
- **`satisfies`**: validate against a type without widening the inferred types
- **`keyof`**: produces a union of property names
- **`typeof`**: extracts the TypeScript type of a value

## Try It

```bash
npx ts-node index.ts
```

1. Create a mapped type `EventHandlers<T>` that transforms `{ click: MouseEvent }` into `{ onClick: (e: MouseEvent) => void }`
2. Write a conditional type `DeepPartial<T>` that makes all nested objects also partial
3. Use `infer` to extract the element type of an array nested inside a Promise
4. Create a template literal type for CSS class names following BEM notation: `block__element--modifier`

## Summary

Advanced types make TypeScript's type system Turing-complete — you can compute new types from existing ones using mapped types, conditional types, and template literals. These features are used heavily in library code (React, Zod, tRPC) to create APIs that are both flexible and fully type-safe. For application code, you'll use them less often, but understanding them lets you read library type definitions and create your own type-safe abstractions. The `satisfies` operator and `infer` keyword are especially practical day-to-day tools.
