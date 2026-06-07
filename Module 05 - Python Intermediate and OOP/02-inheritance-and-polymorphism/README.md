# Inheritance and Polymorphism

## What You'll Learn

- How to build a class hierarchy using inheritance
- How `super()` lets subclasses reuse parent logic
- How to use `isinstance()` to safely check types
- What polymorphism means and why it makes code flexible
- How to enforce contracts with abstract base classes (`abc`)

## Explanation

Inheritance answers one question: **"Is a Dog an Animal?"** If yes, `Dog` should inherit
from `Animal` and automatically gain all of `Animal`'s attributes and methods. The subclass
can then *override* methods it wants to change and *extend* with brand-new ones.

Polymorphism is what you get for free: once every subclass implements the same method
(`speak()`, `area()`, etc.), you can write code that works on a list of mixed types
without caring about the specifics. Python finds the right method at runtime.

Abstract base classes (from the `abc` module) make the contract explicit — the interpreter
will refuse to instantiate a class that forgets to implement a required method.

## Key Concepts

**Defining a base class and a subclass:**

```python
class Animal:
    def __init__(self, name: str, age: int) -> None:
        self.name = name
        self.age  = age

    def speak(self) -> str:
        raise NotImplementedError("subclasses must implement speak()")

class Dog(Animal):                         # Dog inherits from Animal
    def __init__(self, name: str, age: int, breed: str) -> None:
        super().__init__(name, age)        # delegate to parent __init__
        self.breed = breed

    def speak(self) -> str:                # override the parent method
        return f"{self.name} says: Woof!"
```

**Using `super()` to extend (not replace) parent behaviour:**

```python
class Dog(Animal):
    def describe(self) -> str:
        base = super().describe()          # get the parent's string
        return f"{base}, breed: {self.breed}"  # add to it
```

**Polymorphism — one loop, many types:**

```python
animals: list[Animal] = [Dog("Rex", 3, "Shepherd"), Cat("Luna", 2), Bird("Tweety", 1)]

for animal in animals:
    print(animal.speak())   # Python picks the right speak() for each object
```

**`isinstance()` — type-safe checks that respect the hierarchy:**

```python
polly = Parrot("Polly", 4, ["Hello", "Pretty bird"])

isinstance(polly, Parrot)   # True
isinstance(polly, Bird)     # True  — Parrot IS-A Bird
isinstance(polly, Animal)   # True  — Parrot IS-A Animal
isinstance(polly, Dog)      # False
```

**Abstract base classes enforce the interface:**

```python
from abc import ABC, abstractmethod

class Shape(ABC):
    @abstractmethod
    def area(self) -> float: ...

    @abstractmethod
    def perimeter(self) -> float: ...

class Circle(Shape):
    def __init__(self, radius: float) -> None:
        self.radius = radius

    def area(self) -> float:
        return 3.14159 * self.radius ** 2

    def perimeter(self) -> float:
        return 2 * 3.14159 * self.radius

# Shape()   → TypeError: Can't instantiate abstract class
# Circle()  → works, because it implements both required methods
```

**Method Resolution Order (MRO):**

Python uses a well-defined algorithm (C3 linearisation) to decide which class's method
runs when the same method name exists at multiple levels:

```python
print(Parrot.__mro__)
# (<class 'Parrot'>, <class 'Bird'>, <class 'Animal'>, <class 'object'>)
```

## Try It

Run the file and read every section of output:

```
python main.py
```

Then trace through what happens step by step:

1. Why does `polly.speak()` print something random?
2. What does `super().describe()` return inside `Dog.describe()`?
3. What error do you get if you forget to implement `area()` in `Rectangle`?

## Summary

| Concept | One-line definition |
|---|---|
| Inheritance | A subclass acquires its parent's attributes and methods |
| `super()` | Calls the next class in the MRO — usually the parent |
| Method overriding | Replacing a parent method with a subclass-specific version |
| Polymorphism | Many types, one interface — same call, different behaviour |
| `isinstance()` | Checks type membership including the full hierarchy |
| Abstract class | A class that *must* be subclassed; cannot be instantiated directly |

The `isinstance()` / polymorphism combination is the cornerstone of good OOP design:
write functions that accept a *base type*, and let subclasses fill in the details.
