// 15-05: Classes and OOP in TypeScript
// TypeScript adds compile-time access control (public/private/protected/readonly)
// on top of JavaScript's prototype-based system.
// At runtime, `private` is not enforced — it's a compile-time-only check.

// ─── Basic Class Syntax ───────────────────────────────────────────────────────
class Animal {
  name: string;
  private sound: string; // only accessible within Animal

  constructor(name: string, sound: string) {
    this.name = name;
    this.sound = sound;
  }

  speak(): string {
    return `${this.name} says ${this.sound}`;
  }
}

const cat = new Animal("Whiskers", "meow");
console.log(cat.speak());       // Whiskers says meow
// console.log(cat.sound);      // Error: Property 'sound' is private

// ─── Constructor Parameter Shorthand ──────────────────────────────────────────
// Adding an access modifier to constructor parameters automatically creates
// and assigns a class property — eliminates boilerplate

class User {
  constructor(
    public readonly id: number,       // creates this.id (readonly — can't reassign)
    public username: string,          // creates this.username
    private email: string,            // creates this.email (private)
    protected role: string = "member" // creates this.role (protected, with default)
  ) {}

  getEmail(): string {
    return this.email; // accessible inside the class
  }

  describe(): string {
    return `User #${this.id}: ${this.username} (${this.role})`;
  }
}

const user = new User(1, "alice", "alice@example.com");
console.log(user.describe());       // User #1: alice (member)
console.log(user.getEmail());       // alice@example.com
// console.log(user.email);         // Error: private
// console.log(user.role);          // Error: protected

// ─── Access Modifiers ─────────────────────────────────────────────────────────
// public:    accessible from anywhere (default)
// private:   only accessible within the class itself
// protected: accessible within the class AND subclasses
// readonly:  can only be assigned in the constructor or at declaration

class BankAccount {
  public owner: string;
  private balance: number;
  protected accountNumber: string;
  readonly createdAt: Date;

  constructor(owner: string, initialBalance: number, accountNumber: string) {
    this.owner = owner;
    this.balance = initialBalance;
    this.accountNumber = accountNumber;
    this.createdAt = new Date(); // readonly — set once in constructor
  }

  deposit(amount: number): void {
    if (amount <= 0) throw new Error("Deposit must be positive");
    this.balance += amount;
  }

  withdraw(amount: number): void {
    if (amount > this.balance) throw new Error("Insufficient funds");
    this.balance -= amount;
  }

  getBalance(): number {
    return this.balance; // controlled access to private field
  }
}

const account = new BankAccount("Alice", 1000, "ACC-001");
account.deposit(500);
console.log(account.getBalance()); // 1500

// ─── Getters and Setters ──────────────────────────────────────────────────────
// Get/set allow you to run logic when a property is read or written
// They look like property access to the caller, not method calls

class Temperature {
  private _celsius: number;

  constructor(celsius: number) {
    this._celsius = celsius;
  }

  // Getter — called when you read temperature.fahrenheit
  get fahrenheit(): number {
    return this._celsius * 9 / 5 + 32;
  }

  // Setter — called when you assign temperature.fahrenheit = value
  set fahrenheit(value: number) {
    this._celsius = (value - 32) * 5 / 9;
  }

  get celsius(): number {
    return this._celsius;
  }

  set celsius(value: number) {
    if (value < -273.15) throw new Error("Temperature below absolute zero");
    this._celsius = value;
  }
}

const temp = new Temperature(100);
console.log(temp.fahrenheit); // 212
temp.fahrenheit = 32;
console.log(temp.celsius);    // 0

// ─── Static Members ───────────────────────────────────────────────────────────
// Static properties and methods belong to the class, not instances
// Access them on the class itself, not on instances

class IdGenerator {
  private static nextId = 1;

  static generate(): number {
    return IdGenerator.nextId++;
  }

  static reset(): void {
    IdGenerator.nextId = 1;
  }
}

console.log(IdGenerator.generate()); // 1
console.log(IdGenerator.generate()); // 2
console.log(IdGenerator.generate()); // 3

// ─── Abstract Classes ─────────────────────────────────────────────────────────
// Abstract classes can't be instantiated directly.
// They define the SHAPE that subclasses must implement.
// Use when multiple classes share common code but differ in specific behaviors.

abstract class Shape {
  abstract area(): number;         // subclasses MUST implement this
  abstract perimeter(): number;    // subclasses MUST implement this

  // Concrete method shared by all shapes
  describe(): string {
    return `Area: ${this.area().toFixed(2)}, Perimeter: ${this.perimeter().toFixed(2)}`;
  }
}

class Circle extends Shape {
  constructor(private radius: number) { super(); }

  area(): number {
    return Math.PI * this.radius ** 2;
  }

  perimeter(): number {
    return 2 * Math.PI * this.radius;
  }
}

class Rectangle extends Shape {
  constructor(private width: number, private height: number) { super(); }

  area(): number {
    return this.width * this.height;
  }

  perimeter(): number {
    return 2 * (this.width + this.height);
  }
}

const circle = new Circle(5);
const rect = new Rectangle(4, 6);
// const shape = new Shape(); // Error: Cannot create an instance of an abstract class
console.log(circle.describe()); // Area: 78.54, Perimeter: 31.42
console.log(rect.describe());   // Area: 24.00, Perimeter: 20.00

// ─── Implements Keyword ───────────────────────────────────────────────────────
// `implements` tells TypeScript that a class must satisfy an interface.
// Unlike abstract classes, interfaces provide NO implementation — just the contract.
// A class can implement multiple interfaces.

interface Serializable {
  serialize(): string;
  deserialize(data: string): void;
}

interface Loggable {
  log(message: string): void;
}

class ServerConfig implements Serializable, Loggable {
  private settings: Record<string, string> = {};

  serialize(): string {
    return JSON.stringify(this.settings);
  }

  deserialize(data: string): void {
    this.settings = JSON.parse(data);
  }

  log(message: string): void {
    console.log(`[ServerConfig] ${message}`);
  }

  set(key: string, value: string): void {
    this.settings[key] = value;
  }
}

const cfg = new ServerConfig();
cfg.set("host", "localhost");
cfg.set("port", "3000");
const json = cfg.serialize();
cfg.log(`Serialized: ${json}`); // [ServerConfig] Serialized: {"host":"localhost","port":"3000"}

// ─── Full Example: Typed EventEmitter ─────────────────────────────────────────
// A type-safe event emitter where TypeScript knows which arguments
// each event name expects.

// Define the event map — maps event names to their callback signatures
type EventMap = {
  connect: (userId: string) => void;
  disconnect: (userId: string, reason: string) => void;
  message: (channel: string, content: string, authorId: string) => void;
  error: (err: Error) => void;
};

class TypedEventEmitter<Events extends Record<string, (...args: any[]) => void>> {
  // Map from event name → list of handlers
  private listeners = new Map<keyof Events, Array<(...args: any[]) => void>>();

  on<K extends keyof Events>(event: K, listener: Events[K]): this {
    if (!this.listeners.has(event)) {
      this.listeners.set(event, []);
    }
    this.listeners.get(event)!.push(listener);
    return this; // enables chaining
  }

  off<K extends keyof Events>(event: K, listener: Events[K]): this {
    const handlers = this.listeners.get(event);
    if (handlers) {
      const index = handlers.indexOf(listener);
      if (index !== -1) handlers.splice(index, 1);
    }
    return this;
  }

  emit<K extends keyof Events>(event: K, ...args: Parameters<Events[K]>): void {
    const handlers = this.listeners.get(event) ?? [];
    handlers.forEach(handler => handler(...args));
  }
}

// Create a type-safe emitter for our chat app events
const chatEmitter = new TypedEventEmitter<EventMap>();

// TypeScript knows the exact argument types for each event
chatEmitter.on("connect", (userId) => {
  console.log(`User connected: ${userId}`);
});

chatEmitter.on("message", (channel, content, authorId) => {
  console.log(`[${channel}] ${authorId}: ${content}`);
});

chatEmitter.on("error", (err) => {
  console.error(`Error: ${err.message}`);
});

// Emit events — TypeScript checks the argument types
chatEmitter.emit("connect", "user-123");
chatEmitter.emit("message", "#general", "Hello everyone!", "user-123");
// chatEmitter.emit("connect", 42); // Error: Argument of type 'number' is not assignable to 'string'

// ─── Exercise ─────────────────────────────────────────────────────────────────
// 1. Create an abstract class `Vehicle` with abstract methods `start()` and `stop()`,
//    and a shared `describe()` method. Implement it with `Car` and `Truck`.
// 2. Add getters/setters to `BankAccount` for balance that validate no negative deposits.
// 3. Add a static `fromJSON` factory method to `ServerConfig` that deserializes and returns a new instance.
// 4. Extend `TypedEventEmitter` to support `once()` — a listener that fires only one time.
