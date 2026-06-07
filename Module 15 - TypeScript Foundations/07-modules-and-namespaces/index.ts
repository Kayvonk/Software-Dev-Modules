// 15-07: Modules and Namespaces in TypeScript
// Modern TypeScript uses ES modules (import/export).
// Namespaces are an older TypeScript-specific pattern — rarely needed today.

// ─── ES Module Imports ────────────────────────────────────────────────────────
// Named imports — import specific exports from a module
import { deepClone, groupBy, debounce, formatDate } from "./utils";

// You can rename imports with `as`
import { formatDate as fmt } from "./utils";

// Import the entire module as a namespace object
// import * as Utils from "./utils";
// Then use: Utils.deepClone(...), Utils.groupBy(...)

// ─── Using Imported Utilities ─────────────────────────────────────────────────

// deepClone<T>
interface Message {
  id: string;
  content: string;
  authorId: string;
  reactions: string[];
}

const original: Message = {
  id: "msg-1",
  content: "Hello!",
  authorId: "user-1",
  reactions: ["👍", "❤️"],
};

const cloned = deepClone(original);
cloned.content = "Modified"; // does not affect original
cloned.reactions.push("😂"); // does not affect original

console.log(original.content);  // Hello!
console.log(cloned.content);    // Modified
console.log(original.reactions.length); // 2
console.log(cloned.reactions.length);   // 3

// groupBy<T>
interface User {
  id: string;
  username: string;
  role: "admin" | "moderator" | "member";
  serverId: string;
}

const users: User[] = [
  { id: "1", username: "alice",   role: "admin",     serverId: "srv-1" },
  { id: "2", username: "bob",     role: "member",    serverId: "srv-1" },
  { id: "3", username: "carol",   role: "moderator", serverId: "srv-1" },
  { id: "4", username: "dave",    role: "member",    serverId: "srv-2" },
  { id: "5", username: "eve",     role: "admin",     serverId: "srv-2" },
];

const byRole = groupBy(users, "role");
console.log(Object.keys(byRole)); // ["admin", "member", "moderator"]
console.log(byRole["admin"].map(u => u.username)); // ["alice", "eve"]

// debounce — useful for search inputs, resize handlers, etc.
const handleSearch = debounce((query: string) => {
  console.log(`Searching for: ${query}`);
}, 300);

// In a real UI, this would be called many times as the user types:
handleSearch("t");
handleSearch("ty");
handleSearch("typ");
handleSearch("type"); // Only this last call fires after 300ms

// formatDate
const now = new Date();
const pastDate = new Date("2024-01-15");

console.log(formatDate(now, "short"));    // e.g., "May 21, 2026"
console.log(formatDate(now, "long"));     // e.g., "Thursday, May 21, 2026"
console.log(formatDate(now, "time"));     // e.g., "2:30 PM"
console.log(formatDate(pastDate, "relative")); // e.g., "500 days ago"
console.log(fmt(now, "short"));           // same as formatDate — renamed import

// ─── Named Exports ────────────────────────────────────────────────────────────
// See utils.ts for the export syntax. Named exports are the preferred style:
//   export function foo() { ... }
//   export const bar = ...;
//   export interface Baz { ... }

// ─── Default Exports ──────────────────────────────────────────────────────────
// A module can have ONE default export. Imported without curly braces.
// Default exports are common for React components and class definitions.
// They are generally less preferred than named exports because:
// - Harder to refactor (renaming doesn't propagate)
// - Worse autocomplete in some editors
// - Barrel files work better with named exports

// Example (not creating a real file here):
// export default class MyService { ... }
// import MyService from "./my-service"; // no curly braces

// ─── Re-exports ───────────────────────────────────────────────────────────────
// Re-export from another module — useful for barrel files
// export { deepClone, groupBy } from "./utils";
// export * from "./utils";                   // re-export everything
// export { default as MyThing } from "./x"; // re-export a default as named

// ─── Barrel Files (index.ts pattern) ──────────────────────────────────────────
// A barrel file is an index.ts that re-exports from multiple modules.
// It creates a single clean import point for a whole directory.
//
// src/utils/
//   formatters.ts    exports: formatDate, formatCurrency
//   validators.ts    exports: isEmail, isUrl
//   arrays.ts        exports: groupBy, deepClone, debounce
//   index.ts         re-exports everything
//
// index.ts contents:
//   export * from "./formatters";
//   export * from "./validators";
//   export * from "./arrays";
//
// Now consumers import from one place:
//   import { formatDate, isEmail, groupBy } from "./utils";
// Instead of:
//   import { formatDate } from "./utils/formatters";
//   import { isEmail } from "./utils/validators";
//   import { groupBy } from "./utils/arrays";

// ─── Namespaces (legacy — prefer ES modules) ──────────────────────────────────
// Namespaces are TypeScript's older module system from before ES modules existed.
// They use the `namespace` keyword to create a named scope.
// You will see them in older codebases and some declaration files.

namespace Validation {
  export interface StringValidator {
    isValid(s: string): boolean;
  }

  export class EmailValidator implements StringValidator {
    isValid(s: string): boolean {
      return /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(s);
    }
  }

  export class UrlValidator implements StringValidator {
    isValid(s: string): boolean {
      try {
        new URL(s);
        return true;
      } catch {
        return false;
      }
    }
  }
}

// Usage — prefix with namespace name
const emailValidator = new Validation.EmailValidator();
console.log(emailValidator.isValid("test@example.com")); // true
console.log(emailValidator.isValid("not-an-email"));     // false

// Nested namespaces
namespace App {
  export namespace Models {
    export interface Channel {
      id: string;
      name: string;
    }
  }
  export namespace Utils {
    export function createChannelId(): string {
      return `ch-${Math.random().toString(36).slice(2, 9)}`;
    }
  }
}

const channelId = App.Utils.createChannelId();
console.log(channelId); // e.g., "ch-3xk2m9p"

// ─── Declaration Merging with Namespaces ──────────────────────────────────────
// You can merge a namespace with a function or class to add properties to it.
// This is a pattern sometimes used in library type definitions.

function makeLogger(prefix: string) {
  return (msg: string) => console.log(`[${prefix}] ${msg}`);
}

namespace makeLogger {
  // Static-like property on the function itself
  export const DEFAULT_PREFIX = "LOG";
}

const logger = makeLogger("APP");
logger("Starting up..."); // [APP] Starting up...
console.log(makeLogger.DEFAULT_PREFIX); // LOG

// ─── Exercise ─────────────────────────────────────────────────────────────────
// 1. Add a `throttle<T>` function to utils.ts — like debounce but fires at most
//    once per interval, not after the last call.
// 2. Create a barrel file (index.ts pattern) that re-exports everything from utils.ts.
// 3. Convert the Validation namespace to ES module named exports in a separate file.
// 4. Add a `chunk<T>(arr: T[], size: number): T[][]` utility that splits
//    an array into chunks of a given size.
