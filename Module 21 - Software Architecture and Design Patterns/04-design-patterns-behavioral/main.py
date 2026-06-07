# =====================================================
# BEHAVIORAL DESIGN PATTERNS
# =====================================================
# Behavioral patterns define how objects communicate and
# collaborate. They are about algorithms and the assignment
# of responsibilities between objects.
# =====================================================

# =====================================================
# OBSERVER — notify multiple objects of state changes
# =====================================================
# Use case: Discord event system, UI state updates,
# event-driven architecture, pub/sub messaging.
#
# The pattern:
#   - Subject (EventEmitter): maintains a list of listeners
#   - Observers (listeners): get notified when events happen
#   - Loose coupling: the subject doesn't know who's listening
from typing import Callable, Any
from collections import defaultdict


class EventEmitter:
    """A simple pub/sub event system.
    This is essentially how Discord's gateway client works internally —
    you register handlers for event types, and the gateway dispatches
    events to all registered handlers."""

    def __init__(self):
        # Use defaultdict so we never need to check if the key exists
        self._listeners: dict[str, list[Callable]] = defaultdict(list)

    def on(self, event: str, callback: Callable) -> None:
        """Register a listener for an event."""
        self._listeners[event].append(callback)
        return self  # allow chaining: emitter.on("x", cb).on("y", cb2)

    def off(self, event: str, callback: Callable) -> None:
        """Remove a specific listener."""
        if event in self._listeners:
            try:
                self._listeners[event].remove(callback)
            except ValueError:
                pass  # listener wasn't registered — ignore

    def once(self, event: str, callback: Callable) -> None:
        """Register a listener that fires exactly once, then removes itself."""
        def wrapper(*args, **kwargs):
            callback(*args, **kwargs)
            self.off(event, wrapper)  # auto-remove after first fire
        self.on(event, wrapper)

    def emit(self, event: str, *args: Any, **kwargs: Any) -> None:
        """Notify all registered listeners for the event."""
        for callback in list(self._listeners[event]):  # copy to allow mutation during iteration
            callback(*args, **kwargs)

    def listener_count(self, event: str) -> int:
        return len(self._listeners[event])


# Discord-like usage
gateway = EventEmitter()

# Register multiple listeners for the same event
gateway.on("MESSAGE_CREATE", lambda msg: print(f"  Logger: {msg['author']}: {msg['content']}"))
gateway.on("MESSAGE_CREATE", lambda msg: print(f"  Search indexer: indexing message {msg['id']}"))
gateway.on("MESSAGE_CREATE", lambda msg: print(f"  Notification svc: checking mentions"))

gateway.on("GUILD_MEMBER_JOIN", lambda m: print(f"  Welcome {m['username']} to the server!"))
gateway.on("GUILD_MEMBER_JOIN", lambda m: print(f"  Assigning default role to {m['username']}"))

print("=== OBSERVER ===")
# One emit — all listeners fire independently
gateway.emit("MESSAGE_CREATE", {"id": "msg-1", "content": "Hello!", "author": "alice"})
print()
gateway.emit("GUILD_MEMBER_JOIN", {"username": "bob", "user_id": "user-2"})

# The 'once' listener:
gateway.once("READY", lambda: print("  Bot is ready! (fires once only)"))
gateway.emit("READY")      # fires
gateway.emit("READY")      # does NOT fire — listener removed after first call
print(f"  READY listeners after two emits: {gateway.listener_count('READY')}")


# =====================================================
# STRATEGY — swap algorithms at runtime
# =====================================================
# Use case: sorting algorithms, payment methods, compression
# algorithms, routing algorithms, authentication strategies.
#
# The pattern:
#   - Context: uses a strategy, doesn't implement the algorithm
#   - Strategy interface: defines the algorithm's contract
#   - Concrete strategies: different implementations
from abc import ABC, abstractmethod


class SortStrategy(ABC):
    @abstractmethod
    def sort(self, data: list) -> list: ...

    def __repr__(self) -> str:
        return self.__class__.__name__


class BubbleSort(SortStrategy):
    """O(n²) — simple, no extra memory, only for learning/small arrays."""

    def sort(self, data: list) -> list:
        arr = data.copy()
        n = len(arr)
        for i in range(n):
            for j in range(n - i - 1):
                if arr[j] > arr[j + 1]:
                    arr[j], arr[j + 1] = arr[j + 1], arr[j]
        return arr


class QuickSort(SortStrategy):
    """O(n log n) average — fast in practice, recursive."""

    def sort(self, data: list) -> list:
        if len(data) <= 1:
            return data
        pivot = data[len(data) // 2]
        left  = [x for x in data if x < pivot]
        mid   = [x for x in data if x == pivot]
        right = [x for x in data if x > pivot]
        return self.sort(left) + mid + self.sort(right)


class MergeSort(SortStrategy):
    """O(n log n) always — stable sort, good for large data."""

    def sort(self, data: list) -> list:
        if len(data) <= 1:
            return data
        mid   = len(data) // 2
        left  = self.sort(data[:mid])
        right = self.sort(data[mid:])
        return self._merge(left, right)

    def _merge(self, left: list, right: list) -> list:
        result, i, j = [], 0, 0
        while i < len(left) and j < len(right):
            if left[i] <= right[j]:
                result.append(left[i]); i += 1
            else:
                result.append(right[j]); j += 1
        return result + left[i:] + right[j:]


class Sorter:
    """Context — uses a strategy but doesn't care which one."""

    def __init__(self, strategy: SortStrategy):
        self._strategy = strategy

    def sort(self, data: list) -> list:
        return self._strategy.sort(data)

    def set_strategy(self, strategy: SortStrategy) -> None:
        """Swap strategy at runtime — no other code changes needed."""
        print(f"  Switching to {strategy}")
        self._strategy = strategy


print("\n=== STRATEGY ===")
data = [64, 34, 25, 12, 22, 11, 90]
sorter = Sorter(BubbleSort())
print(f"  BubbleSort: {sorter.sort(data)}")

sorter.set_strategy(QuickSort())
print(f"  QuickSort:  {sorter.sort(data)}")

sorter.set_strategy(MergeSort())
print(f"  MergeSort:  {sorter.sort(data)}")

# Real-world strategy: choose based on input size
def choose_sort_strategy(data_size: int) -> SortStrategy:
    """Pick the best algorithm for the input size."""
    if data_size < 10:
        return BubbleSort()   # simplest for tiny arrays
    elif data_size < 1000:
        return QuickSort()    # fast for medium arrays
    else:
        return MergeSort()    # guaranteed O(n log n) for large arrays


# =====================================================
# COMMAND — encapsulate operations as objects
# =====================================================
# Use case: undo/redo (text editors, Photoshop), macro recording,
# job queues, transactional systems.
#
# The pattern:
#   - Command interface: execute() and undo()
#   - Concrete commands: encapsulate a specific action + its inverse
#   - Invoker (TextEditor): stores history, calls execute/undo
#   - Receiver (the editor state): the object being modified
from collections import deque


class Command(ABC):
    @abstractmethod
    def execute(self) -> None: ...

    @abstractmethod
    def undo(self) -> None: ...

    @abstractmethod
    def describe(self) -> str: ...


class TextEditor:
    """The Invoker — maintains a history of commands."""

    def __init__(self):
        self.text: str = ""
        self._history: deque[Command] = deque(maxlen=50)  # limit history size

    def execute(self, cmd: Command) -> None:
        cmd.execute()
        self._history.append(cmd)
        print(f"  Execute: {cmd.describe()!r} → text={self.text!r}")

    def undo(self) -> None:
        if self._history:
            cmd = self._history.pop()
            cmd.undo()
            print(f"  Undo:    {cmd.describe()!r} → text={self.text!r}")
        else:
            print("  Nothing to undo")


class InsertCommand(Command):
    """Inserts text at a given position."""

    def __init__(self, editor: TextEditor, text: str, position: int):
        self._editor = editor
        self._text = text
        self._position = position

    def execute(self) -> None:
        t = self._editor.text
        self._editor.text = t[:self._position] + self._text + t[self._position:]

    def undo(self) -> None:
        t = self._editor.text
        end = self._position + len(self._text)
        self._editor.text = t[:self._position] + t[end:]

    def describe(self) -> str:
        return f"Insert {self._text!r} at {self._position}"


class DeleteCommand(Command):
    """Deletes characters from position to position+length."""

    def __init__(self, editor: TextEditor, position: int, length: int):
        self._editor = editor
        self._position = position
        self._length = length
        self._deleted: str = ""  # saved for undo

    def execute(self) -> None:
        t = self._editor.text
        self._deleted = t[self._position:self._position + self._length]
        self._editor.text = t[:self._position] + t[self._position + self._length:]

    def undo(self) -> None:
        t = self._editor.text
        self._editor.text = t[:self._position] + self._deleted + t[self._position:]

    def describe(self) -> str:
        return f"Delete {self._length} chars at {self._position}"


class ReplaceCommand(Command):
    """Replace all occurrences of a string (macro recording use case)."""

    def __init__(self, editor: TextEditor, old: str, new: str):
        self._editor = editor
        self._old = old
        self._new = new
        self._original: str = ""

    def execute(self) -> None:
        self._original = self._editor.text
        self._editor.text = self._editor.text.replace(self._old, self._new)

    def undo(self) -> None:
        self._editor.text = self._original  # restore saved state

    def describe(self) -> str:
        return f"Replace {self._old!r} with {self._new!r}"


print("\n=== COMMAND (undo/redo) ===")
editor = TextEditor()
editor.execute(InsertCommand(editor, "Hello", 0))
editor.execute(InsertCommand(editor, " World", 5))
editor.execute(ReplaceCommand(editor, "World", "Python"))
editor.execute(DeleteCommand(editor, 0, 6))
print()
editor.undo()
editor.undo()
editor.undo()


# =====================================================
# CHAIN OF RESPONSIBILITY
# =====================================================
# Bonus pattern: pass a request along a chain of handlers.
# Each handler decides whether to handle it or pass it on.
# Use case: middleware pipelines, HTTP request handling, event propagation.

class Request:
    def __init__(self, content: str, user_role: str):
        self.content = content
        self.user_role = user_role
        self.approved = False


class Handler(ABC):
    def __init__(self):
        self._next: "Handler | None" = None

    def set_next(self, handler: "Handler") -> "Handler":
        self._next = handler
        return handler  # allow chaining: a.set_next(b).set_next(c)

    @abstractmethod
    def handle(self, request: Request) -> str | None: ...

    def _pass_to_next(self, request: Request) -> str | None:
        if self._next:
            return self._next.handle(request)
        return None


class AuthHandler(Handler):
    def handle(self, request: Request) -> str | None:
        if request.user_role == "banned":
            return "REJECTED: user is banned"
        return self._pass_to_next(request)


class RateLimitHandler(Handler):
    def handle(self, request: Request) -> str | None:
        if len(request.content) > 2000:
            return "REJECTED: message too long"
        return self._pass_to_next(request)


class ContentFilterHandler(Handler):
    BLOCKED_WORDS = {"spam", "scam", "phishing"}

    def handle(self, request: Request) -> str | None:
        words = set(request.content.lower().split())
        if words & self.BLOCKED_WORDS:
            return "REJECTED: content policy violation"
        return self._pass_to_next(request)


class AcceptHandler(Handler):
    def handle(self, request: Request) -> str | None:
        request.approved = True
        return "ACCEPTED"


print("\n=== CHAIN OF RESPONSIBILITY ===")
# Build the chain
auth    = AuthHandler()
rate    = RateLimitHandler()
content = ContentFilterHandler()
accept  = AcceptHandler()
auth.set_next(rate).set_next(content).set_next(accept)

requests = [
    Request("Hello everyone!", "member"),
    Request("Buy spam now!", "member"),
    Request("X" * 2001, "member"),
    Request("Normal message", "banned"),
]

for req in requests:
    result = auth.handle(req)
    print(f"  {req.content[:30]!r:35} ({req.user_role:6}) → {result}")


# =====================================================
# Exercise:
# =====================================================
# 1. Add a "TYPING_START" event to the EventEmitter example.
#    Register two handlers: one that prints the typing indicator,
#    and one that auto-removes itself after firing 3 times
#    (use a counter in a closure).
#
# 2. Add a TimSort strategy (Python's built-in sort algorithm).
#    Have it call Python's built-in sorted() internally.
#    Update choose_sort_strategy() to use TimSort for n >= 1000.
#
# 3. Add a MacroCommand that batches multiple Commands into one
#    execute/undo pair. It should execute them in order and
#    undo them in reverse order.
#
# 4. Add a LoggingHandler to the Chain of Responsibility that sits
#    before AcceptHandler and logs every request that reaches it.
#    It should always pass to the next handler (it doesn't reject).
