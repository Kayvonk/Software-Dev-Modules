# TypeScript Setup and Toolchain

## What You'll Learn
- Installing TypeScript and ts-node
- Project configuration with `tsconfig.json`
- The compilation pipeline from `.ts` to `.js`
- Running TypeScript directly with ts-node
- What `strict` mode enables

## Explanation

### Installation

Install TypeScript and ts-node as development dependencies (you don't need them in production — production runs plain JavaScript):

```bash
npm install
```

Or install globally for one-off use:

```bash
npm install -g typescript ts-node
```

### Initializing a Project

To generate a default `tsconfig.json`:

```bash
npx tsc --init
```

This creates a `tsconfig.json` with all options commented out. The lesson's `tsconfig.json` is already configured for you.

### Running TypeScript

**Option 1 — Compile then run (production workflow)**

```bash
npx tsc            # compiles .ts → .js into the dist/ folder
node dist/index.js # runs the compiled JavaScript
```

**Option 2 — ts-node (development workflow)**

```bash
npx ts-node index.ts
```

ts-node compiles your TypeScript in memory without writing `.js` files to disk. It is slower than pre-compiling but much faster for iteration during development. Never use ts-node in production.

### The Compilation Pipeline

```
index.ts
    │
    ▼
TypeScript Compiler (tsc)
    │  reads tsconfig.json
    │  checks all types
    │  strips type annotations
    │
    ▼
dist/index.js   ← plain JavaScript, runs anywhere
dist/index.d.ts ← type declarations (if declaration: true)
```

Types exist only during development. The compiled JavaScript output is identical to what you'd write by hand — no TypeScript runtime is needed.

### tsconfig.json Explained

```json
{
  "compilerOptions": {
    "target": "ES2020",       // output JS version (ES2020 supports async/await, optional chaining)
    "module": "commonjs",     // use require() / module.exports (Node.js style)
    "strict": true,           // enables ALL strict checks (highly recommended)
    "outDir": "./dist",       // compiled JS goes here
    "rootDir": "./src",       // TypeScript source files live here
    "esModuleInterop": true,  // allows: import fs from 'fs' instead of import * as fs from 'fs'
    "skipLibCheck": true      // skip type checking of node_modules (faster builds)
  }
}
```

**What `"strict": true` enables:**

| Flag | What it does |
|---|---|
| `strictNullChecks` | `null` and `undefined` are not assignable to other types |
| `noImplicitAny` | Variables can't silently become `any` |
| `strictFunctionTypes` | Stricter checking of function parameter types |
| `strictPropertyInitialization` | Class properties must be initialized in the constructor |
| `noImplicitThis` | `this` must have an explicit type |

Always use `"strict": true`. It catches the most bugs.

### package.json Scripts

```json
"scripts": {
  "build": "tsc",            // compile TypeScript
  "start": "ts-node index.ts" // run directly (development)
}
```

Run with:
```bash
npm run build   # compiles
npm start       # runs with ts-node
```

### Common Compiler Errors and What They Mean

| Error | Meaning |
|---|---|
| `TS2322: Type 'string' is not assignable to type 'number'` | Wrong type passed |
| `TS2345: Argument of type 'X' is not assignable to parameter of type 'Y'` | Wrong function argument |
| `TS2339: Property 'x' does not exist on type 'Y'` | Typo in property name |
| `TS7006: Parameter 'x' implicitly has an 'any' type` | Missing type annotation (strict mode) |
| `TS2532: Object is possibly 'undefined'` | You didn't check for undefined |

## Key Concepts

- **tsconfig.json**: controls compiler behavior — target version, strictness, input/output directories
- **tsc**: the TypeScript compiler — reads `.ts`, outputs `.js`
- **ts-node**: runs TypeScript directly for development; skips the manual compile step
- **strict mode**: enables all recommended type checks — always use it
- **outDir / rootDir**: keep compiled JS separate from TypeScript source

## Try It

```bash
# 1. Install dependencies
npm install

# 2. Run the lesson directly
npm start

# 3. Compile to JavaScript
npm run build

# 4. Inspect the output — notice types are gone
cat dist/index.js
```

## Summary

TypeScript requires a build step — `tsc` compiles `.ts` files into `.js` files that Node.js and browsers can run. During development, use `ts-node` to skip the manual compile step. Configure the compiler with `tsconfig.json`, and always enable `"strict": true` to get the most helpful type checks.
