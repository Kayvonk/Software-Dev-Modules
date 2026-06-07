/*
 * Lesson 02: Arrays and Linked Lists (C++)
 * Module 10 — Data Structures and Algorithms
 *
 * In C++, we implement these from scratch to understand the mechanics.
 * The STL provides std::vector (dynamic array) and std::list (doubly-linked list).
 * Building them yourself teaches you WHY they have the performance characteristics they do.
 */

#include <iostream>
#include <memory>
#include <stdexcept>
#include <string>
#include <vector>
#include <list>
using namespace std;

/* =========================================================================
 * SINGLY-LINKED LIST — raw pointer version to see the mechanism
 * ========================================================================= */
template <typename T>
struct SNode {
    T        value;
    SNode<T> *next;

    SNode(T val) : value(val), next(nullptr) {}
};

template <typename T>
class SinglyLinkedList {
    SNode<T> *m_head;
    int       m_size;

public:
    SinglyLinkedList() : m_head(nullptr), m_size(0) {}

    ~SinglyLinkedList() {
        /* Must manually free all nodes — otherwise memory leak */
        SNode<T> *current = m_head;
        while (current != nullptr) {
            SNode<T> *next = current->next;
            delete current;
            current = next;
        }
    }

    /* O(1) — new node points to old head; head updated */
    void prepend(T value) {
        SNode<T> *new_node = new SNode<T>(value);
        new_node->next = m_head;
        m_head = new_node;
        m_size++;
    }

    /* O(n) — must traverse to find the tail */
    void append(T value) {
        SNode<T> *new_node = new SNode<T>(value);
        if (m_head == nullptr) {
            m_head = new_node;
        } else {
            SNode<T> *current = m_head;
            while (current->next != nullptr) current = current->next;
            current->next = new_node;
        }
        m_size++;
    }

    /* O(n) — find the node before target */
    bool remove(T value) {
        if (!m_head) return false;
        if (m_head->value == value) {
            SNode<T> *old_head = m_head;
            m_head = m_head->next;
            delete old_head;
            m_size--;
            return true;
        }
        SNode<T> *current = m_head;
        while (current->next != nullptr) {
            if (current->next->value == value) {
                SNode<T> *target = current->next;
                current->next = target->next;
                delete target;
                m_size--;
                return true;
            }
            current = current->next;
        }
        return false;
    }

    /* O(n) reverse in place — no extra memory */
    void reverse() {
        SNode<T> *prev    = nullptr;
        SNode<T> *current = m_head;
        while (current != nullptr) {
            SNode<T> *next = current->next;  /* save next */
            current->next  = prev;           /* reverse the pointer */
            prev    = current;               /* advance prev */
            current = next;                  /* advance current */
        }
        m_head = prev;   /* prev is now the last processed node = new head */
    }

    int  size()  const { return m_size; }
    bool empty() const { return m_head == nullptr; }

    void print() const {
        SNode<T> *current = m_head;
        while (current != nullptr) {
            cout << current->value;
            if (current->next) cout << " → ";
            current = current->next;
        }
        cout << " → nullptr\n";
    }

    /* Non-copyable (would need deep copy) */
    SinglyLinkedList(const SinglyLinkedList &) = delete;
    SinglyLinkedList &operator=(const SinglyLinkedList &) = delete;
};

/* =========================================================================
 * STL VECTOR — showing key characteristics
 * ========================================================================= */
void demo_vector() {
    cout << "=== std::vector (dynamic array) ===\n";
    vector<int> v;
    v.reserve(10);   /* pre-allocate to avoid reallocation */

    for (int i = 1; i <= 5; i++) v.push_back(i * 10);

    cout << "v: ";
    for (int x : v) cout << x << " ";
    cout << "\nsize=" << v.size() << " capacity=" << v.capacity() << '\n';

    /* O(1) random access */
    cout << "v[2] = " << v[2] << " (O(1))\n";

    /* O(n) insert in the middle */
    v.insert(v.begin() + 2, 99);
    cout << "After insert(99) at index 2: ";
    for (int x : v) cout << x << " ";
    cout << '\n';

    /* O(n) erase from middle */
    v.erase(v.begin() + 2);
    cout << "After erase index 2: ";
    for (int x : v) cout << x << " ";
    cout << '\n';
    cout << '\n';
}

/* =========================================================================
 * STL LIST — doubly linked list
 * ========================================================================= */
void demo_std_list() {
    cout << "=== std::list (doubly-linked list) ===\n";
    list<int> lst = {10, 20, 30, 40, 50};

    /* O(n) to get an iterator, O(1) to insert at that position */
    auto it = lst.begin();
    advance(it, 2);       /* move iterator to position 2 — O(n) */
    lst.insert(it, 99);   /* O(1) insert (iterator already at position) */

    cout << "After insert(99) at position 2: ";
    for (int x : lst) cout << x << " ";
    cout << '\n';

    /* O(1) push/pop front and back — unlike vector */
    lst.push_front(5);
    lst.push_back(60);
    cout << "After push_front(5) and push_back(60): ";
    for (int x : lst) cout << x << " ";
    cout << '\n';

    lst.remove(99);   /* O(n) — remove all occurrences of value */
    cout << "After remove(99): ";
    for (int x : lst) cout << x << " ";
    cout << '\n';
    cout << '\n';
}

int main()
{
    /* --- Singly-linked list from scratch --- */
    cout << "=== Singly-Linked List (from scratch) ===\n";

    SinglyLinkedList<int> sll;
    sll.append(10);
    sll.append(20);
    sll.append(30);
    sll.append(40);
    sll.prepend(5);

    cout << "List: "; sll.print();
    cout << "Size: " << sll.size() << '\n';

    sll.remove(20);
    cout << "After remove(20): "; sll.print();

    sll.remove(5);    /* remove head */
    cout << "After remove(5) (head): "; sll.print();

    sll.reverse();
    cout << "After reverse(): "; sll.print();

    cout << '\n';

    /* --- STL containers --- */
    demo_vector();
    demo_std_list();

    /* --- Key insight: when to use which --- */
    cout << "=== Performance Summary ===\n";
    cout << "                    vector   list\n";
    cout << "Random access [i]:   O(1)     O(n)\n";
    cout << "Front insert:        O(n)     O(1)\n";
    cout << "Back insert:         O(1)     O(1)\n";
    cout << "Mid insert (by pos): O(n)     O(1)\n";
    cout << "Find position:       O(n)     O(n)\n";
    cout << "Cache performance:   GREAT    POOR\n";

    return 0;
}

/*
 * Exercise:
 * 1. Add a merge_sorted() function: given two sorted SinglyLinkedLists,
 *    return a new sorted SinglyLinkedList merging both.
 *    Time complexity should be O(m+n) where m and n are the list lengths.
 *
 * 2. Implement Floyd's cycle detection: add a has_cycle() method that
 *    returns true if any node's next pointer points to an earlier node.
 *    Use two pointers: fast (advances 2) and slow (advances 1).
 *
 * 3. Implement a doubly-linked list with both head and tail pointers.
 *    Show that append() is O(1) with a tail pointer but O(n) without.
 *
 * 4. Benchmark: create a vector<int> and list<int> of 1 million elements.
 *    Measure time to:
 *    a) Access the middle element
 *    b) Insert at the front
 *    c) Iterate through all elements
 *    Which wins for each operation and by how much?
 */
