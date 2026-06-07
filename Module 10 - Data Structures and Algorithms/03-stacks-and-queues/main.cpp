/*
 * Lesson 03: Stacks and Queues (C++)
 * Module 10 — Data Structures and Algorithms
 */

#include <iostream>
#include <stack>    /* std::stack */
#include <queue>    /* std::queue, std::priority_queue */
#include <deque>    /* std::deque */
#include <string>
#include <vector>
#include <stdexcept>
#include <optional>
using namespace std;

/* =========================================================================
 * CUSTOM STACK — backed by a vector
 * ========================================================================= */
template <typename T>
class Stack {
    vector<T> m_data;
public:
    void push(const T &val) { m_data.push_back(val); }

    T pop() {
        if (empty()) throw underflow_error("pop from empty stack");
        T val = m_data.back();
        m_data.pop_back();
        return val;
    }

    const T &peek() const {
        if (empty()) throw underflow_error("peek at empty stack");
        return m_data.back();
    }

    bool empty() const { return m_data.empty(); }
    size_t size() const { return m_data.size(); }
};

/* =========================================================================
 * MIN STACK — O(1) min() in addition to standard stack operations
 *
 * Trick: maintain a parallel "min stack" that tracks the current minimum
 * at each depth level of the main stack.
 * ========================================================================= */
class MinStack {
    stack<int> m_data;
    stack<int> m_mins;   /* parallel stack tracking current minimums */

public:
    void push(int val) {
        m_data.push(val);
        /* The new minimum is either val (if it's smaller) or current min */
        if (m_mins.empty() || val <= m_mins.top()) {
            m_mins.push(val);
        }
    }

    int pop() {
        if (m_data.empty()) throw underflow_error("pop from empty stack");
        int val = m_data.top();
        m_data.pop();
        if (val == m_mins.top()) {
            m_mins.pop();   /* we removed the current minimum */
        }
        return val;
    }

    int top() const { return m_data.top(); }
    int min() const { return m_mins.top(); }   /* O(1)! */
    bool empty() const { return m_data.empty(); }
};

/* =========================================================================
 * QUEUE USING TWO STACKS — classic interview problem
 *
 * Enqueue: push onto 'in_stack'
 * Dequeue: if 'out_stack' is empty, pour all of 'in_stack' into it
 *           (this reverses the order), then pop from 'out_stack'
 *
 * Amortized O(1) per operation: each element is pushed/popped at most twice.
 * ========================================================================= */
template <typename T>
class QueueFromStacks {
    stack<T> in_stack;    /* accepts new items */
    stack<T> out_stack;   /* provides items for dequeue */

    void pour() {
        /* Move all items from in_stack to out_stack (reverses order) */
        while (!in_stack.empty()) {
            out_stack.push(in_stack.top());
            in_stack.pop();
        }
    }

public:
    void enqueue(const T &val) {
        in_stack.push(val);
    }

    T dequeue() {
        if (out_stack.empty()) {
            if (in_stack.empty()) throw underflow_error("dequeue from empty queue");
            pour();
        }
        T val = out_stack.top();
        out_stack.pop();
        return val;
    }

    const T &front() {
        if (out_stack.empty()) pour();
        return out_stack.top();
    }

    bool empty() const { return in_stack.empty() && out_stack.empty(); }
};

/* =========================================================================
 * BRACKET MATCHING — classic stack application
 * ========================================================================= */
bool is_balanced(const string &s)
{
    stack<char> st;
    for (char c : s) {
        if (c == '(' || c == '[' || c == '{') {
            st.push(c);
        } else if (c == ')' || c == ']' || c == '}') {
            if (st.empty()) return false;
            char top = st.top(); st.pop();
            if ((c == ')' && top != '(') ||
                (c == ']' && top != '[') ||
                (c == '}' && top != '{')) {
                return false;
            }
        }
    }
    return st.empty();
}

/* =========================================================================
 * POSTFIX EXPRESSION EVALUATOR
 * ========================================================================= */
double eval_postfix(const string &expr)
{
    stack<double> st;
    string token;

    for (size_t i = 0; i <= expr.size(); i++) {
        if (i == expr.size() || expr[i] == ' ') {
            if (!token.empty()) {
                if (token == "+" || token == "-" || token == "*" || token == "/") {
                    double b = st.top(); st.pop();
                    double a = st.top(); st.pop();
                    if (token == "+") st.push(a + b);
                    else if (token == "-") st.push(a - b);
                    else if (token == "*") st.push(a * b);
                    else if (token == "/") st.push(a / b);
                } else {
                    st.push(stod(token));
                }
                token.clear();
            }
        } else {
            token += expr[i];
        }
    }
    return st.top();
}

int main()
{
    /* --- Min Stack --- */
    cout << "=== MinStack ===\n";
    MinStack ms;
    for (int v : {5, 3, 7, 2, 4}) {
        ms.push(v);
        cout << "Pushed " << v << "  min=" << ms.min() << '\n';
    }
    while (!ms.empty()) {
        cout << "Pop " << ms.pop() << "  ";
        if (!ms.empty()) cout << "min=" << ms.min();
        cout << '\n';
    }
    cout << '\n';

    /* --- Queue from two stacks --- */
    cout << "=== Queue from Two Stacks ===\n";
    QueueFromStacks<int> q;
    for (int v : {1, 2, 3}) q.enqueue(v);
    q.enqueue(4);
    cout << "Dequeue: " << q.dequeue() << '\n';   /* 1 */
    q.enqueue(5);
    while (!q.empty()) cout << q.dequeue() << ' ';
    cout << '\n' << '\n';

    /* --- Bracket matching --- */
    cout << "=== Bracket Matching ===\n";
    vector<string> tests = {"{[()]}", "([)]", "(()", "{}", ""};
    for (const auto &t : tests) {
        cout << "  \"" << t << "\" → " << (is_balanced(t) ? "valid" : "invalid") << '\n';
    }
    cout << '\n';

    /* --- Postfix evaluation --- */
    cout << "=== Postfix Evaluation ===\n";
    cout << "\"3 4 +\"     = " << eval_postfix("3 4 +")     << '\n';  /* 7 */
    cout << "\"3 4 + 2 *\" = " << eval_postfix("3 4 + 2 *") << '\n';  /* 14 */
    cout << '\n';

    /* --- STL stack, queue, priority_queue --- */
    cout << "=== STL containers ===\n";

    stack<int> stl_stack;
    for (int v : {1, 2, 3}) stl_stack.push(v);
    cout << "stack top: " << stl_stack.top() << '\n';

    queue<string> stl_queue;
    stl_queue.push("first"); stl_queue.push("second");
    cout << "queue front: " << stl_queue.front() << '\n';

    priority_queue<int> pq;   /* max-heap */
    for (int v : {3, 1, 4, 1, 5, 9}) pq.push(v);
    cout << "priority_queue (max): ";
    while (!pq.empty()) { cout << pq.top() << ' '; pq.pop(); }
    cout << '\n';

    return 0;
}

/*
 * Exercise:
 * 1. Use a stack to implement an undo/redo system for a text editor.
 *    Support: type(char), delete_last(), undo(), redo().
 *    Keep an undo stack and a redo stack.
 *
 * 2. Implement a circular queue (ring buffer) with fixed capacity.
 *    Use an array with head and tail indices.
 *    This is how many real systems implement FIFO queues (no allocation overhead).
 *
 * 3. Sort a stack using only another stack (no arrays, no other data structures).
 *    Remove elements one at a time from the input stack and insert them
 *    in sorted order into an output stack.
 *    What is the time complexity?
 */
