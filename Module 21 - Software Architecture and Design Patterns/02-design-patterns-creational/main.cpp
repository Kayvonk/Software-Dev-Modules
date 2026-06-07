// =====================================================
// CREATIONAL DESIGN PATTERNS IN C++
// Singleton, Factory, Builder
// Compile: g++ main.cpp -std=c++20 -o creational
// =====================================================

#include <iostream>
#include <memory>
#include <mutex>
#include <sstream>
#include <stdexcept>
#include <string>
#include <vector>

// =====================================================
// SINGLETON — thread-safe, using std::call_once
// =====================================================
// In C++, Meyers' Singleton (a local static) is the simplest
// thread-safe singleton — the standard guarantees that static
// local variable initialisation is thread-safe since C++11.

class Logger {
public:
    // Delete copy constructor and assignment operator
    Logger(const Logger&)            = delete;
    Logger& operator=(const Logger&) = delete;

    // Static accessor — creates the instance on first call
    static Logger& instance() {
        static Logger logger;   // thread-safe since C++11
        return logger;
    }

    void log(const std::string& message) {
        std::lock_guard<std::mutex> lock(mutex_);
        std::cout << "[LOG] " << message << "\n";
        history_.push_back(message);
    }

    size_t message_count() const { return history_.size(); }

private:
    Logger() { std::cout << "Logger initialised (only once)\n"; }
    std::mutex mutex_;
    std::vector<std::string> history_;
};

// =====================================================
// FACTORY METHOD
// =====================================================

// Abstract product
class Notification {
public:
    virtual ~Notification() = default;
    virtual void send(const std::string& message) = 0;
    virtual std::string type() const = 0;
};

// Concrete products
class EmailNotification : public Notification {
    std::string recipient_;
public:
    explicit EmailNotification(std::string recipient)
        : recipient_(std::move(recipient)) {}

    void send(const std::string& message) override {
        std::cout << "Email to " << recipient_ << ": " << message << "\n";
    }

    std::string type() const override { return "email"; }
};

class SMSNotification : public Notification {
    std::string phone_;
public:
    explicit SMSNotification(std::string phone)
        : phone_(std::move(phone)) {}

    void send(const std::string& message) override {
        // Truncate to 160 chars like real SMS
        std::string truncated = message.substr(0, 160);
        std::cout << "SMS to " << phone_ << ": " << truncated << "\n";
    }

    std::string type() const override { return "sms"; }
};

class PushNotification : public Notification {
    std::string token_;
public:
    explicit PushNotification(std::string token)
        : token_(std::move(token)) {}

    void send(const std::string& message) override {
        std::cout << "Push to " << token_.substr(0, 8) << "...: " << message << "\n";
    }

    std::string type() const override { return "push"; }
};

// The Factory — returns unique_ptr so ownership is clear
class NotificationFactory {
public:
    static std::unique_ptr<Notification> create(
        const std::string& type,
        const std::string& recipient)
    {
        if (type == "email") return std::make_unique<EmailNotification>(recipient);
        if (type == "sms")   return std::make_unique<SMSNotification>(recipient);
        if (type == "push")  return std::make_unique<PushNotification>(recipient);
        throw std::invalid_argument("Unknown notification type: " + type);
    }
};

// =====================================================
// BUILDER — fluent interface for query construction
// =====================================================

class QueryBuilder {
    std::string table_;
    std::vector<std::string> columns_{"*"};
    std::vector<std::string> conditions_;
    std::vector<std::string> joins_;
    std::string order_;
    int limit_{0};  // 0 = no limit

public:
    explicit QueryBuilder(std::string table) : table_(std::move(table)) {}

    // Each method returns *this for chaining
    QueryBuilder& select(std::initializer_list<std::string> cols) {
        columns_.clear();
        for (const auto& c : cols) columns_.push_back(c);
        return *this;
    }

    QueryBuilder& where(const std::string& condition) {
        conditions_.push_back(condition);
        return *this;
    }

    QueryBuilder& join(const std::string& clause) {
        joins_.push_back(clause);
        return *this;
    }

    QueryBuilder& order_by(const std::string& column,
                           const std::string& direction = "ASC") {
        order_ = column + " " + direction;
        return *this;
    }

    QueryBuilder& limit(int n) {
        limit_ = n;
        return *this;
    }

    std::string build() const {
        std::ostringstream sql;

        // SELECT columns
        sql << "SELECT ";
        for (size_t i = 0; i < columns_.size(); ++i) {
            if (i > 0) sql << ", ";
            sql << columns_[i];
        }
        sql << " FROM " << table_;

        // JOINs
        for (const auto& j : joins_) {
            sql << " " << j;
        }

        // WHERE
        if (!conditions_.empty()) {
            sql << " WHERE ";
            for (size_t i = 0; i < conditions_.size(); ++i) {
                if (i > 0) sql << " AND ";
                sql << conditions_[i];
            }
        }

        // ORDER BY
        if (!order_.empty()) sql << " ORDER BY " << order_;

        // LIMIT
        if (limit_ > 0) sql << " LIMIT " << limit_;

        return sql.str();
    }
};

// =====================================================
// MAIN — demonstrate all three patterns
// =====================================================

int main() {
    std::cout << "=== SINGLETON ===\n";
    Logger& log1 = Logger::instance();
    Logger& log2 = Logger::instance();
    log1.log("Application started");
    log2.log("Database connected");
    std::cout << "Same instance: " << (&log1 == &log2 ? "yes" : "no") << "\n";
    std::cout << "Total messages: " << log1.message_count() << "\n\n";

    std::cout << "=== FACTORY ===\n";
    auto notif = NotificationFactory::create("email", "alice@example.com");
    notif->send("Your order has shipped!");

    // Polymorphism: store different types in one vector
    std::vector<std::unique_ptr<Notification>> channels;
    channels.push_back(NotificationFactory::create("email", "bob@example.com"));
    channels.push_back(NotificationFactory::create("sms",   "+1-555-0100"));
    channels.push_back(NotificationFactory::create("push",  "device-token-xyz789"));

    for (auto& n : channels) {
        n->send("Server alert: high load detected");
    }
    std::cout << "\n";

    std::cout << "=== BUILDER ===\n";
    std::string query = QueryBuilder("messages")
        .select({"id", "content", "created_at", "author_id"})
        .join("JOIN users ON messages.author_id = users.id")
        .where("channel_id = 'general'")
        .where("created_at > NOW() - INTERVAL '1 day'")
        .order_by("created_at", "DESC")
        .limit(50)
        .build();

    std::cout << query << "\n\n";

    std::string count_query = QueryBuilder("messages")
        .select({"COUNT(*)"})
        .where("channel_id = 'general'")
        .build();

    std::cout << count_query << "\n";

    return 0;
}

// =====================================================
// Exercise:
// =====================================================
// 1. Make Logger store timestamps with each message.
//    Use std::chrono::system_clock::now() to get the current time.
//
// 2. Add a SlackNotification class to the factory.
//    It should print: "Slack webhook POST: <message>"
//    Add it to NotificationFactory::create() for type == "slack".
//
// 3. Add a group_by() method to QueryBuilder.
//    It should insert "GROUP BY column" before ORDER BY in the output.
//
// 4. The Logger Singleton uses a static local. Why is this thread-safe
//    in C++11 and later? What would happen without the guarantee?
//    Look up "magic statics" in the C++11 standard.
