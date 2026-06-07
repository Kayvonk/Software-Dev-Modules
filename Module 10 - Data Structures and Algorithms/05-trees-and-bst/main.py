"""
Lesson 05: Trees and Binary Search Trees
Module 10 — Data Structures and Algorithms

TREE — a hierarchical data structure
  - Root: the top node (no parent)
  - Nodes: each node has a value and 0 or more children
  - Leaves: nodes with no children
  - Height: longest path from root to a leaf
  - Binary Tree: each node has AT MOST 2 children (left and right)

BINARY SEARCH TREE (BST) — a binary tree with the BST property:
  For every node N:
    ALL values in the LEFT subtree < N.value
    ALL values in the RIGHT subtree > N.value

  This makes search O(log n) for BALANCED trees.
  In the worst case (sorted input → degenerate/linear tree): O(n).

MENTAL MODEL: Think of a BST as a decision tree.
  "Is the value less than 50?" → go left.
  "Is it less than 25?" → go left again.
  At each node, you eliminate half the remaining possibilities.
  Just like binary search on a sorted array — but in a tree structure.

TREE TRAVERSALS:
  In-order   (left, root, right) → produces SORTED output for BST
  Pre-order  (root, left, right) → useful for copying/serializing the tree
  Post-order (left, right, root) → useful for deleting the tree
  Level-order (BFS)              → useful for printing level by level
"""

from __future__ import annotations
from typing import Optional, Iterator, TypeVar
from collections import deque

T = TypeVar('T')


# =============================================================================
# BST NODE
# =============================================================================

class BSTNode:
    def __init__(self, value: int) -> None:
        self.value: int = value
        self.left:  Optional[BSTNode] = None
        self.right: Optional[BSTNode] = None


# =============================================================================
# BINARY SEARCH TREE
# =============================================================================

class BST:
    """
    Binary Search Tree.

    BST property: left.value < node.value < right.value

    Operations:
      insert:  O(log n) average, O(n) worst case (unbalanced)
      search:  O(log n) average, O(n) worst case
      delete:  O(log n) average, O(n) worst case
      min/max: O(log n) average

    "Balanced" BST: height = O(log n). Self-balancing trees (AVL, Red-Black)
    guarantee O(log n) worst case.
    """
    def __init__(self) -> None:
        self.root: Optional[BSTNode] = None
        self._size: int = 0

    # -------------------------------------------------------------------------
    # INSERT
    # -------------------------------------------------------------------------
    def insert(self, value: int) -> None:
        """Insert a value into the BST. O(log n) average."""
        self.root = self._insert(self.root, value)

    def _insert(self, node: Optional[BSTNode], value: int) -> BSTNode:
        """Recursive insert: find the right spot and create a node."""
        if node is None:
            self._size += 1
            return BSTNode(value)   # base case: empty spot found

        if value < node.value:
            node.left  = self._insert(node.left,  value)
        elif value > node.value:
            node.right = self._insert(node.right, value)
        # Equal: duplicates are ignored (or could go left/right by convention)

        return node

    # -------------------------------------------------------------------------
    # SEARCH
    # -------------------------------------------------------------------------
    def search(self, value: int) -> bool:
        """Check if value exists in the BST. O(log n) average."""
        return self._search(self.root, value)

    def _search(self, node: Optional[BSTNode], value: int) -> bool:
        if node is None:
            return False
        if value == node.value:
            return True
        if value < node.value:
            return self._search(node.left, value)
        return self._search(node.right, value)

    # -------------------------------------------------------------------------
    # MIN AND MAX
    # -------------------------------------------------------------------------
    def min_value(self) -> Optional[int]:
        """Minimum is the leftmost node."""
        if self.root is None:
            return None
        node = self.root
        while node.left:
            node = node.left
        return node.value

    def max_value(self) -> Optional[int]:
        """Maximum is the rightmost node."""
        if self.root is None:
            return None
        node = self.root
        while node.right:
            node = node.right
        return node.value

    # -------------------------------------------------------------------------
    # DELETE
    # -------------------------------------------------------------------------
    def delete(self, value: int) -> None:
        """Remove a value from the BST. O(log n) average."""
        self.root = self._delete(self.root, value)

    def _delete(self, node: Optional[BSTNode], value: int) -> Optional[BSTNode]:
        if node is None:
            return None

        if value < node.value:
            node.left = self._delete(node.left, value)
        elif value > node.value:
            node.right = self._delete(node.right, value)
        else:
            # Found the node to delete — three cases:
            # Case 1: No children (leaf) — just remove it
            if node.left is None and node.right is None:
                self._size -= 1
                return None

            # Case 2: One child — replace node with its child
            if node.left is None:
                self._size -= 1
                return node.right
            if node.right is None:
                self._size -= 1
                return node.left

            # Case 3: Two children — replace with in-order successor
            # (smallest value in right subtree)
            # Then delete that successor from the right subtree
            successor = node.right
            while successor.left:
                successor = successor.left
            node.value = successor.value              # copy successor's value
            node.right = self._delete(node.right, successor.value)  # delete successor

        return node

    # -------------------------------------------------------------------------
    # TRAVERSALS
    # -------------------------------------------------------------------------
    def inorder(self) -> list[int]:
        """In-order: left, root, right → returns SORTED sequence."""
        result: list[int] = []
        self._inorder(self.root, result)
        return result

    def _inorder(self, node: Optional[BSTNode], result: list[int]) -> None:
        if node:
            self._inorder(node.left, result)
            result.append(node.value)
            self._inorder(node.right, result)

    def preorder(self) -> list[int]:
        """Pre-order: root, left, right → good for serialization."""
        result: list[int] = []
        self._preorder(self.root, result)
        return result

    def _preorder(self, node: Optional[BSTNode], result: list[int]) -> None:
        if node:
            result.append(node.value)
            self._preorder(node.left, result)
            self._preorder(node.right, result)

    def postorder(self) -> list[int]:
        """Post-order: left, right, root → good for deletion."""
        result: list[int] = []
        self._postorder(self.root, result)
        return result

    def _postorder(self, node: Optional[BSTNode], result: list[int]) -> None:
        if node:
            self._postorder(node.left, result)
            self._postorder(node.right, result)
            result.append(node.value)

    def level_order(self) -> list[list[int]]:
        """BFS level-by-level traversal."""
        if not self.root:
            return []
        result: list[list[int]] = []
        queue: deque[BSTNode] = deque([self.root])
        while queue:
            level = []
            for _ in range(len(queue)):
                node = queue.popleft()
                level.append(node.value)
                if node.left:  queue.append(node.left)
                if node.right: queue.append(node.right)
            result.append(level)
        return result

    def height(self) -> int:
        """Height of the tree (longest path from root to leaf)."""
        return self._height(self.root)

    def _height(self, node: Optional[BSTNode]) -> int:
        if node is None:
            return -1   # empty tree has height -1 (or 0 by some definitions)
        return 1 + max(self._height(node.left), self._height(node.right))

    def is_valid_bst(self) -> bool:
        """Verify the BST property holds for the entire tree."""
        return self._is_valid(self.root, float('-inf'), float('inf'))

    def _is_valid(self, node: Optional[BSTNode], lo: float, hi: float) -> bool:
        if node is None:
            return True
        if not (lo < node.value < hi):
            return False
        return (self._is_valid(node.left,  lo, node.value) and
                self._is_valid(node.right, node.value, hi))

    def __len__(self) -> int:
        return self._size

    def print_tree(self) -> None:
        """Visual representation of the tree."""
        levels = self.level_order()
        for i, level in enumerate(levels):
            indent = " " * (2 ** (len(levels) - i - 1) - 1)
            gap = " " * (2 ** (len(levels) - i) - 1)
            print(indent + gap.join(str(v) for v in level))


# =============================================================================
# MAIN
# =============================================================================

if __name__ == "__main__":
    print("=== Binary Search Tree ===\n")

    bst = BST()
    values = [50, 30, 70, 20, 40, 60, 80, 10, 25, 35, 45]
    for v in values:
        bst.insert(v)

    print(f"Tree size: {len(bst)}")
    print(f"Height: {bst.height()}")
    print(f"Min: {bst.min_value()}, Max: {bst.max_value()}")
    print(f"Valid BST: {bst.is_valid_bst()}")
    print()

    print(f"In-order   (sorted): {bst.inorder()}")
    print(f"Pre-order:           {bst.preorder()}")
    print(f"Post-order:          {bst.postorder()}")
    print(f"Level-order:         {bst.level_order()}")
    print()

    print("Search:")
    print(f"  search(40): {bst.search(40)}")
    print(f"  search(99): {bst.search(99)}")
    print()

    print("Delete 20 (leaf), 30 (one child), 50 (two children):")
    bst.delete(20)
    print(f"  After delete(20): {bst.inorder()}")
    bst.delete(30)
    print(f"  After delete(30): {bst.inorder()}")
    bst.delete(50)
    print(f"  After delete(50): {bst.inorder()}")
    print(f"  Still valid BST: {bst.is_valid_bst()}")

# =============================================================================
# Exercise:
# 1. Implement kth_smallest(bst, k): return the kth smallest element
#    in the BST. In-order traversal gives sorted order — use it.
#
# 2. Implement lowest_common_ancestor(root, p, q): find the lowest (deepest)
#    node that has both p and q as descendants. Use BST properties:
#    if both p and q are less than root, LCA is in left subtree; etc.
#
# 3. Implement range_query(bst, lo, hi): return all values in [lo, hi].
#    Use in-order traversal but stop early when value > hi.
#
# 4. Research AVL trees and Red-Black trees. Why are they needed?
#    What's the worst-case height of an unbalanced BST vs. a balanced one?
#    What is Python's sortedcontainers.SortedList using internally?
# =============================================================================
