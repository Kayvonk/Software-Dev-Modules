"""
Lesson 02: Inheritance and Polymorphism
Module 05 — Python Intermediate and OOP

INHERITANCE lets one class (the subclass) acquire all the attributes
and methods of another class (the base class) — and then add or change them.

Key questions to ask:
  "Is a Dog an Animal?"  → yes → Dog should inherit from Animal
  "Does a Dog HAVE an Owner?" → yes → Dog should have an Owner attribute (composition)

POLYMORPHISM means "many forms". Different classes can respond to the
same method call in different ways. Code that calls .speak() doesn't need
to know whether the object is a Dog, Cat, or Bird — it just calls speak().
"""

# ─────────────────────────────────────────────────────────────────────────────
# BASE CLASS
# ─────────────────────────────────────────────────────────────────────────────

class Animal:
    """Base class for all animals.

    Defines the interface that all animals share: a name, age, and speak().
    """

    def __init__(self, name: str, age: int) -> None:
        self.name = name
        self.age  = age

    def speak(self) -> str:
        """Every animal can speak — subclasses define HOW."""
        raise NotImplementedError(f"{type(self).__name__} must implement speak()")

    def describe(self) -> str:
        """A default description — subclasses can override this too."""
        return f"{self.name} is a {type(self).__name__} aged {self.age}"

    def __repr__(self) -> str:
        return f"{type(self).__name__}(name={self.name!r}, age={self.age})"


# ─────────────────────────────────────────────────────────────────────────────
# SUBCLASSES — inherit from Animal, add or override behaviour
# ─────────────────────────────────────────────────────────────────────────────

class Dog(Animal):
    """A Dog is an Animal that barks and has a breed."""

    def __init__(self, name: str, age: int, breed: str) -> None:
        # super() calls the parent's __init__ so we don't repeat the name/age setup
        super().__init__(name, age)
        self.breed = breed          # extra attribute specific to Dog
        self.tricks: list[str] = []

    def speak(self) -> str:
        return f"{self.name} says: Woof!"

    def learn_trick(self, trick: str) -> None:
        self.tricks.append(trick)

    def describe(self) -> str:
        base = super().describe()   # call parent's describe()
        return f"{base}, breed: {self.breed}"


class Cat(Animal):
    """A Cat is an Animal that meows and may or may not care about you."""

    def __init__(self, name: str, age: int, indoor: bool = True) -> None:
        super().__init__(name, age)
        self.indoor = indoor

    def speak(self) -> str:
        return f"{self.name} says: Meow."

    def describe(self) -> str:
        location = "indoor" if self.indoor else "outdoor"
        return f"{super().describe()}, {location} cat"


class Bird(Animal):
    """A Bird is an Animal that tweets and can fly."""

    def __init__(self, name: str, age: int, can_fly: bool = True) -> None:
        super().__init__(name, age)
        self.can_fly = can_fly

    def speak(self) -> str:
        return f"{self.name} says: Tweet!"

    def describe(self) -> str:
        flight = "can fly" if self.can_fly else "flightless"
        return f"{super().describe()}, {flight}"


class Parrot(Bird):
    """A Parrot is a Bird that can mimic words — two levels of inheritance."""

    def __init__(self, name: str, age: int, vocabulary: list[str]) -> None:
        super().__init__(name, age, can_fly=True)
        self.vocabulary = vocabulary

    def speak(self) -> str:
        if self.vocabulary:
            import random
            word = random.choice(self.vocabulary)
            return f"{self.name} says: {word}!"
        return f"{self.name} says: Tweet!"


# ─────────────────────────────────────────────────────────────────────────────
# POLYMORPHISM — one interface, many implementations
# ─────────────────────────────────────────────────────────────────────────────

print("=" * 55)
print("Polymorphism — calling .speak() on mixed types")
print("=" * 55)

animals: list[Animal] = [
    Dog("Rex",    3, "German Shepherd"),
    Cat("Whiskers", 5),
    Bird("Tweety", 1),
    Parrot("Polly", 4, ["Polly wants a cracker", "Hello!", "Pretty bird"]),
    Dog("Max",    7, "Border Collie"),
    Cat("Luna",   2, indoor=False),
]

# This loop doesn't know or care what specific type each animal is.
# It just calls .speak() — Python finds the right method for each object.
# This IS polymorphism.
for animal in animals:
    print(f"  {animal.speak()}")

print()
for animal in animals:
    print(f"  {animal.describe()}")


# ─────────────────────────────────────────────────────────────────────────────
# isinstance() — check if an object is an instance of a class (or its parents)
# ─────────────────────────────────────────────────────────────────────────────

print("\n" + "=" * 55)
print("isinstance()")
print("=" * 55)

polly = animals[3]  # the Parrot

print(f"isinstance(polly, Parrot): {isinstance(polly, Parrot)}")   # True
print(f"isinstance(polly, Bird):   {isinstance(polly, Bird)}")     # True  — Parrot IS a Bird
print(f"isinstance(polly, Animal): {isinstance(polly, Animal)}")   # True  — Parrot IS an Animal
print(f"isinstance(polly, Dog):    {isinstance(polly, Dog)}")      # False

# Use isinstance() to filter specific types from a mixed list
dogs = [a for a in animals if isinstance(a, Dog)]
print(f"\nDogs: {[d.name for d in dogs]}")

birds = [a for a in animals if isinstance(a, Bird)]   # includes Parrot!
print(f"Birds (incl. Parrot subclass): {[b.name for b in birds]}")


# ─────────────────────────────────────────────────────────────────────────────
# METHOD RESOLUTION ORDER (MRO)
#
# When Python looks for a method, it follows the MRO — a linear ordering of
# the class hierarchy. You can inspect it with ClassName.__mro__
# ─────────────────────────────────────────────────────────────────────────────

print("\n" + "=" * 55)
print("Method Resolution Order")
print("=" * 55)

print("Parrot MRO:")
for cls in Parrot.__mro__:
    print(f"  {cls}")


# ─────────────────────────────────────────────────────────────────────────────
# SUPER() IN DEPTH
# ─────────────────────────────────────────────────────────────────────────────

print("\n" + "=" * 55)
print("super() demo")
print("=" * 55)

rex = Dog("Rex", 3, "German Shepherd")
rex.learn_trick("sit")
rex.learn_trick("roll over")
print(f"{rex.name} knows: {rex.tricks}")
print(rex.describe())   # calls Dog.describe() which calls Animal.describe() via super()


# ─────────────────────────────────────────────────────────────────────────────
# ABSTRACT BASE CLASS — enforce that subclasses implement certain methods
# ─────────────────────────────────────────────────────────────────────────────

from abc import ABC, abstractmethod

class Shape(ABC):
    """Abstract base class — cannot be instantiated directly.
    Any class that inherits from Shape MUST implement area() and perimeter().
    """

    @abstractmethod
    def area(self) -> float:
        ...

    @abstractmethod
    def perimeter(self) -> float:
        ...

    def describe(self) -> str:
        return (f"{type(self).__name__}: "
                f"area={self.area():.2f}, perimeter={self.perimeter():.2f}")


import math

class Circle(Shape):
    def __init__(self, radius: float) -> None:
        self.radius = radius

    def area(self) -> float:
        return math.pi * self.radius ** 2

    def perimeter(self) -> float:
        return 2 * math.pi * self.radius


class Rectangle(Shape):
    def __init__(self, width: float, height: float) -> None:
        self.width  = width
        self.height = height

    def area(self) -> float:
        return self.width * self.height

    def perimeter(self) -> float:
        return 2 * (self.width + self.height)


print("\n" + "=" * 55)
print("Abstract Base Classes")
print("=" * 55)

shapes: list[Shape] = [
    Circle(5),
    Rectangle(4, 6),
    Circle(1),
    Rectangle(10, 2),
]

for shape in shapes:
    print(f"  {shape.describe()}")

total_area = sum(s.area() for s in shapes)
print(f"\nTotal area: {total_area:.2f}")

# Try to instantiate the abstract class directly → TypeError
try:
    s = Shape()
except TypeError as e:
    print(f"\nCannot instantiate Shape: {e}")


# ─────────────────────────────────────────────────────────────────────────────
# Exercise:
# 1. Add a Fish class that inherits from Animal. Fish says "...<bubble>..."
#    and has a water_type attribute ("fresh" or "salt").
#
# 2. Write a function make_chorus(animals) that returns a list of all the
#    speak() results joined by newlines. Test it with your animal list.
#
# 3. Add a Triangle class to the Shape hierarchy. Its perimeter is the
#    sum of its three sides. For area, use Heron's formula.
# ─────────────────────────────────────────────────────────────────────────────
