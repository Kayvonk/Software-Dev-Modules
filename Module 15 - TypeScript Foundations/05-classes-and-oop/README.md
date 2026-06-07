# Classes and OOP in TypeScript

## What You'll Learn
- Class syntax and access modifiers (public, private, protected, readonly)
- Constructor parameter shorthand
- Getters and setters
- Static members
- Abstract classes
- The `implements` keyword for interface contracts
- A real-world example: a typed EventEmitter

## Explanation

### TypeScript Classes vs JavaScript Classes

TypeScript classes are JavaScript classes with:
1. **Type annotations** on properties and methods
2. **Access modifiers** (public/private/protected/readonly) enforced at compile time
3. **Abstract classes** — classes that can't be instantiated directly
4. **The `implements` keyword** — verifying a class satisfies an interface

At runtime, all TypeScript classes compile to standard JavaScript classes. Access modifiers are a compile-time fiction — a `private` property is still accessible at runtime via `(obj as any).privateField`.

### Access Modifiers

| Modifier | Accessible in class | Accessible in subclass | Accessible outside |
|---|---|---|---|
| `public` | Yes | Yes | Yes (default) |
| `protected` | Yes | Yes | No |
| `private` | Yes | No | No |
| `readonly` | Can read anywhere allowed | Can read | Can read, cannot write |

### Constructor Parameter Shorthand

Without shorthand (verbose):
```typescript
class User {
  public id: number;
  private email: string;

  constructor(id: number, email: string) {
    this.id = id;
    this.email = email;
  }
}
```

With shorthand (concise):
```typescript
class User {
  constructor(
    public id: number,
    private email: string
  ) {} // TypeScript creates and assigns the properties automatically
}
```

The shorthand is the idiomatic TypeScript style.

### Abstract Classes vs Interfaces

| | Abstract Class | Interface |
|---|---|---|
| Can have implementation | Yes | No |
| Can have constructor | Yes | No |
| Can be instantiated | No | N/A |
| Multiple inheritance | No (only one `extends`) | Yes (multiple `implements`) |
| Runtime existence | Yes (JS class) | No (erased at compile time) |

Use abstract classes when subclasses share some concrete implementation. Use interfaces when you only want to define a contract.

```typescript
abstract class Repository<T> {
  // Concrete — shared implementation
  async findById(id: string): Promise<T | null> {
    const results = await this.query(`SELECT * WHERE id = '${id}'`);
    return results[0] ?? null;
  }

  // Abstract — each subclass provides its own
  abstract query(sql: string): Promise<T[]>;
  abstract save(entity: T): Promise<void>;
}
```

### Getters and Setters

Getters and setters give you property-like access with method-like control:

```typescript
class Circle {
  private _radius: number;

  constructor(radius: number) { this._radius = radius; }

  get area(): number {
    return Math.PI * this._radius ** 2; // computed on access
  }

  get radius(): number { return this._radius; }

  set radius(value: number) {
    if (value < 0) throw new Error("Radius must be non-negative");
    this._radius = value;
  }
}

const c = new Circle(5);
console.log(c.area);   // 78.54 — reads like a property, calls the getter
c.radius = 10;         // writes like a property, calls the setter with validation
```

### The Typed EventEmitter Pattern

The full example shows a practical application of generics with classes. The `TypedEventEmitter<Events>` class uses:
- A generic type parameter constrained to a record of event names → callback functions
- `keyof Events` to restrict event names to only known events
- `Parameters<Events[K]>` to get the argument types for each event's callback

This means:
```typescript
chatEmitter.emit("connect", "user-123");       // correctly typed
chatEmitter.emit("connect", 42);               // Error: number is not string
chatEmitter.on("message", (ch, content, id) => ...); // TypeScript knows all 3 args
```

## Key Concepts

- **public/private/protected**: compile-time access control — not enforced at runtime
- **readonly**: prevents reassignment after initialization
- **Constructor shorthand**: `constructor(public id: number)` creates and assigns `this.id`
- **Abstract class**: defines required methods that subclasses must implement; cannot be instantiated
- **implements**: tells TypeScript a class satisfies an interface contract
- **static**: belongs to the class itself, not instances
- **getter/setter**: property-like access with validation/computation logic

## Try It

```bash
npx ts-node index.ts
```

1. Try accessing a `private` property from outside the class — read the error
2. Add a new event to `EventMap` and notice that TypeScript knows the argument types in `on()` and `emit()`
3. Add a `protected` method to `Animal` and try calling it from a subclass vs directly on an instance
4. Create a class with `readonly` properties and try to reassign them after construction

## Summary

TypeScript classes extend JavaScript classes with compile-time access control and type safety. The constructor parameter shorthand eliminates boilerplate. Abstract classes enforce that subclasses implement specific methods while sharing concrete implementations. The `implements` keyword creates a formal contract between a class and one or more interfaces. Together, these tools enable large codebases to maintain clear boundaries between components.
