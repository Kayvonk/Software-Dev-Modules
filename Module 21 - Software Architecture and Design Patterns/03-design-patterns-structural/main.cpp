// =====================================================
// STRUCTURAL DESIGN PATTERNS IN C++
// Adapter, Decorator
// Compile: g++ main.cpp -std=c++20 -o structural
// =====================================================

#include <chrono>
#include <functional>
#include <iostream>
#include <memory>
#include <sstream>
#include <stdexcept>
#include <string>
#include <unordered_map>
#include <vector>

// =====================================================
// ADAPTER
// =====================================================
// Scenario: you have a LegacyLogger that writes CSV audit lines.
// Your new code expects a structured Logger interface.
// You cannot modify LegacyLogger (third-party or in production use).

// Legacy class — cannot modify this
class LegacyAuditLogger {
public:
    void write_csv_line(const std::string& level,
                        const std::string& component,
                        const std::string& message) {
        std::cout << "[LEGACY CSV] "
                  << level << "," << component << "," << message << "\n";
    }
};

// Modern interface your new code expects
class ILogger {
public:
    virtual ~ILogger() = default;
    virtual void info(const std::string& component, const std::string& msg) = 0;
    virtual void warn(const std::string& component, const std::string& msg) = 0;
    virtual void error(const std::string& component, const std::string& msg) = 0;
};

// Modern implementation (the "real" new logger)
class ConsoleLogger : public ILogger {
public:
    void info(const std::string& comp, const std::string& msg) override {
        std::cout << "[INFO]  [" << comp << "] " << msg << "\n";
    }
    void warn(const std::string& comp, const std::string& msg) override {
        std::cout << "[WARN]  [" << comp << "] " << msg << "\n";
    }
    void error(const std::string& comp, const std::string& msg) override {
        std::cout << "[ERROR] [" << comp << "] " << msg << "\n";
    }
};

// Adapter — makes LegacyAuditLogger look like ILogger
class LegacyLoggerAdapter : public ILogger {
    std::shared_ptr<LegacyAuditLogger> legacy_;
public:
    explicit LegacyLoggerAdapter(std::shared_ptr<LegacyAuditLogger> legacy)
        : legacy_(std::move(legacy)) {}

    void info(const std::string& comp, const std::string& msg) override {
        legacy_->write_csv_line("INFO", comp, msg);
    }
    void warn(const std::string& comp, const std::string& msg) override {
        legacy_->write_csv_line("WARN", comp, msg);
    }
    void error(const std::string& comp, const std::string& msg) override {
        legacy_->write_csv_line("ERROR", comp, msg);
    }
};

// Application code — works with any ILogger
void process_order(ILogger& logger, int order_id) {
    logger.info("OrderService", "Processing order " + std::to_string(order_id));
    logger.warn("OrderService", "Inventory running low");
    logger.info("OrderService", "Order " + std::to_string(order_id) + " complete");
}


// =====================================================
// DECORATOR
// =====================================================
// In C++, decorators are implemented as wrapper classes that
// implement the same interface as the thing they wrap.
// This is the "structural" version — not Python's function decorator.

// Component interface
class TextProcessor {
public:
    virtual ~TextProcessor() = default;
    virtual std::string process(const std::string& text) = 0;
};

// Concrete component
class PlainTextProcessor : public TextProcessor {
public:
    std::string process(const std::string& text) override {
        return text;
    }
};

// Base decorator — holds a reference to the wrapped component
class TextProcessorDecorator : public TextProcessor {
protected:
    std::unique_ptr<TextProcessor> wrapped_;
public:
    explicit TextProcessorDecorator(std::unique_ptr<TextProcessor> w)
        : wrapped_(std::move(w)) {}
};

// Concrete decorator 1: convert to uppercase
class UpperCaseDecorator : public TextProcessorDecorator {
public:
    using TextProcessorDecorator::TextProcessorDecorator;

    std::string process(const std::string& text) override {
        std::string result = wrapped_->process(text);
        for (char& c : result) c = static_cast<char>(std::toupper(c));
        return result;
    }
};

// Concrete decorator 2: trim whitespace
class TrimDecorator : public TextProcessorDecorator {
public:
    using TextProcessorDecorator::TextProcessorDecorator;

    std::string process(const std::string& text) override {
        std::string result = wrapped_->process(text);
        size_t start = result.find_first_not_of(" \t\n\r");
        size_t end   = result.find_last_not_of(" \t\n\r");
        if (start == std::string::npos) return "";
        return result.substr(start, end - start + 1);
    }
};

// Concrete decorator 3: add timing logging
class TimingDecorator : public TextProcessorDecorator {
public:
    using TextProcessorDecorator::TextProcessorDecorator;

    std::string process(const std::string& text) override {
        auto start = std::chrono::high_resolution_clock::now();
        std::string result = wrapped_->process(text);
        auto end   = std::chrono::high_resolution_clock::now();
        auto us = std::chrono::duration_cast<std::chrono::microseconds>(end - start).count();
        std::cout << "  [Timing] process() took " << us << " µs\n";
        return result;
    }
};


// =====================================================
// PROXY — Caching Proxy example
// =====================================================

class IDataService {
public:
    virtual ~IDataService() = default;
    virtual std::string fetch(const std::string& key) = 0;
};

class RemoteDataService : public IDataService {
public:
    std::string fetch(const std::string& key) override {
        std::cout << "  [Remote] Fetching " << key << " from server...\n";
        // Simulate network delay and return
        return "data-for-" + key;
    }
};

class CachingProxy : public IDataService {
    std::unique_ptr<IDataService> real_;
    std::unordered_map<std::string, std::string> cache_;
public:
    explicit CachingProxy(std::unique_ptr<IDataService> real)
        : real_(std::move(real)) {}

    std::string fetch(const std::string& key) override {
        auto it = cache_.find(key);
        if (it != cache_.end()) {
            std::cout << "  [Cache] HIT for " << key << "\n";
            return it->second;
        }
        std::cout << "  [Cache] MISS for " << key << "\n";
        std::string value = real_->fetch(key);
        cache_[key] = value;
        return value;
    }
};


// =====================================================
// MAIN
// =====================================================

int main() {
    std::cout << "=== ADAPTER ===\n";

    // New code with new logger
    ConsoleLogger console_logger;
    process_order(console_logger, 42);
    std::cout << "\n";

    // Old legacy system — adapted to look like ILogger
    auto legacy = std::make_shared<LegacyAuditLogger>();
    LegacyLoggerAdapter adapter(legacy);
    process_order(adapter, 43);
    std::cout << "\n";


    std::cout << "=== DECORATOR ===\n";
    // Build up a pipeline of decorators
    // Processing order (inside-out): Plain → Trim → UpperCase → Timing
    std::unique_ptr<TextProcessor> processor =
        std::make_unique<TimingDecorator>(
            std::make_unique<UpperCaseDecorator>(
                std::make_unique<TrimDecorator>(
                    std::make_unique<PlainTextProcessor>()
                )
            )
        );

    std::string result = processor->process("  hello, world!  ");
    std::cout << "Result: " << result << "\n\n";


    std::cout << "=== PROXY (Caching) ===\n";
    auto service = std::make_unique<CachingProxy>(
        std::make_unique<RemoteDataService>()
    );

    service->fetch("user:123");   // miss — hits remote
    service->fetch("user:123");   // hit  — from cache
    service->fetch("user:456");   // miss — hits remote
    service->fetch("user:123");   // hit  — from cache

    return 0;
}

// =====================================================
// Exercise:
// =====================================================
// 1. Add an XmlLoggerAdapter that formats log lines as:
//      <log level="INFO" component="X">message</log>
//    It should also implement ILogger and pass process_order() tests.
//
// 2. Add a WordCountDecorator that appends " [N words]" to the
//    processed text, where N is the word count.
//    Stack it after TrimDecorator in the pipeline.
//
// 3. Extend CachingProxy to limit cache size to 3 entries.
//    When the cache is full, evict the oldest entry (use a deque
//    to track insertion order).
//
// 4. The Decorator pattern composes vertically (wrappers in wrappers).
//    What are the advantages of this over subclassing?
//    (Hint: think about what happens if you need 5 combinations
//    of 3 features. How many subclasses vs decorators do you need?)
