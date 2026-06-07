// =====================================================
// BEHAVIORAL DESIGN PATTERNS IN C++
// Observer, Strategy
// Compile: g++ main.cpp -std=c++20 -o behavioral
// =====================================================

#include <algorithm>
#include <functional>
#include <iostream>
#include <memory>
#include <string>
#include <unordered_map>
#include <vector>

// =====================================================
// OBSERVER
// =====================================================
// In C++, we use an interface (pure abstract class) for observers
// and a concrete Subject that manages the list.

// Forward declaration
class Event;

// Observer interface — any class that wants notifications implements this
class IObserver {
public:
    virtual ~IObserver() = default;
    virtual void on_event(const std::string& event_type,
                          const std::string& payload) = 0;
};

// Subject — maintains observer list and notifies them
class EventEmitter {
    std::unordered_map<std::string, std::vector<IObserver*>> listeners_;

public:
    void subscribe(const std::string& event, IObserver* observer) {
        listeners_[event].push_back(observer);
    }

    void unsubscribe(const std::string& event, IObserver* observer) {
        auto& vec = listeners_[event];
        vec.erase(std::remove(vec.begin(), vec.end(), observer), vec.end());
    }

    void emit(const std::string& event, const std::string& payload = "") {
        if (listeners_.count(event)) {
            for (auto* obs : listeners_[event]) {
                obs->on_event(event, payload);
            }
        }
    }
};

// Concrete observers
class MessageLogger : public IObserver {
public:
    void on_event(const std::string& type, const std::string& payload) override {
        std::cout << "  [Logger] " << type << ": " << payload << "\n";
    }
};

class SearchIndexer : public IObserver {
public:
    void on_event(const std::string& type, const std::string& payload) override {
        if (type == "MESSAGE_CREATE") {
            std::cout << "  [Indexer] Indexing: " << payload << "\n";
        }
    }
};

class NotificationService : public IObserver {
public:
    void on_event(const std::string& type, const std::string& payload) override {
        if (type == "MESSAGE_CREATE") {
            std::cout << "  [Notifier] Checking mentions in: " << payload << "\n";
        }
        if (type == "GUILD_MEMBER_JOIN") {
            std::cout << "  [Notifier] Sending welcome DM to: " << payload << "\n";
        }
    }
};


// =====================================================
// STRATEGY
// =====================================================

// Strategy interface
class ISortStrategy {
public:
    virtual ~ISortStrategy() = default;
    virtual std::vector<int> sort(std::vector<int> data) = 0;
    virtual std::string name() const = 0;
};

// Bubble Sort — O(n²)
class BubbleSort : public ISortStrategy {
public:
    std::vector<int> sort(std::vector<int> data) override {
        int n = static_cast<int>(data.size());
        for (int i = 0; i < n - 1; ++i) {
            for (int j = 0; j < n - i - 1; ++j) {
                if (data[j] > data[j + 1]) {
                    std::swap(data[j], data[j + 1]);
                }
            }
        }
        return data;
    }
    std::string name() const override { return "BubbleSort"; }
};

// Quick Sort — O(n log n) average
class QuickSort : public ISortStrategy {
    void quick(std::vector<int>& arr, int lo, int hi) {
        if (lo >= hi) return;
        int pivot = arr[hi];
        int i = lo - 1;
        for (int j = lo; j < hi; ++j) {
            if (arr[j] <= pivot) {
                ++i;
                std::swap(arr[i], arr[j]);
            }
        }
        std::swap(arr[i + 1], arr[hi]);
        int p = i + 1;
        quick(arr, lo, p - 1);
        quick(arr, p + 1, hi);
    }

public:
    std::vector<int> sort(std::vector<int> data) override {
        if (!data.empty()) {
            quick(data, 0, static_cast<int>(data.size()) - 1);
        }
        return data;
    }
    std::string name() const override { return "QuickSort"; }
};

// STL Sort wrapper — uses introsort (hybrid of quicksort + heapsort)
class StdSort : public ISortStrategy {
public:
    std::vector<int> sort(std::vector<int> data) override {
        std::sort(data.begin(), data.end());
        return data;
    }
    std::string name() const override { return "StdSort (introsort)"; }
};

// Context — uses whichever strategy it's given
class Sorter {
    std::unique_ptr<ISortStrategy> strategy_;
public:
    explicit Sorter(std::unique_ptr<ISortStrategy> s) : strategy_(std::move(s)) {}

    void set_strategy(std::unique_ptr<ISortStrategy> s) {
        std::cout << "  Switching to " << s->name() << "\n";
        strategy_ = std::move(s);
    }

    std::vector<int> sort(const std::vector<int>& data) {
        return strategy_->sort(data);
    }

    std::string strategy_name() const { return strategy_->name(); }
};


// =====================================================
// COMMAND — with undo support
// =====================================================

class TextBuffer {
public:
    std::string text;
};

class ICommand {
public:
    virtual ~ICommand() = default;
    virtual void execute() = 0;
    virtual void undo() = 0;
    virtual std::string describe() const = 0;
};

class InsertCommand : public ICommand {
    TextBuffer& buffer_;
    std::string text_;
    size_t position_;
public:
    InsertCommand(TextBuffer& buf, std::string text, size_t pos)
        : buffer_(buf), text_(std::move(text)), position_(pos) {}

    void execute() override {
        buffer_.text.insert(position_, text_);
    }
    void undo() override {
        buffer_.text.erase(position_, text_.size());
    }
    std::string describe() const override {
        return "Insert '" + text_ + "' at " + std::to_string(position_);
    }
};

class DeleteCommand : public ICommand {
    TextBuffer& buffer_;
    size_t position_;
    size_t length_;
    std::string deleted_; // saved for undo
public:
    DeleteCommand(TextBuffer& buf, size_t pos, size_t len)
        : buffer_(buf), position_(pos), length_(len) {}

    void execute() override {
        deleted_ = buffer_.text.substr(position_, length_);
        buffer_.text.erase(position_, length_);
    }
    void undo() override {
        buffer_.text.insert(position_, deleted_);
    }
    std::string describe() const override {
        return "Delete " + std::to_string(length_) + " chars at " + std::to_string(position_);
    }
};

class CommandHistory {
    std::vector<std::unique_ptr<ICommand>> history_;
public:
    void execute(std::unique_ptr<ICommand> cmd) {
        std::cout << "  Execute: " << cmd->describe() << "\n";
        cmd->execute();
        history_.push_back(std::move(cmd));
    }

    void undo() {
        if (history_.empty()) {
            std::cout << "  Nothing to undo\n";
            return;
        }
        auto& cmd = history_.back();
        std::cout << "  Undo:    " << cmd->describe() << "\n";
        cmd->undo();
        history_.pop_back();
    }
};


// =====================================================
// MAIN
// =====================================================

int main() {
    std::cout << "=== OBSERVER ===\n";
    EventEmitter gateway;

    MessageLogger     logger;
    SearchIndexer     indexer;
    NotificationService notifier;

    gateway.subscribe("MESSAGE_CREATE", &logger);
    gateway.subscribe("MESSAGE_CREATE", &indexer);
    gateway.subscribe("MESSAGE_CREATE", &notifier);
    gateway.subscribe("GUILD_MEMBER_JOIN", &notifier);

    gateway.emit("MESSAGE_CREATE", "Hello, World!");
    std::cout << "\n";
    gateway.emit("GUILD_MEMBER_JOIN", "charlie");

    // Demonstrate unsubscribe
    gateway.unsubscribe("MESSAGE_CREATE", &indexer);
    std::cout << "\n(indexer unsubscribed)\n";
    gateway.emit("MESSAGE_CREATE", "Second message");
    std::cout << "\n";


    std::cout << "=== STRATEGY ===\n";
    std::vector<int> data = {64, 34, 25, 12, 22, 11, 90};

    Sorter sorter(std::make_unique<BubbleSort>());
    auto result = sorter.sort(data);
    std::cout << "  " << sorter.strategy_name() << ": ";
    for (int x : result) std::cout << x << " ";
    std::cout << "\n";

    sorter.set_strategy(std::make_unique<QuickSort>());
    result = sorter.sort(data);
    std::cout << "  " << sorter.strategy_name() << ": ";
    for (int x : result) std::cout << x << " ";
    std::cout << "\n";

    sorter.set_strategy(std::make_unique<StdSort>());
    result = sorter.sort(data);
    std::cout << "  " << sorter.strategy_name() << ": ";
    for (int x : result) std::cout << x << " ";
    std::cout << "\n\n";


    std::cout << "=== COMMAND (undo/redo) ===\n";
    TextBuffer buf;
    CommandHistory history;

    history.execute(std::make_unique<InsertCommand>(buf, "Hello", 0));
    std::cout << "    text: " << buf.text << "\n";
    history.execute(std::make_unique<InsertCommand>(buf, " World", 5));
    std::cout << "    text: " << buf.text << "\n";
    history.execute(std::make_unique<DeleteCommand>(buf, 0, 6));
    std::cout << "    text: " << buf.text << "\n";

    std::cout << "\n  --- undoing ---\n";
    history.undo();
    std::cout << "    text: " << buf.text << "\n";
    history.undo();
    std::cout << "    text: " << buf.text << "\n";

    return 0;
}

// =====================================================
// Exercise:
// =====================================================
// 1. Add a FunctionObserver class that wraps a std::function<void(...)>
//    so you can subscribe lambdas instead of creating a class.
//    gateway.subscribe_fn("MESSAGE_CREATE", [](auto& t, auto& p){ ... });
//
// 2. Add a MergeSort concrete strategy. Verify all three strategies
//    produce the same output on the same input.
//
// 3. Add a ReplaceCommand that stores the original text for undo.
//    Test: insert "Hello World", replace "World" with "C++", undo.
//
// 4. Add a once() method to EventEmitter that automatically unsubscribes
//    after the observer receives its first notification.
//    Hint: use a wrapper observer stored in a unique_ptr.
