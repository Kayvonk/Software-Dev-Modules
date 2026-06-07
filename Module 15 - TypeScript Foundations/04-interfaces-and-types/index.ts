// 15-04: Interfaces and Type Aliases
// Interfaces define object shapes. Type aliases are more flexible — they can
// alias primitives, unions, tuples, and more. Both are erased at compile time.

// ─── Interface — Defining Object Shapes ───────────────────────────────────────
interface User {
  id: number;
  username: string;
  email: string;
}

const alice: User = {
  id: 1,
  username: "alice",
  email: "alice@example.com",
};
console.log(alice);

// ─── Optional Properties (?) ──────────────────────────────────────────────────
// Mark a property optional with ?
// Its type becomes: type | undefined
interface UserProfile {
  id: number;
  username: string;
  bio?: string;          // optional — may or may not exist
  avatarUrl?: string;    // optional
}

const minimalProfile: UserProfile = { id: 1, username: "bob" };        // fine — bio and avatarUrl omitted
const fullProfile: UserProfile = { id: 2, username: "carol", bio: "Developer" }; // fine too

// Accessing optional properties requires a check (with strictNullChecks)
function printBio(profile: UserProfile): void {
  if (profile.bio) {
    console.log(`Bio: ${profile.bio}`);
  } else {
    console.log("No bio set");
  }
}
printBio(minimalProfile); // No bio set
printBio(fullProfile);    // Bio: Developer

// ─── Readonly Properties ──────────────────────────────────────────────────────
// readonly prevents reassignment after the object is created
interface Config {
  readonly apiKey: string;
  readonly baseUrl: string;
  timeout: number;       // mutable
}

const config: Config = {
  apiKey: "abc123",
  baseUrl: "https://api.example.com",
  timeout: 5000,
};

config.timeout = 10000;    // fine
// config.apiKey = "xyz";  // Error: Cannot assign to 'apiKey' because it is a read-only property

// ─── Extending Interfaces ─────────────────────────────────────────────────────
// Interfaces can extend other interfaces — adds all properties from the parent
interface Animal {
  name: string;
  sound(): string;
}

interface Dog extends Animal {
  breed: string;
  fetch(): void;
}

// Dog has: name, sound(), breed, fetch()
const rex: Dog = {
  name: "Rex",
  breed: "Labrador",
  sound: () => "Woof",
  fetch: () => console.log("Rex fetches the ball!"),
};
console.log(`${rex.name} says: ${rex.sound()}`);

// Extending multiple interfaces
interface Timestamped {
  createdAt: Date;
  updatedAt: Date;
}

interface Message extends User, Timestamped {
  content: string;
}

// ─── Type Aliases ─────────────────────────────────────────────────────────────
// Type aliases use the `type` keyword instead of `interface`
// They can define any type — not just objects.

// Aliasing primitive types (useful for domain clarity)
type UserId = number;
type ServerName = string;

// Aliasing union types
type Status = "pending" | "active" | "suspended";
type ID = string | number;

// Aliasing tuple types
type Coordinate = [latitude: number, longitude: number];
type NamedEntry = [name: string, value: string | number];

// Aliasing function types
type Predicate<T> = (value: T) => boolean;
type EventHandler = (event: MouseEvent) => void;

// Object type alias — looks like interface but uses =
type Point = {
  x: number;
  y: number;
};

const origin: Point = { x: 0, y: 0 };

// ─── Intersection Types (&) ───────────────────────────────────────────────────
// Intersection combines multiple types — the result must satisfy ALL of them
// This is the type alias equivalent of interface extending

type Admin = {
  role: "admin";
  permissions: string[];
};

type AdminUser = User & Admin; // has all User AND Admin properties

const adminAlice: AdminUser = {
  id: 1,
  username: "alice",
  email: "alice@example.com",
  role: "admin",
  permissions: ["read", "write", "delete"],
};
console.log(adminAlice);

// ─── Index Signatures ─────────────────────────────────────────────────────────
// When you don't know the exact property names ahead of time
// but you know the shape of the values

interface StringMap {
  [key: string]: string; // any string key → string value
}

const translations: StringMap = {
  hello: "hola",
  goodbye: "adiós",
  thanks: "gracias",
};
console.log(translations["hello"]); // "hola"

// Index signature with known properties mixed in
interface UserCache {
  count: number;             // known property
  [userId: string]: User | number;  // dynamic properties (must include count's type)
}

// ─── Discriminated Unions ─────────────────────────────────────────────────────
// A union where each member has a literal "tag" field
// TypeScript uses the tag to narrow to the correct type

type Circle = {
  kind: "circle";    // literal type — the discriminant
  radius: number;
};

type Rectangle = {
  kind: "rectangle"; // different literal type
  width: number;
  height: number;
};

type Triangle = {
  kind: "triangle";
  base: number;
  height: number;
};

type Shape = Circle | Rectangle | Triangle;

function calculateArea(shape: Shape): number {
  switch (shape.kind) {          // TypeScript narrows based on `kind`
    case "circle":
      return Math.PI * shape.radius ** 2;  // shape is Circle here
    case "rectangle":
      return shape.width * shape.height;   // shape is Rectangle here
    case "triangle":
      return 0.5 * shape.base * shape.height; // shape is Triangle here
    default:
      const _exhaustive: never = shape;
      return _exhaustive;
  }
}

const myCircle: Circle = { kind: "circle", radius: 5 };
const myRect: Rectangle = { kind: "rectangle", width: 10, height: 4 };

console.log(calculateArea(myCircle)); // 78.53...
console.log(calculateArea(myRect));   // 40

// ─── Interface vs Type: When to Use Each ─────────────────────────────────────

// Use INTERFACE when:
// - Defining the shape of objects or classes (its primary purpose)
// - You want declaration merging (see below)
// - You're writing a public API or library (interfaces are more extendable)

// Use TYPE when:
// - You need to alias a union, intersection, tuple, or primitive
// - You need a mapped type or conditional type
// - The type doesn't need to be extended by others

// ─── Declaration Merging (interfaces only) ────────────────────────────────────
// You can declare the same interface multiple times and TypeScript merges them.
// This is used to extend third-party library types.

interface Window {
  myCustomProperty: string; // adds a property to the global Window interface
}

// You CANNOT do this with type aliases — they cannot be declared twice.

// ─── Exercise ─────────────────────────────────────────────────────────────────
// 1. Create an interface `Vehicle` with name, speed, and fuel properties.
//    Extend it with `ElectricVehicle` that adds batteryLevel.
// 2. Create a discriminated union `Notification` with types:
//    "success", "error", "warning" — each with a message field,
//    and "error" also has a `code: number` field.
// 3. Write a function `renderNotification(n: Notification): string`
//    that handles each type differently.
// 4. Create a type alias `Callback<T>` for a function that takes a T and returns void.
