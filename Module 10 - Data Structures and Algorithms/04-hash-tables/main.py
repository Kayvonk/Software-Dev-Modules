"""
Lesson 04: Hash Tables
Module 10 — Data Structures and Algorithms

A hash table maps KEYS to VALUES with O(1) average-case operations.

HOW IT WORKS:
  1. Hash function: compute an integer from the key
  2. Mod: index = hash(key) % table_size → maps to a bucket
  3. Store the key-value pair at that bucket
  4. Collision handling: what to do when two keys map to the same bucket

COLLISION STRATEGIES:
  - Chaining: each bucket holds a list of (key, value) pairs
  - Open addressing: if bucket is full, probe for the next empty slot

MENTAL MODEL: Imagine a hotel with 100 rooms.
  The hash function is the room assignment algorithm.
  "Alice" might always get room 42, "Bob" always gets room 17.
  If two guests get assigned the same room (collision),
  the hotel either puts them both in that room (chaining)
  or finds the next available room (open addressing).

LOAD FACTOR: size / capacity
  When load factor exceeds ~0.75, resize and rehash everything.
  Python dicts resize at ~2/3; C++ unordered_map at 1.0 by default.
"""

from __future__ import annotations
from typing import TypeVar, Generic, Optional, Iterator

K = TypeVar('K')
V = TypeVar('V')


# =============================================================================
# HASH TABLE WITH CHAINING (from scratch)
# =============================================================================

class HashMap(Generic[K, V]):
    """
    Hash table using SEPARATE CHAINING for collision resolution.

    Each bucket holds a list of (key, value) pairs.
    Average case: O(1) get/set/delete
    Worst case: O(n) when all keys collide (bad hash function)
    Space: O(n) where n is the number of entries

    Automatically resizes when load factor exceeds 0.75.
    """
    INITIAL_CAPACITY = 8
    LOAD_FACTOR_THRESHOLD = 0.75

    def __init__(self) -> None:
        self._capacity: int = self.INITIAL_CAPACITY
        self._size: int = 0
        # Each bucket is a list of [key, value] pairs (chaining)
        self._buckets: list[list[list]] = [[] for _ in range(self._capacity)]

    def _hash(self, key: K) -> int:
        """Map a key to a bucket index."""
        return hash(key) % self._capacity

    def _resize(self) -> None:
        """Double capacity and rehash all entries."""
        old_buckets = self._buckets
        self._capacity *= 2
        self._size = 0
        self._buckets = [[] for _ in range(self._capacity)]

        # Re-insert all old entries into the new table
        for bucket in old_buckets:
            for key, value in bucket:
                self.set(key, value)   # rehash

    def set(self, key: K, value: V) -> None:
        """Insert or update key→value. O(1) average."""
        if self._size / self._capacity > self.LOAD_FACTOR_THRESHOLD:
            self._resize()

        idx = self._hash(key)
        bucket = self._buckets[idx]

        # Check if key already exists in this bucket (update)
        for pair in bucket:
            if pair[0] == key:
                pair[1] = value   # update
                return

        # Key not found — add new pair
        bucket.append([key, value])
        self._size += 1

    def get(self, key: K) -> V:
        """Return value for key. Raises KeyError if not found. O(1) average."""
        idx = self._hash(key)
        for k, v in self._buckets[idx]:
            if k == key:
                return v
        raise KeyError(key)

    def get_or_default(self, key: K, default: V) -> V:
        try:
            return self.get(key)
        except KeyError:
            return default

    def delete(self, key: K) -> bool:
        """Remove key. Returns True if found, False otherwise. O(1) average."""
        idx = self._hash(key)
        bucket = self._buckets[idx]
        for i, (k, v) in enumerate(bucket):
            if k == key:
                bucket.pop(i)
                self._size -= 1
                return True
        return False

    def contains(self, key: K) -> bool:
        try:
            self.get(key)
            return True
        except KeyError:
            return False

    def __len__(self) -> int:
        return self._size

    def __setitem__(self, key: K, value: V) -> None:
        self.set(key, value)

    def __getitem__(self, key: K) -> V:
        return self.get(key)

    def __contains__(self, key: K) -> bool:
        return self.contains(key)

    def __iter__(self) -> Iterator[K]:
        for bucket in self._buckets:
            for key, value in bucket:
                yield key

    def items(self) -> Iterator[tuple[K, V]]:
        for bucket in self._buckets:
            for key, value in bucket:
                yield key, value

    def load_factor(self) -> float:
        return self._size / self._capacity

    def __repr__(self) -> str:
        pairs = ', '.join(f'{k!r}: {v!r}' for k, v in self.items())
        return f"HashMap({{{pairs}}})"


# =============================================================================
# PRACTICAL HASH TABLE PATTERNS
# =============================================================================

def word_frequency(text: str) -> dict[str, int]:
    """Count word frequencies. Classic hash table use case. O(n)."""
    freq: dict[str, int] = {}
    for word in text.lower().split():
        word = word.strip('.,!?;:"\'')
        freq[word] = freq.get(word, 0) + 1
    return freq


def two_sum(nums: list[int], target: int) -> Optional[tuple[int, int]]:
    """
    Find indices i, j such that nums[i] + nums[j] == target.
    Naive O(n²): check all pairs.
    Hash table O(n): for each num, check if (target - num) is in the table.
    """
    seen: dict[int, int] = {}   # value → index
    for i, num in enumerate(nums):
        complement = target - num
        if complement in seen:
            return (seen[complement], i)
        seen[num] = i
    return None


def group_anagrams(words: list[str]) -> list[list[str]]:
    """
    Group words that are anagrams of each other.
    Key insight: anagrams have the same sorted letters.
    O(n * k log k) where k is max word length.
    """
    groups: dict[str, list[str]] = {}
    for word in words:
        key = ''.join(sorted(word))   # "eat" → "aet", "tea" → "aet"
        if key not in groups:
            groups[key] = []
        groups[key].append(word)
    return list(groups.values())


def first_non_repeating(s: str) -> Optional[str]:
    """
    Find the first character that appears only once.
    O(n) with a hash map to count frequencies.
    """
    freq: dict[str, int] = {}
    for c in s:
        freq[c] = freq.get(c, 0) + 1

    for c in s:   # second pass: find first with count 1
        if freq[c] == 1:
            return c
    return None


def is_isomorphic(s: str, t: str) -> bool:
    """
    Check if strings s and t are isomorphic (same structure).
    "egg" and "add" → True (e→a, g→d)
    "foo" and "bar" → False (o maps to both a and r)
    """
    if len(s) != len(t):
        return False

    s_to_t: dict[str, str] = {}
    t_to_s: dict[str, str] = {}

    for cs, ct in zip(s, t):
        if cs in s_to_t and s_to_t[cs] != ct:
            return False
        if ct in t_to_s and t_to_s[ct] != cs:
            return False
        s_to_t[cs] = ct
        t_to_s[ct] = cs

    return True


def lru_cache_demo() -> None:
    """
    LRU (Least Recently Used) Cache — classic hash + doubly linked list.
    In Python, collections.OrderedDict provides this efficiently.
    """
    from collections import OrderedDict

    class LRUCache:
        def __init__(self, capacity: int) -> None:
            self.cache: OrderedDict[int, int] = OrderedDict()
            self.capacity = capacity

        def get(self, key: int) -> int:
            if key not in self.cache:
                return -1
            self.cache.move_to_end(key)   # mark as recently used
            return self.cache[key]

        def put(self, key: int, value: int) -> None:
            if key in self.cache:
                self.cache.move_to_end(key)
            self.cache[key] = value
            if len(self.cache) > self.capacity:
                self.cache.popitem(last=False)  # evict least recently used

    print("=== LRU Cache ===")
    lru = LRUCache(3)
    for k, v in [(1, 100), (2, 200), (3, 300)]:
        lru.put(k, v)
    print(f"get(1) = {lru.get(1)}")  # 100, moves 1 to end
    lru.put(4, 400)                  # evicts 2 (least recently used)
    print(f"get(2) = {lru.get(2)}")  # -1, evicted
    print(f"get(3) = {lru.get(3)}")  # 300
    print(f"get(4) = {lru.get(4)}")  # 400


if __name__ == "__main__":
    # Custom HashMap
    print("=== Custom HashMap (chaining) ===")
    hm = HashMap[str, int]()
    hm["apple"] = 5
    hm["banana"] = 3
    hm["cherry"] = 8
    hm["apple"] = 10  # update
    print(f"apple: {hm['apple']}")
    print(f"banana: {hm['banana']}")
    print(f"contains 'cherry': {'cherry' in hm}")
    print(f"size: {len(hm)}")
    print(f"load factor: {hm.load_factor():.2f}")
    hm.delete("banana")
    print(f"after delete('banana'), contains: {'banana' in hm}")
    print()

    # Word frequency
    print("=== Word Frequency ===")
    text = "the quick brown fox jumps over the lazy dog the fox"
    freq = word_frequency(text)
    top3 = sorted(freq.items(), key=lambda x: x[1], reverse=True)[:3]
    print(f"Top 3 words: {top3}")
    print()

    # Two Sum
    print("=== Two Sum ===")
    nums = [2, 7, 11, 15]
    print(f"two_sum({nums}, 9) = {two_sum(nums, 9)}")   # (0, 1)
    print(f"two_sum({nums}, 26) = {two_sum(nums, 26)}")  # (2, 3)
    print()

    # Group Anagrams
    print("=== Group Anagrams ===")
    words = ["eat", "tea", "tan", "ate", "nat", "bat"]
    groups = group_anagrams(words)
    for g in groups:
        print(f"  {sorted(g)}")
    print()

    # First non-repeating
    print("=== First Non-Repeating Character ===")
    for s in ["aabbc", "abcabc", "aabb"]:
        print(f"  '{s}' → {first_non_repeating(s)!r}")
    print()

    # Isomorphic
    print("=== Isomorphic Strings ===")
    pairs = [("egg", "add"), ("foo", "bar"), ("paper", "title")]
    for s, t in pairs:
        print(f"  '{s}' ↔ '{t}': {is_isomorphic(s, t)}")
    print()

    # LRU Cache
    lru_cache_demo()

# =============================================================================
# Exercise:
# 1. Implement open addressing (linear probing) instead of chaining.
#    Handle tombstone markers for deleted slots so probing works correctly.
#
# 2. Implement the "sliding window" maximum using a deque and hash map:
#    Given a list of numbers and window size k, find the maximum in each
#    window of size k in O(n) time.
#
# 3. Find all pairs in a list that sum to a target (not just the first).
#    Return all unique pairs. Use a set to avoid duplicates.
#
# 4. Implement a simple in-memory cache with TTL (time-to-live):
#    put(key, value, ttl_seconds) and get(key) → returns value or None if expired.
# =============================================================================
