// 15-08: Advanced Types in TypeScript
// These features are used heavily in library code and complex applications.
// They let you write type-safe code that adapts to its inputs.

// ─── Union Types (recap + advanced) ──────────────────────────────────────────
type StringOrNumber = string | number;
type Direction = "north" | "south" | "east" | "west";
type Nullable<T> = T | null;
type Maybe<T> = T | null | undefined;

// ─── Intersection Types (recap + advanced) ────────────────────────────────────
type Timestamped = { createdAt: Date; updatedAt: Date };
type SoftDeletable = { deletedAt: Date | null };

// Combine multiple concerns
type AuditableRecord<T> = T & Timestamped & SoftDeletable;

interface User { id: string; username: string; email: string }
type AuditableUser = AuditableRecord<User>;
// Has: id, username, email, createdAt, updatedAt, deletedAt

// ─── keyof ────────────────────────────────────────────────────────────────────
// `keyof T` produces a union of all key names of T as string literals

interface Config {
  host: string;
  port: number;
  debug: boolean;
  timeout: number;
}

type ConfigKey = keyof Config; // "host" | "port" | "debug" | "timeout"

// Practical use: type-safe property getter
function getConfigValue<K extends keyof Config>(config: Config, key: K): Config[K] {
  return config[key]; // return type is Config[K] — the actual type of that property
}

const cfg: Config = { host: "localhost", port: 3000, debug: true, timeout: 5000 };
const host = getConfigValue(cfg, "host");    // type: string
const port = getConfigValue(cfg, "port");    // type: number
// getConfigValue(cfg, "unknown");           // Error: not a key of Config

// ─── typeof ───────────────────────────────────────────────────────────────────
// `typeof` in a type position extracts the TypeScript type of a value
// Different from JavaScript's runtime typeof!

const defaultConfig = {
  host: "localhost",
  port: 3000,
  debug: false,
};

// Extract the type from the value — no need to write a separate interface
type DefaultConfig = typeof defaultConfig;
// { host: string; port: number; debug: boolean }

// Common pattern: extract the type of a function's return value
function createUser(name: string, email: string) {
  return { id: Math.random().toString(36), name, email, createdAt: new Date() };
}

type CreatedUser = ReturnType<typeof createUser>;
// { id: string; name: string; email: string; createdAt: Date }

// ─── Mapped Types ─────────────────────────────────────────────────────────────
// Create a new type by transforming each property of an existing type.
// Syntax: { [K in keyof T]: NewType }

// Make all properties optional (re-implementing Partial<T>)
type MyPartial<T> = {
  [K in keyof T]?: T[K]; // ? makes optional, T[K] preserves the value type
};

// Make all properties required (re-implementing Required<T>)
type MyRequired<T> = {
  [K in keyof T]-?: T[K]; // -? removes the optional modifier
};

// Make all properties readonly (re-implementing Readonly<T>)
type MyReadonly<T> = {
  readonly [K in keyof T]: T[K];
};

// Transform all property values to a new type
type Stringify<T> = {
  [K in keyof T]: string; // all values become strings
};

type Nullable2<T> = {
  [K in keyof T]: T[K] | null; // all values become nullable
};

// Practical: a type for tracking which fields have been modified
type DirtyTracker<T> = {
  [K in keyof T]: boolean; // true if the field has been modified
};

interface FormData { name: string; email: string; bio: string }
type FormDirty = DirtyTracker<FormData>;
// { name: boolean; email: boolean; bio: boolean }

const dirty: FormDirty = { name: true, email: false, bio: false };

// ─── Conditional Types ────────────────────────────────────────────────────────
// T extends U ? TypeIfTrue : TypeIfFalse
// Evaluates to one type or another based on a type condition.

// Is T an array type?
type IsArray<T> = T extends any[] ? true : false;
type A = IsArray<string[]>; // true
type B = IsArray<string>;   // false

// Unwrap the element type of an array (if T is an array)
type ElementType<T> = T extends (infer E)[] ? E : T;
type C = ElementType<string[]>; // string
type D = ElementType<number>;   // number (not an array — returns T itself)

// Unwrap a Promise
type Awaited2<T> = T extends Promise<infer R> ? Awaited2<R> : T; // recursive!
type E = Awaited2<Promise<Promise<string>>>; // string

// Filter a union — keep only types assignable to U
type Filter<T, U> = T extends U ? T : never;
type OnlyStrings = Filter<string | number | boolean | null, string>; // string
// `never` in a union is automatically removed

// Make a type non-nullable
type NonNullable2<T> = T extends null | undefined ? never : T;

// Deep conditional: if T has an `id` field, it's an entity
type IsEntity<T> = T extends { id: string } ? true : false;
type F = IsEntity<User>;   // true
type G = IsEntity<Config>; // false

// ─── The `infer` Keyword ──────────────────────────────────────────────────────
// `infer` captures a type variable within a conditional type.
// It says: "extract this part of the type and give it a name."

// Extract the return type of a function (re-implementing ReturnType<T>)
type MyReturnType<T> = T extends (...args: any[]) => infer R ? R : never;

type H = MyReturnType<() => string>;          // string
type I = MyReturnType<(x: number) => boolean>; // boolean
type J = MyReturnType<string>;                // never (not a function)

// Extract the first argument type of a function
type FirstParam<T> = T extends (first: infer F, ...rest: any[]) => any ? F : never;
type K = FirstParam<(name: string, age: number) => void>; // string

// Extract the element type of a Promise
type UnwrapPromise<T> = T extends Promise<infer V> ? V : T;
type L = UnwrapPromise<Promise<User>>; // User
type M = UnwrapPromise<string>;        // string

// ─── Template Literal Types ───────────────────────────────────────────────────
// Combine string literal types using template literal syntax.
// Creates precise string types based on patterns.

type HttpMethod = "GET" | "POST" | "PUT" | "DELETE" | "PATCH";
type Endpoint = "/users" | "/messages" | "/channels";
type ApiRoute = `${HttpMethod} ${Endpoint}`;
// "GET /users" | "GET /messages" | "GET /channels" | "POST /users" | ... (15 combinations)

type CssProperty = "margin" | "padding" | "border";
type CssSide = "top" | "right" | "bottom" | "left";
type CssShorthand = `${CssProperty}-${CssSide}`;
// "margin-top" | "margin-right" | ... | "border-left" (12 combinations)

// Event handler naming convention
type EventName = "click" | "focus" | "blur" | "change";
type HandlerName = `on${Capitalize<EventName>}`;
// "onClick" | "onFocus" | "onBlur" | "onChange"

// CSS variable names must start with --
type CssVariable = `--${string}`;
const primary: CssVariable = "--color-primary"; // fine
// const invalid: CssVariable = "color-primary"; // Error: must start with --

// Practical: type-safe event emitter event names
type SortOrder = "asc" | "desc";
type SortableColumn = "name" | "date" | "size";
type SortEvent = `sort:${SortableColumn}:${SortOrder}`;
// "sort:name:asc" | "sort:name:desc" | "sort:date:asc" | ...

// ─── The `satisfies` Operator ─────────────────────────────────────────────────
// TypeScript 4.9+
// Validates that a value matches a type WITHOUT widening the inferred type.
// The difference from a type annotation (`:`) is subtle but important.

type Palette = Record<string, string | [number, number, number]>;

// With type annotation (:)
// TypeScript widens the type — you lose the specific literal types
const palette1: Palette = {
  red: "#ff0000",
  green: [0, 255, 0],
  blue: "#0000ff",
};
// palette1.red is string | [number, number, number] — lost specificity

// With satisfies — validates the type but PRESERVES the specific inferred types
const palette2 = {
  red: "#ff0000",
  green: [0, 255, 0],
  blue: "#0000ff",
} satisfies Palette;

// Now TypeScript knows the specific types:
const r = palette2.red;    // string (not string | [number, number, number])
const g = palette2.green;  // [number, number, number] (tuple, not string | tuple)
palette2.green[0];         // number — tuple access works!
// palette2.red[0];        // Error: string doesn't support index access like tuple

// ─── Combining Advanced Types ─────────────────────────────────────────────────
// Real-world example: a type-safe event system using template literals + mapped types

type ChatEvents = {
  "message:send": { channelId: string; content: string };
  "message:delete": { messageId: string };
  "user:join": { userId: string; serverId: string };
  "user:leave": { userId: string; serverId: string };
};

// Create a type where each key becomes "on:<event>" and value is a handler
type EventHandlers<Events extends Record<string, unknown>> = {
  [K in keyof Events as `on:${string & K}`]: (payload: Events[K]) => void;
};

type ChatHandlers = EventHandlers<ChatEvents>;
// {
//   "on:message:send": (payload: { channelId: string; content: string }) => void;
//   "on:message:delete": (payload: { messageId: string }) => void;
//   "on:user:join": (payload: { userId: string; serverId: string }) => void;
//   "on:user:leave": (payload: { userId: string; serverId: string }) => void;
// }

// ─── Exercise ─────────────────────────────────────────────────────────────────
// 1. Write a mapped type `Mutable<T>` that removes `readonly` from all properties.
// 2. Write a conditional type `FlattenArray<T>` that:
//    - Returns the element type if T is an array
//    - Returns T itself if T is not an array
// 3. Create a template literal type `CamelCase<S extends string>` that converts
//    "hello-world" style strings to "helloWorld" (hint: use infer).
// 4. Use `satisfies` to create a config object that is validated against an interface
//    but preserves the literal types of its values.
