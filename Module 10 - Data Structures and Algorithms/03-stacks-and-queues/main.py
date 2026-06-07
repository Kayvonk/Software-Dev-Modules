"""
Lesson 03: Stacks and Queues
Module 10 — Data Structures and Algorithms

STACK — Last In, First Out (LIFO)
  Push items onto the top, pop from the top.
  MENTAL MODEL: A pile of plates. You put plates on top; you take from the top.
  The first plate you put down is the last one you'll reach.

  Real uses:
    - Undo/redo in editors
    - Function call stack (recursion)
    - Bracket matching ({[()]})
    - Backtracking algorithms (DFS)
    - Expression evaluation (postfix)

QUEUE — First In, First Out (FIFO)
  Enqueue at the back, dequeue from the front.
  MENTAL MODEL: A line at the grocery store. First person in line
  is first to check out.

  Real uses:
    - Task scheduling (OS, job queues)
    - BFS graph traversal
    - Print queues
    - Message queues (async communication)
    - Rate limiting

DEQUE — Double-Ended Queue
  Can push/pop from both ends in O(1).
"""

from collections import deque  # Python's built-in deque: O(1) both ends
from typing import TypeVar, Generic, Optional

T = TypeVar('T')


# =============================================================================
# STACK IMPLEMENTATION
# Uses a Python list as the backing store.
# push/pop at the END of the list = O(1) amortized.
# =============================================================================

class Stack(Generic[T]):
    """
    LIFO stack backed by a Python list.

    Interface:
      push(item)  — add to top: O(1)
      pop()       — remove from top: O(1)
      peek()      — view top without removing: O(1)
      is_empty()  — check if empty: O(1)
      size()      — number of items: O(1)
    """
    def __init__(self) -> None:
        self._data: list[T] = []

    def push(self, item: T) -> None:
        """Add item to the top of the stack."""
        self._data.append(item)   # list.append is O(1) amortized

    def pop(self) -> T:
        """Remove and return the top item. Raises IndexError if empty."""
        if self.is_empty():
            raise IndexError("pop from empty stack")
        return self._data.pop()   # list.pop() from end is O(1)

    def peek(self) -> T:
        """Return the top item without removing it."""
        if self.is_empty():
            raise IndexError("peek at empty stack")
        return self._data[-1]

    def is_empty(self) -> bool:
        return len(self._data) == 0

    def size(self) -> int:
        return len(self._data)

    def __repr__(self) -> str:
        return f"Stack(top→bottom: {list(reversed(self._data))})"


# =============================================================================
# QUEUE IMPLEMENTATION
# Uses collections.deque for O(1) both ends.
# Using a plain list for a queue is a mistake: list.pop(0) is O(n).
# =============================================================================

class Queue(Generic[T]):
    """
    FIFO queue backed by collections.deque.

    Interface:
      enqueue(item) — add to back: O(1)
      dequeue()     — remove from front: O(1)
      front()       — view front: O(1)
      is_empty()    — O(1)
      size()        — O(1)
    """
    def __init__(self) -> None:
        self._data: deque[T] = deque()

    def enqueue(self, item: T) -> None:
        """Add item to the back of the queue."""
        self._data.append(item)          # O(1) — append to right end

    def dequeue(self) -> T:
        """Remove and return the front item."""
        if self.is_empty():
            raise IndexError("dequeue from empty queue")
        return self._data.popleft()      # O(1) — pop from left end

    def front(self) -> T:
        """Return the front item without removing it."""
        if self.is_empty():
            raise IndexError("front of empty queue")
        return self._data[0]

    def is_empty(self) -> bool:
        return len(self._data) == 0

    def size(self) -> int:
        return len(self._data)

    def __repr__(self) -> str:
        return f"Queue(front→back: {list(self._data)})"


# =============================================================================
# REAL-WORLD APPLICATIONS
# =============================================================================

def check_brackets(expression: str) -> bool:
    """
    Check if brackets in an expression are balanced.
    Uses a stack — O(n) time, O(n) space.

    Examples:
      "{[()]}"    → True
      "([)]"      → False (wrong closing order)
      "((("       → False (unmatched open)
    """
    stack = Stack[str]()
    matching = {')': '(', '}': '{', ']': '['}

    for char in expression:
        if char in '({[':
            stack.push(char)
        elif char in ')}]':
            if stack.is_empty() or stack.pop() != matching[char]:
                return False

    return stack.is_empty()   # True if all openers were matched


def reverse_string(s: str) -> str:
    """Reverse a string using a stack. O(n) time and space."""
    stack = Stack[str]()
    for char in s:
        stack.push(char)

    result = []
    while not stack.is_empty():
        result.append(stack.pop())

    return ''.join(result)


def evaluate_postfix(expression: str) -> float:
    """
    Evaluate a postfix (Reverse Polish Notation) expression.
    Example: "3 4 + 2 *" = (3 + 4) * 2 = 14

    Algorithm: scan tokens left to right.
      - Number: push it
      - Operator: pop two operands, apply operator, push result
    """
    stack = Stack[float]()

    for token in expression.split():
        if token in ('+', '-', '*', '/'):
            b = stack.pop()   # right operand
            a = stack.pop()   # left operand
            if token == '+': stack.push(a + b)
            elif token == '-': stack.push(a - b)
            elif token == '*': stack.push(a * b)
            elif token == '/': stack.push(a / b)
        else:
            stack.push(float(token))

    return stack.pop()


def bfs_path(graph: dict[str, list[str]], start: str, goal: str) -> Optional[list[str]]:
    """
    Breadth-First Search using a queue.
    Finds the SHORTEST PATH from start to goal in an unweighted graph.
    Returns the path as a list, or None if no path exists.

    BFS explores all neighbors at distance 1, then distance 2, etc.
    The queue ensures we process nodes in order of discovery.
    """
    if start == goal:
        return [start]

    queue = Queue[list[str]]()   # each item in queue is the PATH to current node
    queue.enqueue([start])
    visited = {start}

    while not queue.is_empty():
        path = queue.dequeue()
        current = path[-1]

        for neighbor in graph.get(current, []):
            if neighbor not in visited:
                new_path = path + [neighbor]
                if neighbor == goal:
                    return new_path
                visited.add(neighbor)
                queue.enqueue(new_path)

    return None   # no path found


def simulate_task_queue(tasks: list[str], workers: int) -> None:
    """
    Simulate a task queue with multiple workers.
    Workers are available if idle; tasks wait in queue if all workers busy.
    """
    print(f"\nTask Queue simulation ({workers} workers):")
    task_queue = Queue[str]()
    for task in tasks:
        task_queue.enqueue(task)

    available_workers = workers
    completed = []

    while not task_queue.is_empty():
        if available_workers > 0:
            task = task_queue.dequeue()
            print(f"  Worker assigned: {task}")
            available_workers -= 1
            completed.append(task)
        else:
            print(f"  All {workers} workers busy — task waiting: {task_queue.front()}")
            # In reality: workers finish and become available again
            available_workers = workers  # simulate workers finishing

    print(f"  Completed: {completed}")


# =============================================================================
# MAIN
# =============================================================================

if __name__ == "__main__":
    # Stack demos
    print("=== Stack ===")
    s = Stack[int]()
    for v in [1, 2, 3, 4, 5]:
        s.push(v)
    print(f"Stack: {s}")
    print(f"Pop: {s.pop()}")
    print(f"Peek: {s.peek()}")
    print(f"Size: {s.size()}")
    print()

    # Queue demos
    print("=== Queue ===")
    q = Queue[str]()
    for word in ["first", "second", "third", "fourth"]:
        q.enqueue(word)
    print(f"Queue: {q}")
    print(f"Dequeue: {q.dequeue()}")
    print(f"Front: {q.front()}")
    print(f"Size: {q.size()}")
    print()

    # Bracket matching
    print("=== Bracket Matching ===")
    tests = ["{[()]}", "([)]", "(()", "{}", ""]
    for expr in tests:
        result = check_brackets(expr)
        print(f"  '{expr}' → {'valid' if result else 'invalid'}")
    print()

    # Reverse string
    print("=== Reverse String ===")
    print(f"  reverse('Hello') = '{reverse_string('Hello')}'")
    print()

    # Postfix evaluation
    print("=== Postfix (RPN) Evaluation ===")
    expressions = [
        ("3 4 +", 7),
        ("3 4 + 2 *", 14),
        ("5 1 2 + 4 * + 3 -", 14)  # 5 + (1+2)*4 - 3
    ]
    for expr, expected in expressions:
        result = evaluate_postfix(expr)
        print(f"  '{expr}' = {result} (expected {expected})")
    print()

    # BFS
    print("=== BFS Shortest Path ===")
    graph = {
        "A": ["B", "C"],
        "B": ["A", "D", "E"],
        "C": ["A", "F"],
        "D": ["B"],
        "E": ["B", "F"],
        "F": ["C", "E"]
    }
    for start, goal in [("A", "F"), ("A", "D"), ("D", "F")]:
        path = bfs_path(graph, start, goal)
        print(f"  {start} → {goal}: {' → '.join(path) if path else 'No path'}")
    print()

    # Task queue simulation
    simulate_task_queue(["Task-A", "Task-B", "Task-C", "Task-D", "Task-E"], workers=2)

# =============================================================================
# Exercise:
# 1. Implement a MinStack: a stack with an additional min() method that
#    returns the minimum element in O(1). Use a second "auxiliary" stack
#    that tracks the minimum at each level.
#
# 2. Implement a Queue using two Stacks. This is a classic interview problem.
#    Hint: use one stack for enqueue, one for dequeue. When dequeue stack
#    is empty, move all elements from enqueue stack.
#    What is the amortized complexity?
#
# 3. Write an is_palindrome(s) function using a deque: push all characters
#    in, then compare front and back, working toward the middle.
#
# 4. Implement DFS (Depth-First Search) using a stack explicitly (not
#    recursion). Compare it to BFS (which uses a queue). What's the
#    difference in the paths they find?
# =============================================================================
