/*
 * Lesson 05: Trees and Binary Search Trees (C++)
 * Module 10 — Data Structures and Algorithms
 */

#include <iostream>
#include <queue>
#include <vector>
#include <algorithm>
#include <optional>
#include <climits>
using namespace std;

struct BSTNode {
    int      value;
    BSTNode *left;
    BSTNode *right;

    BSTNode(int v) : value(v), left(nullptr), right(nullptr) {}
};

class BST {
    BSTNode *m_root;
    int      m_size;

    BSTNode *insert(BSTNode *node, int val) {
        if (!node) { m_size++; return new BSTNode(val); }
        if (val < node->value) node->left  = insert(node->left,  val);
        else if (val > node->value) node->right = insert(node->right, val);
        return node;
    }

    bool search(BSTNode *node, int val) const {
        if (!node) return false;
        if (val == node->value) return true;
        return val < node->value ? search(node->left, val) : search(node->right, val);
    }

    BSTNode *min_node(BSTNode *node) const {
        while (node->left) node = node->left;
        return node;
    }

    BSTNode *delete_node(BSTNode *node, int val) {
        if (!node) return nullptr;
        if (val < node->value) {
            node->left = delete_node(node->left, val);
        } else if (val > node->value) {
            node->right = delete_node(node->right, val);
        } else {
            if (!node->left) { auto r = node->right; delete node; m_size--; return r; }
            if (!node->right){ auto l = node->left;  delete node; m_size--; return l; }
            BSTNode *succ = min_node(node->right);
            node->value = succ->value;
            node->right = delete_node(node->right, succ->value);
        }
        return node;
    }

    void inorder(BSTNode *node, vector<int> &result) const {
        if (!node) return;
        inorder(node->left, result);
        result.push_back(node->value);
        inorder(node->right, result);
    }

    void destroy(BSTNode *node) {
        if (!node) return;
        destroy(node->left);
        destroy(node->right);
        delete node;
    }

    int height(BSTNode *node) const {
        if (!node) return -1;
        return 1 + max(height(node->left), height(node->right));
    }

    bool is_valid(BSTNode *node, long lo, long hi) const {
        if (!node) return true;
        if (node->value <= lo || node->value >= hi) return false;
        return is_valid(node->left, lo, node->value) &&
               is_valid(node->right, node->value, hi);
    }

public:
    BST() : m_root(nullptr), m_size(0) {}
    ~BST() { destroy(m_root); }

    void insert(int val) { m_root = insert(m_root, val); }
    bool search(int val) const { return search(m_root, val); }
    void remove(int val) { m_root = delete_node(m_root, val); }

    optional<int> min_value() const {
        if (!m_root) return nullopt;
        return min_node(m_root)->value;
    }

    optional<int> max_value() const {
        if (!m_root) return nullopt;
        BSTNode *node = m_root;
        while (node->right) node = node->right;
        return node->value;
    }

    vector<int> inorder() const {
        vector<int> result;
        inorder(m_root, result);
        return result;
    }

    vector<vector<int>> level_order() const {
        vector<vector<int>> result;
        if (!m_root) return result;
        queue<BSTNode*> q;
        q.push(m_root);
        while (!q.empty()) {
            int level_size = q.size();
            vector<int> level;
            for (int i = 0; i < level_size; i++) {
                auto node = q.front(); q.pop();
                level.push_back(node->value);
                if (node->left)  q.push(node->left);
                if (node->right) q.push(node->right);
            }
            result.push_back(level);
        }
        return result;
    }

    int  height()      const { return height(m_root); }
    bool is_valid_bst() const { return is_valid(m_root, LONG_MIN, LONG_MAX); }
    int  size()        const { return m_size; }
};

int main()
{
    cout << "=== BST Demo ===\n";

    BST bst;
    for (int v : {50, 30, 70, 20, 40, 60, 80, 10, 25, 35, 45}) {
        bst.insert(v);
    }

    cout << "Size:   " << bst.size() << '\n';
    cout << "Height: " << bst.height() << '\n';
    cout << "Min:    " << *bst.min_value() << ", Max: " << *bst.max_value() << '\n';
    cout << "Valid BST: " << boolalpha << bst.is_valid_bst() << '\n';

    auto sorted = bst.inorder();
    cout << "In-order (sorted): ";
    for (int v : sorted) cout << v << ' ';
    cout << '\n';

    cout << "Level-order:\n";
    for (const auto &level : bst.level_order()) {
        cout << "  ";
        for (int v : level) cout << v << ' ';
        cout << '\n';
    }

    cout << "\nSearch 40: " << bst.search(40) << '\n';
    cout << "Search 99: " << bst.search(99) << '\n';

    bst.remove(50);   /* two children */
    cout << "After remove(50): ";
    for (int v : bst.inorder()) cout << v << ' ';
    cout << '\n';
    cout << "Still valid BST: " << bst.is_valid_bst() << '\n';

    return 0;
}

/*
 * Exercise:
 * 1. Implement kth_smallest(BST&, int k) using in-order traversal.
 *
 * 2. Implement range_sum(BST&, int lo, int hi) that sums all values
 *    in the range [lo, hi] without visiting irrelevant subtrees.
 *
 * 3. Write a function to build a BALANCED BST from a sorted array
 *    (use the middle element as root recursively).
 *    Why is this O(n) and produces a balanced tree?
 */
