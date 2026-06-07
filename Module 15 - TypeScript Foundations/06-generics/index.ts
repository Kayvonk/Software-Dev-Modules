// 15-06: Generics in TypeScript
// Generics are reusable algorithms that work with any type.
// Write once, use safely with many types — without resorting to `any`.

// ─── Why Generics? ────────────────────────────────────────────────────────────
// Without generics, you'd need to write this for every type:
function getFirstString(arr: string[]): string | undefined { return arr[0]; }
function getFirstNumber(arr: number[]): number | undefined { return arr[0]; }

// With generics — one function that works for ANY type:
function getFirst<T>(arr: T[]): T | undefined {
  return arr[0];
}

// TypeScript infers T from the argument
const firstStr = getFirst(["a", "b", "c"]);     // T inferred as string → returns string | undefined
const firstNum = getFirst([1, 2, 3]);            // T inferred as number → returns number | undefined
const firstBool = getFirst([true, false, true]); // T inferred as boolean

console.log(firstStr); // "a"
console.log(firstNum); // 1

// ─── Generic Functions ────────────────────────────────────────────────────────

// Wraps a value with metadata
function wrapInArray<T>(value: T): T[] {
  return [value];
}

// Swaps a tuple's elements
function swap<A, B>(pair: [A, B]): [B, A] {
  return [pair[1], pair[0]];
}

console.log(wrapInArray("hello")); // ["hello"]
console.log(wrapInArray(42));      // [42]
console.log(swap(["Alice", 28]));  // [28, "Alice"]

// A typed identity function — returns exactly what it receives
function identity<T>(value: T): T {
  return value;
}

// Filters an array using a predicate
function filter<T>(arr: T[], predicate: (item: T) => boolean): T[] {
  return arr.filter(predicate);
}

const adults = filter([15, 22, 17, 30, 13], age => age >= 18);
console.log(adults); // [22, 30]

// Maps over an array, transforming each element
function map<T, U>(arr: T[], transform: (item: T) => U): U[] {
  return arr.map(transform);
}

const lengths = map(["hello", "world", "TypeScript"], s => s.length);
console.log(lengths); // [5, 5, 10]

// ─── Generic Interfaces ───────────────────────────────────────────────────────
interface ApiResponse<T> {
  data: T;
  status: number;
  message: string;
  timestamp: string;
}

interface PaginatedResponse<T> {
  items: T[];
  total: number;
  page: number;
  pageSize: number;
  hasNext: boolean;
}

// Usage — T is substituted with the actual data type
interface User {
  id: number;
  username: string;
  email: string;
}

const userResponse: ApiResponse<User> = {
  data: { id: 1, username: "alice", email: "alice@example.com" },
  status: 200,
  message: "OK",
  timestamp: new Date().toISOString(),
};

const usersPage: PaginatedResponse<User> = {
  items: [{ id: 1, username: "alice", email: "alice@example.com" }],
  total: 42,
  page: 1,
  pageSize: 20,
  hasNext: true,
};

console.log(userResponse.data.username); // alice

// ─── Generic Classes ──────────────────────────────────────────────────────────
// A type-safe stack — LIFO data structure
class Stack<T> {
  private items: T[] = [];

  push(item: T): void {
    this.items.push(item);
  }

  pop(): T | undefined {
    return this.items.pop();
  }

  peek(): T | undefined {
    return this.items[this.items.length - 1];
  }

  get size(): number {
    return this.items.length;
  }

  isEmpty(): boolean {
    return this.items.length === 0;
  }
}

const numberStack = new Stack<number>();
numberStack.push(1);
numberStack.push(2);
numberStack.push(3);
console.log(numberStack.pop()); // 3
console.log(numberStack.peek()); // 2

const stringStack = new Stack<string>();
stringStack.push("first");
stringStack.push("second");
// stringStack.push(42); // Error: Argument of type 'number' is not assignable to 'string'

// A simple key-value cache
class Cache<K, V> {
  private store = new Map<K, V>();

  set(key: K, value: V): void {
    this.store.set(key, value);
  }

  get(key: K): V | undefined {
    return this.store.get(key);
  }

  has(key: K): boolean {
    return this.store.has(key);
  }

  delete(key: K): boolean {
    return this.store.delete(key);
  }
}

const cache = new Cache<string, User>();
cache.set("user-1", { id: 1, username: "alice", email: "alice@example.com" });
console.log(cache.get("user-1")?.username); // alice

// ─── Generic Constraints (extends) ────────────────────────────────────────────
// Constrain T to only types that have certain properties

// T must have a `length` property
function logLength<T extends { length: number }>(value: T): T {
  console.log(`Length: ${value.length}`);
  return value;
}

logLength("hello");        // Length: 5 (string has .length)
logLength([1, 2, 3]);      // Length: 3 (arrays have .length)
// logLength(42);          // Error: number doesn't have .length

// T must be an object, K must be a key of T
function getProperty<T extends object, K extends keyof T>(obj: T, key: K): T[K] {
  return obj[key]; // TypeScript knows the return type is T[K]
}

const user = { id: 1, username: "alice", email: "alice@example.com" };
const id = getProperty(user, "id");           // type: number
const uname = getProperty(user, "username");  // type: string
// getProperty(user, "nonexistent");          // Error: not a key of user

// ─── Multiple Type Parameters ──────────────────────────────────────────────────
function zip<T, U>(arr1: T[], arr2: U[]): [T, U][] {
  const length = Math.min(arr1.length, arr2.length);
  return Array.from({ length }, (_, i) => [arr1[i], arr2[i]]);
}

const names = ["Alice", "Bob", "Charlie"];
const scores = [95, 87, 92];
const zipped = zip(names, scores);
console.log(zipped); // [["Alice", 95], ["Bob", 87], ["Charlie", 92]]

// ─── Built-in Generic Utility Types ───────────────────────────────────────────
// TypeScript ships with powerful generic utilities. These are your daily tools.

interface Message {
  id: string;
  content: string;
  authorId: string;
  channelId: string;
  createdAt: Date;
  editedAt?: Date;
}

// Partial<T> — makes all properties optional (useful for update payloads)
type MessageUpdate = Partial<Message>;
const update: MessageUpdate = { content: "updated content" }; // only providing what changed

// Required<T> — makes all properties required (opposite of Partial)
type FullMessage = Required<Message>;
// Every field including editedAt must be present

// Readonly<T> — makes all properties readonly
type ImmutableMessage = Readonly<Message>;
const msg: ImmutableMessage = {
  id: "msg-1",
  content: "hello",
  authorId: "user-1",
  channelId: "channel-1",
  createdAt: new Date(),
};
// msg.content = "changed"; // Error: Cannot assign to 'content' because it is read-only

// Pick<T, K> — creates a type with only the specified keys
type MessagePreview = Pick<Message, "id" | "content" | "authorId">;
const preview: MessagePreview = { id: "msg-1", content: "hello", authorId: "user-1" };

// Omit<T, K> — creates a type with all keys EXCEPT the specified ones
type MessageInput = Omit<Message, "id" | "createdAt" | "editedAt">;
const newMessage: MessageInput = {
  content: "New message",
  authorId: "user-1",
  channelId: "channel-1",
};

// Record<K, V> — creates an object type with specific key and value types
type ChannelPermissions = Record<string, "read" | "write" | "admin">;
const permissions: ChannelPermissions = {
  "channel-1": "admin",
  "channel-2": "read",
  "channel-3": "write",
};

// ReturnType<T> — extracts the return type of a function type
function fetchUser(id: string): Promise<User> {
  return Promise.resolve({ id: 1, username: "alice", email: "alice@example.com" });
}

type FetchUserReturn = ReturnType<typeof fetchUser>; // Promise<User>
type UnwrappedUser = Awaited<ReturnType<typeof fetchUser>>; // User

// Parameters<T> — extracts the parameter types of a function as a tuple
type FetchParams = Parameters<typeof fetchUser>; // [id: string]

// Extract<T, U> — extracts types from T that are assignable to U
type OnlyStrings = Extract<string | number | boolean, string>; // string

// Exclude<T, U> — removes types from T that are assignable to U
type NonNull = Exclude<string | null | undefined, null | undefined>; // string

// NonNullable<T> — removes null and undefined
type Guaranteed = NonNullable<string | null | undefined>; // string

// ─── Exercise ─────────────────────────────────────────────────────────────────
// 1. Create a generic `Queue<T>` class (FIFO — first in, first out) with enqueue, dequeue, peek.
// 2. Write a generic `merge<T>(a: T, b: Partial<T>): T` function that merges two objects.
// 3. Create a type `DeepReadonly<T>` that makes all nested properties readonly using mapped types.
// 4. Use `ReturnType` to create a type for the return value of your `createUser` function.
