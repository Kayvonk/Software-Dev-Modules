// 15-02: TypeScript Setup and Toolchain
// This file demonstrates basic TypeScript syntax and type annotations.
// Run with: npx ts-node index.ts
// Compile with: npx tsc

// ─── Hello World ───────────────────────────────────────────────────────────────
// TypeScript infers the type of greeting as `string` — no annotation needed.
const greeting = "Hello, TypeScript!";
console.log(greeting);

// ─── Basic Variable Type Annotations ──────────────────────────────────────────
// You can annotate variables explicitly, though TypeScript often infers the type.

// Explicit annotations
const appName: string = "My TypeScript App";
const version: number = 1.0;
const isProduction: boolean = false;

// TypeScript infers these without annotations (preferred when the type is obvious)
const author = "Alice";       // inferred as string
const year = 2024;            // inferred as number
const active = true;          // inferred as boolean

console.log(`${appName} v${version} by ${author}`);
console.log(`Production mode: ${isProduction}`);

// ─── Functions with Type Annotations ──────────────────────────────────────────
// Parameter types and return type are annotated after a colon.

function add(a: number, b: number): number {
  return a + b;
}

function greet(name: string): string {
  return `Hello, ${name}!`;
}

// void means the function returns nothing
function logMessage(message: string): void {
  console.log(`[LOG] ${message}`);
}

console.log(add(3, 4));         // 7
console.log(greet("Bob"));      // Hello, Bob!
logMessage("App started");      // [LOG] App started

// ─── Arrow Functions ──────────────────────────────────────────────────────────
const multiply = (a: number, b: number): number => a * b;
const toUpperCase = (s: string): string => s.toUpperCase();

console.log(multiply(6, 7));       // 42
console.log(toUpperCase("hello")); // HELLO

// ─── Optional and Default Parameters ──────────────────────────────────────────
// Use ? to mark a parameter as optional. It becomes `type | undefined`.
function buildUrl(base: string, path: string, port?: number): string {
  if (port !== undefined) {
    return `${base}:${port}${path}`;
  }
  return `${base}${path}`;
}

console.log(buildUrl("https://example.com", "/api"));          // https://example.com/api
console.log(buildUrl("https://example.com", "/api", 8080));    // https://example.com:8080/api

// Default parameters have implicit types
function createUser(name: string, role: string = "member") {
  return { name, role };
}

console.log(createUser("Alice"));           // { name: 'Alice', role: 'member' }
console.log(createUser("Bob", "admin"));    // { name: 'Bob', role: 'admin' }

// ─── Type Inference in Action ─────────────────────────────────────────────────
// TypeScript infers the return type from the function body — no annotation needed.
function getTimestamp() {
  return new Date().toISOString(); // inferred as string
}

// Hover over getTimestamp in VS Code — it shows (): string
const ts = getTimestamp();
console.log(ts);

// ─── Compiling vs Running Directly ───────────────────────────────────────────
// Option 1: Compile then run
//   npx tsc              → produces dist/index.js (per tsconfig.json)
//   node dist/index.js   → runs the compiled JavaScript
//
// Option 2: ts-node (development only — slower, no output files)
//   npx ts-node index.ts → compiles in memory and runs immediately
//
// Use ts-node during development, tsc for production builds.

// ─── Exercise ─────────────────────────────────────────────────────────────────
// 1. Add a function `calculateArea(width: number, height: number): number`
//    that returns the area of a rectangle.
// 2. Add a function `isAdult(age: number): boolean` that returns true if age >= 18.
// 3. Try passing a string to `add()` — watch the compiler reject it.
// 4. Run `npx tsc` and inspect the generated JavaScript in dist/index.js.
//    Notice that all type annotations are gone — JavaScript has no types.
