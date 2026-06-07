# Modules and Namespaces

## What You'll Learn
- ES module imports and exports (named, default, re-exports)
- The barrel file (index.ts) pattern
- Namespaces — the older TypeScript-specific module system
- Declaration merging with namespaces
- When to use ES modules vs namespaces

## Explanation

### ES Modules — The Modern Standard

TypeScript uses the same ES module syntax as modern JavaScript:

```typescript
// Named exports — preferred for most code
export function doSomething() { ... }
export const VALUE = 42;
export interface MyInterface { ... }
export type MyType = ...;

// Default export — one per module, no curly braces on import
export default class MyClass { ... }
```

Importing:
```typescript
// Named imports — use curly braces, match the export name exactly
import { doSomething, VALUE } from "./my-module";

// Rename on import
import { doSomething as doTheThing } from "./my-module";

// Default import — no curly braces, any name you want
import MyClass from "./my-class";

// Import everything as a namespace object
import * as MyModule from "./my-module";
MyModule.doSomething();

// Import types only (erased completely at compile time)
import type { MyInterface } from "./my-module";
```

### Named vs Default Exports

**Prefer named exports** in most cases:

| | Named Export | Default Export |
|---|---|---|
| Syntax | `export function foo()` | `export default function()` |
| Import | `import { foo } from "..."` | `import foo from "..."` |
| Rename | Must use `as` | Caller chooses the name |
| Autocomplete | Editor suggests the exact name | Editor can't suggest the name |
| Barrel files | Work well | Awkward |
| Refactoring | Rename propagates everywhere | Rename doesn't propagate |

Default exports make sense for React components (convention) and when a module has exactly one thing to export.

### Re-exports

```typescript
// Re-export specific names from another module
export { deepClone, groupBy } from "./utils";

// Re-export everything from a module
export * from "./utils";

// Re-export a default export as a named export
export { default as MyComponent } from "./MyComponent";
```

Re-exports are the building block of barrel files.

### The Barrel File Pattern

A **barrel file** is an `index.ts` that collects and re-exports from multiple modules in a directory. It creates a single clean import point:

```
src/
  utils/
    arrays.ts     — exports: groupBy, chunk, flatten
    strings.ts    — exports: capitalize, truncate, slugify
    dates.ts      — exports: formatDate, parseDate, isToday
    index.ts      — re-exports everything from the above
```

`utils/index.ts`:
```typescript
export * from "./arrays";
export * from "./strings";
export * from "./dates";
```

Consumer code:
```typescript
// Clean — one import for the whole utils directory
import { groupBy, formatDate, capitalize } from "./utils";

// Without barrel file — tedious
import { groupBy } from "./utils/arrays";
import { formatDate } from "./utils/dates";
import { capitalize } from "./utils/strings";
```

**Barrel file gotcha**: circular dependencies. If `arrays.ts` imports from `strings.ts` and both are in the barrel, you can get circular import issues. Keep utilities independent of each other.

### Namespaces

Namespaces are a TypeScript-only feature from before ES modules were standardized. They create a named scope to avoid polluting the global namespace:

```typescript
namespace MyApp {
  export interface Config { ... }
  export class Service { ... }
  export function helper() { ... }
}

// Access via namespace prefix
const svc = new MyApp.Service();
```

**Prefer ES modules** for all new code. Use namespaces only when:
- Working with a legacy codebase that already uses them
- Writing `.d.ts` declaration files for global scripts (non-module)
- Augmenting global types (the Window interface, etc.)

### Declaration Merging

TypeScript allows certain declarations to be "merged" when they share the same name:

```typescript
// Two interface declarations merge into one
interface Config { timeout: number; }
interface Config { retries: number; }
// Result: Config has both timeout and retries

// A namespace merged with a function — adds static-like properties
function createServer(port: number) { ... }
namespace createServer {
  export const DEFAULT_PORT = 3000;
}

createServer(8080);
createServer.DEFAULT_PORT; // 3000
```

This is used to augment third-party types without modifying their source code.

## Key Concepts

- **ES modules**: the modern standard — use `import`/`export`
- **Named exports**: prefer over default — better tooling, easier refactoring
- **Default export**: one per module, no curly braces on import
- **Re-export**: `export { foo } from "./bar"` — the barrel file building block
- **Barrel file**: `index.ts` that re-exports from multiple modules in a directory
- **Namespace**: TypeScript-only grouping mechanism — prefer ES modules in new code
- **Declaration merging**: same name declared multiple times — TypeScript merges them

## Try It

```bash
npx ts-node index.ts
```

1. Add a new utility to `utils.ts` and import it in `index.ts`
2. Create an `index.ts` barrel file that re-exports all functions from `utils.ts`
3. Import from the barrel file in a new file and confirm everything works
4. Try importing a non-existent export — read the compile error

## Summary

Modern TypeScript uses ES modules exclusively for organizing code. Named exports are preferred over default exports because they work better with editor tooling and automated refactoring. The barrel file pattern (`index.ts` re-exporting from multiple files) creates clean import surfaces for directories. Namespaces are a legacy feature — you may encounter them in older code, but all new code should use ES modules.
