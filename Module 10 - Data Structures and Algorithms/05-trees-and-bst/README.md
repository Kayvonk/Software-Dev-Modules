# Trees and Binary Search Trees

## What You'll Learn
- Tree terminology: root, leaves, height, depth, subtrees
- Binary Search Tree (BST) property and why it enables O(log n) operations
- Insert, search, and delete in a BST
- Tree traversals: in-order, pre-order, post-order, level-order (BFS)
- Why unbalanced BSTs degrade to O(n) and what balanced BSTs do about it

## Explanation

A tree is a hierarchical structure with a root node at the top and children branching downward. Unlike linear structures (arrays, lists), trees model natural hierarchies: file systems, organization charts, HTML DOM, expression trees. A binary tree restricts each node to at most two children, called left and right. A Binary Search Tree (BST) adds the ordering constraint: all values in the left subtree are smaller than the node's value, and all values in the right subtree are larger.

This ordering constraint is what makes BSTs powerful. Searching for a value is like a sorted binary search: at each node, you compare your target to the current value and go left (smaller) or right (larger). Each step eliminates half the remaining search space — giving O(log n) search for a balanced tree. Insertion follows the same path as search, placing the new node where the search terminates. Deletion is trickier: a leaf node is simply removed; a node with one child is replaced by that child; a node with two children must be replaced by its in-order successor (the smallest value in its right subtree).

The critical weakness of a basic BST is that its height depends on insertion order. If you insert values in sorted order (1, 2, 3, 4, 5...), every node has only a right child — the tree degenerates into a linked list with O(n) search. Self-balancing BSTs (AVL trees, Red-Black trees) automatically restructure after insertions and deletions to maintain O(log n) height. Python's `sortedcontainers.SortedList` and C++'s `std::map`/`std::set` use Red-Black trees internally.

## Key Concepts

```python
# BST Node
class BSTNode:
    def __init__(self, value):
        self.value = value
        self.left = None   # smaller values
        self.right = None  # larger values

# Insert: navigate left or right, insert at empty spot
def insert(node, value):
    if node is None: return BSTNode(value)
    if value < node.value: node.left  = insert(node.left,  value)
    elif value > node.value: node.right = insert(node.right, value)
    return node

# Search: follow BST property to navigate
def search(node, value):
    if node is None: return False
    if value == node.value: return True
    return search(node.left if value < node.value else node.right, value)
```

```python
# Traversals
def inorder(node, result=[]):    # left, root, right → SORTED
    if node:
        inorder(node.left, result)
        result.append(node.value)
        inorder(node.right, result)

def preorder(node, result=[]):   # root, left, right → serialization
    if node:
        result.append(node.value)
        preorder(node.left, result)
        preorder(node.right, result)

# Level-order (BFS) — uses a queue
def level_order(root):
    if not root: return []
    q = deque([root])
    result = []
    while q:
        level = []
        for _ in range(len(q)):
            node = q.popleft()
            level.append(node.value)
            if node.left:  q.append(node.left)
            if node.right: q.append(node.right)
        result.append(level)
    return result
```

```
BST complexity:
             Balanced BST    Worst case (skewed)
Search:        O(log n)          O(n)
Insert:        O(log n)          O(n)
Delete:        O(log n)          O(n)
Min/Max:       O(log n)          O(n)
In-order:      O(n)              O(n)

Balancing guarantees worst case stays O(log n):
  AVL tree:       strictly balanced (height diff ≤ 1)
  Red-Black tree: approximately balanced (used by std::map, std::set)
```

## Common Mistakes

**Mistake 1: Forgetting that BST order depends on insertion order**
A BST built from `[5, 3, 7, 1, 4]` is balanced. A BST built from `[1, 2, 3, 4, 5]` is a linked list (all right children). If your data is sorted or nearly sorted, use a self-balancing BST or build from a sorted array using the median-as-root trick.

**Mistake 2: In-order traversal returns sorted output ONLY if BST property holds**
If you construct a binary tree without maintaining the BST property (perhaps via direct node manipulation), in-order traversal won't give sorted output. Always verify BST validity after complex operations.

**Mistake 3: Incorrect deletion of a two-child node**
When deleting a node with two children, you must find the in-order successor (smallest in right subtree), copy its value to the current node, and then delete the successor. Forgetting to delete the successor leaves a duplicate.

## Try It

1. Implement `kth_smallest(bst, k)` — return the kth smallest element using in-order traversal. The k=1 case should return the minimum. Make it O(h + k) where h is the height.

2. Implement `is_balanced(root)` that checks whether a binary tree is height-balanced (no subtree differs in height by more than 1). Use a helper that returns both the height and whether balanced.

3. Given a sorted array, write `build_balanced_bst(arr)` that creates a balanced BST in O(n) time by always using the middle element as the root.

## Summary

A Binary Search Tree orders nodes so that left < root < right at every level, enabling O(log n) search, insert, and delete for balanced trees. Tree traversals visit nodes in different orders: in-order gives sorted output, pre-order is useful for serialization, post-order for cleanup, and level-order for breadth-first processing. Unbalanced BSTs degrade to O(n) when data is inserted in sorted order. Self-balancing BSTs (AVL, Red-Black) maintain O(log n) worst-case bounds automatically — use `std::map`/`std::set` in C++ and `sortedcontainers` in Python when guaranteed O(log n) is needed.
