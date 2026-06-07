// 15-03: Basic Types in TypeScript
// TypeScript's type system is STRUCTURAL (duck typing), not NOMINAL.
// If a value has the right shape, TypeScript accepts it — regardless of
// what class or interface it was created from.

// ─── Primitive Types ──────────────────────────────────────────────────────────
const username: string = "alice";
const age: number = 28;           // TypeScript has one number type (no int/float distinction)
const isVerified: boolean = true;

// Type inference — TypeScript figures these out without annotations
const city = "New York";          // inferred: string
const score = 99.5;               // inferred: number
const active = false;             // inferred: boolean

// ─── null and undefined ───────────────────────────────────────────────────────
// With strict mode, null and undefined are NOT assignable to other types.
// This eliminates "Cannot read property of undefined" at compile time.

let maybeString: string | null = null;    // explicitly nullable
maybeString = "hello";                    // fine
// maybeString = undefined;              // Error in strict mode — use string | null | undefined

let notAssigned: undefined = undefined;   // rarely used directly

// ─── any — the escape hatch (avoid it) ───────────────────────────────────────
// `any` disables type checking entirely for that variable.
// It is contagious — once something is `any`, it spreads to whatever touches it.
// Only use `any` as a last resort when migrating JavaScript code.

let dangerous: any = "hello";
dangerous = 42;         // fine
dangerous = true;       // fine
dangerous.foo.bar.baz;  // no error — TypeScript gives up checking entirely
// This is why `any` defeats the purpose of TypeScript.

// ─── unknown — the safe alternative to any ────────────────────────────────────
// `unknown` is like `any` but TypeScript forces you to check the type before using it.
// This is the correct type for values whose type you genuinely don't know at compile time.

let userInput: unknown = "hello from the outside world";
userInput = 42;         // fine — unknown accepts any value

// You must narrow the type before using it:
if (typeof userInput === "string") {
  console.log(userInput.toUpperCase()); // safe — TypeScript knows it's a string here
}
if (typeof userInput === "number") {
  console.log(userInput.toFixed(2));    // safe — TypeScript knows it's a number here
}

// ─── never ────────────────────────────────────────────────────────────────────
// `never` represents a type that can never occur.
// Used for functions that always throw, or branches that should be unreachable.

function throwError(message: string): never {
  throw new Error(message); // this function never returns normally
}

// Exhaustiveness checking with never
type Direction = "north" | "south" | "east" | "west";

function handleDirection(dir: Direction): string {
  switch (dir) {
    case "north": return "Going north";
    case "south": return "Going south";
    case "east":  return "Going east";
    case "west":  return "Going west";
    default:
      // If you add a new Direction and forget to handle it here,
      // TypeScript will error: Type 'X' is not assignable to type 'never'
      const exhaustiveCheck: never = dir;
      return exhaustiveCheck;
  }
}

// ─── void ─────────────────────────────────────────────────────────────────────
// `void` means a function returns nothing (or returns undefined).
// It is the opposite of never — the function DOES return, just with no value.

function logToConsole(message: string): void {
  console.log(message);
  // implicitly returns undefined — that's fine for void
}

// ─── Arrays ───────────────────────────────────────────────────────────────────
// Two equivalent syntaxes for array types:
const names: string[] = ["Alice", "Bob", "Charlie"];
const scores: Array<number> = [95, 87, 92];

// TypeScript enforces the element type:
names.push("Diana");        // fine
// names.push(42);          // Error: Argument of type 'number' is not assignable to 'string'

// Readonly arrays — prevents mutation
const constants: readonly number[] = [1, 2, 3];
// constants.push(4);       // Error: Property 'push' does not exist on type 'readonly number[]'

// ─── Tuples ───────────────────────────────────────────────────────────────────
// Tuples are fixed-length arrays where each position has a specific type.
// Think of them as lightweight structs.

const coordinate: [number, number] = [40.7128, -74.0060];  // [latitude, longitude]
const entry: [string, number] = ["Alice", 28];              // [name, age]

// Destructuring tuples
const [lat, lng] = coordinate;
const [name, userAge] = entry;
console.log(`${name} is ${userAge} years old at (${lat}, ${lng})`);

// Named tuple elements (TypeScript 4.0+) — makes tuples self-documenting
type RGB = [red: number, green: number, blue: number];
const red: RGB = [255, 0, 0];

// ─── Type Assertions (as) ─────────────────────────────────────────────────────
// When YOU know more about the type than TypeScript does.
// This does NOT do any runtime conversion — it only affects type checking.
// Use sparingly — you're overriding TypeScript's judgment.

const rawInput = document.getElementById("username"); // TypeScript: HTMLElement | null
const inputElement = rawInput as HTMLInputElement;    // you know it's specifically an input
// Now you can access inputElement.value

// Non-null assertion operator (!) — tells TypeScript "this is definitely not null/undefined"
const definitelyExists = document.getElementById("username")!;
// Use ! only when you are absolutely certain the value exists.

// ─── Type Narrowing ───────────────────────────────────────────────────────────
// TypeScript tracks what type a variable CAN be inside conditional blocks.
// This is called "type narrowing" — the type gets narrower (more specific) as you check.

function processValue(value: string | number): string {
  // Here, value is: string | number

  if (typeof value === "string") {
    // Here, TypeScript narrows value to: string
    return value.toUpperCase();
  }

  // Here, TypeScript narrows value to: number (string is ruled out)
  return value.toFixed(2);
}

console.log(processValue("hello")); // HELLO
console.log(processValue(3.14159)); // 3.14

// Narrowing with instanceof
function formatDate(date: Date | string): string {
  if (date instanceof Date) {
    return date.toISOString(); // TypeScript knows it's a Date here
  }
  return new Date(date).toISOString(); // TypeScript knows it's a string here
}

// Narrowing with truthiness
function printName(name: string | null | undefined): void {
  if (name) {
    // name is string here (null and undefined are falsy)
    console.log(name.trim());
  } else {
    console.log("No name provided");
  }
}

// ─── Union Types ──────────────────────────────────────────────────────────────
// A value can be one of several types
type StringOrNumber = string | number;
type Status = "pending" | "active" | "inactive"; // string literal union (like an enum)

let currentStatus: Status = "active";
// currentStatus = "deleted"; // Error: Type '"deleted"' is not assignable to type 'Status'

// ─── Structural Typing in Action ──────────────────────────────────────────────
// TypeScript doesn't care about the name of a type — only its shape.
// If an object has the required properties, it is compatible.

interface HasName {
  name: string;
}

function greetNamed(thing: HasName): string {
  return `Hello, ${thing.name}!`;
}

// These are all completely different things, but they all have `name`
const user = { name: "Alice", age: 28 };
const dog = { name: "Rex", breed: "Husky" };
const file = { name: "index.ts", size: 1024 };

console.log(greetNamed(user)); // Hello, Alice!
console.log(greetNamed(dog));  // Hello, Rex!
console.log(greetNamed(file)); // Hello, index.ts!

// Exercise:
// 1. Create a tuple type `UserRecord` with [id: number, username: string, active: boolean]
//    and create two sample records.
// 2. Write a function `describeValue(val: string | number | boolean): string`
//    that uses type narrowing to return a description of each type.
// 3. Try assigning `null` to a `string` variable with strict mode on — read the error.
// 4. Change a variable from `unknown` to `any` and observe how TypeScript stops complaining.
