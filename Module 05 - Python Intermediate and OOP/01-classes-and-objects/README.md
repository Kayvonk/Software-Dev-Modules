# Classes and Objects

## What You'll Learn

- What a class is and how to define one
- The difference between a class (template) and an instance (object)
- `__init__`: the constructor method
- Instance variables vs class variables
- `self`: how Python passes the object to its own methods
- The `@property` decorator for controlled attribute access

---

## Explanation

Object-Oriented Programming models the world as a collection of **objects**. Each object bundles together:

- **Attributes** (data): what the object *is* — a bank account's balance, a dog's name
- **Methods** (behaviour): what the object *does* — deposit money, bark

Without classes, you'd pass related data around as separate variables to every function that needs them. Classes keep related data and behaviour together — this is called **encapsulation**.

---

## Key Concepts

### Defining a Class

```python
class Dog:
    species = "Canis familiaris"    # class variable — shared by all instances

    def __init__(self, name, breed):
        self.name  = name    # instance variables — unique to each object
        self.breed = breed

    def bark(self):
        return f"{self.name} says Woof!"
```

- `class ClassName:` — defines the class
- `def __init__(self, ...)` — the **constructor**, called when creating an instance
- `self` — a reference to the instance; Python passes it automatically

### Creating Instances

```python
fido  = Dog("Fido", "Labrador")      # creates one Dog object
buddy = Dog("Buddy", "Poodle")       # creates a separate Dog object

fido.name    # "Fido"
buddy.name   # "Buddy"   — each instance has its own name
Dog.species  # "Canis familiaris" — class variable, shared
```

### Class vs Instance Variables

```python
class Counter:
    count = 0               # class variable — shared across ALL instances

    def __init__(self):
        Counter.count += 1  # modify the class variable
        self.id = Counter.count  # each instance gets a unique id
```

Modifying an instance variable never affects the class or other instances. Modifying a class variable affects all instances that haven't overridden it.

### self

Every method's first parameter is `self` — Python passes the instance automatically:

```python
fido.bark()          # Python calls: Dog.bark(fido)
```

You can call it anything, but `self` is the universal convention.

### The @property Decorator

Use `@property` to make a method look like an attribute — gives you read-only access or the ability to add validation:

```python
class Circle:
    def __init__(self, radius):
        self._radius = radius   # _ signals "internal, don't touch directly"

    @property
    def radius(self):
        return self._radius

    @radius.setter
    def radius(self, value):
        if value < 0:
            raise ValueError("Radius cannot be negative")
        self._radius = value

    @property
    def area(self):
        import math
        return math.pi * self._radius ** 2
```

```python
c = Circle(5)
c.radius        # 5    — calls the getter
c.area          # 78.5 — computed on demand
c.radius = 10   # calls the setter — validation happens here
c.radius = -1   # raises ValueError
```

### Dunder Methods (preview)

Python calls special methods automatically:

```python
__init__   # called on creation: obj = MyClass()
__repr__   # called by repr(obj) and in the REPL
__str__    # called by print(obj) and str(obj)
```

---

## Try It

```bash
python main.py
```

In the REPL:

```python
>>> class Point:
...     def __init__(self, x, y):
...         self.x, self.y = x, y
...     def __repr__(self):
...         return f"Point({self.x}, {self.y})"
...
>>> p = Point(3, 4)
>>> p
Point(3, 4)
>>> p.x
3
```

---

## Summary

- A **class** is a template; an **instance** is one object created from that template
- `__init__(self, ...)` is the constructor — runs automatically on creation
- **Instance variables** (`self.x`) are unique to each object; **class variables** are shared
- `self` is the first parameter of every instance method — Python passes it automatically
- `@property` turns a method into a read-only attribute, optionally with a setter
- Prefix "private" attributes with `_` by convention (Python won't enforce it, but humans will respect it)
