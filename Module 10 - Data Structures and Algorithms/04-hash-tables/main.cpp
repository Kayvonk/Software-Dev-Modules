/*
 * Lesson 04: Hash Tables (C++)
 * Module 10 — Data Structures and Algorithms
 */

#include <iostream>
#include <string>
#include <vector>
#include <list>
#include <unordered_map>
#include <unordered_set>
#include <optional>
#include <algorithm>
using namespace std;

/* =========================================================================
 * CUSTOM HASH TABLE — separate chaining
 * ========================================================================= */
template <typename K, typename V>
class HashMap {
    struct Entry { K key; V value; };
    using Bucket = list<Entry>;   /* linked list for each bucket (chaining) */

    vector<Bucket> m_buckets;
    size_t         m_size;
    float          m_max_load;

    size_t bucket_index(const K &key) const {
        return hash<K>{}(key) % m_buckets.size();
    }

    void rehash() {
        vector<Bucket> old = move(m_buckets);
        m_buckets.assign(old.size() * 2, Bucket{});
        m_size = 0;
        for (auto &bucket : old)
            for (auto &entry : bucket)
                insert(entry.key, entry.value);
    }

public:
    HashMap(size_t initial = 8, float max_load = 0.75f)
        : m_buckets(initial), m_size(0), m_max_load(max_load)
    {}

    void insert(const K &key, const V &value) {
        if ((float)(m_size + 1) / m_buckets.size() > m_max_load)
            rehash();

        auto &bucket = m_buckets[bucket_index(key)];
        for (auto &entry : bucket) {
            if (entry.key == key) { entry.value = value; return; }
        }
        bucket.push_back({key, value});
        m_size++;
    }

    optional<V> get(const K &key) const {
        auto &bucket = m_buckets[bucket_index(key)];
        for (const auto &entry : bucket) {
            if (entry.key == key) return entry.value;
        }
        return nullopt;
    }

    bool erase(const K &key) {
        auto &bucket = m_buckets[bucket_index(key)];
        for (auto it = bucket.begin(); it != bucket.end(); ++it) {
            if (it->key == key) { bucket.erase(it); m_size--; return true; }
        }
        return false;
    }

    bool contains(const K &key) const { return get(key).has_value(); }
    size_t size() const { return m_size; }
    float load_factor() const { return (float)m_size / m_buckets.size(); }
};

/* =========================================================================
 * STL UNORDERED_MAP DEMOS — real usage patterns
 * ========================================================================= */
void demo_word_frequency(const string &text) {
    cout << "=== Word Frequency ===\n";
    unordered_map<string, int> freq;

    string word;
    for (char c : text) {
        if (isalpha(c) || c == '\'') {
            word += tolower(c);
        } else if (!word.empty()) {
            freq[word]++;
            word.clear();
        }
    }
    if (!word.empty()) freq[word]++;

    /* Sort by frequency */
    vector<pair<string, int>> sorted_freq(freq.begin(), freq.end());
    sort(sorted_freq.begin(), sorted_freq.end(),
         [](const auto &a, const auto &b) { return a.second > b.second; });

    cout << "Top 5 words:\n";
    for (int i = 0; i < min(5, (int)sorted_freq.size()); i++) {
        cout << "  " << sorted_freq[i].first
             << ": " << sorted_freq[i].second << '\n';
    }
    cout << '\n';
}

optional<pair<int,int>> two_sum(const vector<int> &nums, int target) {
    unordered_map<int, int> seen;   /* value → index */
    for (int i = 0; i < (int)nums.size(); i++) {
        int complement = target - nums[i];
        auto it = seen.find(complement);
        if (it != seen.end()) {
            return make_pair(it->second, i);
        }
        seen[nums[i]] = i;
    }
    return nullopt;
}

vector<vector<string>> group_anagrams(const vector<string> &words) {
    unordered_map<string, vector<string>> groups;
    for (const auto &word : words) {
        string key = word;
        sort(key.begin(), key.end());   /* sort letters = canonical anagram key */
        groups[key].push_back(word);
    }
    vector<vector<string>> result;
    for (auto &[key, group] : groups) {
        result.push_back(move(group));
    }
    return result;
}

bool contains_duplicate(const vector<int> &nums) {
    unordered_set<int> seen;
    for (int n : nums) {
        if (!seen.insert(n).second) return true;  /* insert returns false if exists */
    }
    return false;
}

int main()
{
    /* --- Custom HashMap --- */
    cout << "=== Custom HashMap ===\n";
    HashMap<string, int> hm;
    hm.insert("alice", 95);
    hm.insert("bob", 87);
    hm.insert("carol", 91);

    if (auto v = hm.get("alice")) cout << "alice: " << *v << '\n';
    if (auto v = hm.get("dave"))  cout << "dave:  " << *v << '\n';
    else                          cout << "dave: not found\n";

    hm.insert("alice", 100);   /* update */
    cout << "alice after update: " << *hm.get("alice") << '\n';
    cout << "size: " << hm.size() << " load: " << hm.load_factor() << "\n\n";

    /* --- Word frequency --- */
    demo_word_frequency("the quick brown fox jumps over the lazy dog the fox");

    /* --- Two sum --- */
    cout << "=== Two Sum ===\n";
    vector<int> nums = {2, 7, 11, 15};
    auto result = two_sum(nums, 9);
    if (result) cout << "Indices: (" << result->first << ", " << result->second << ")\n\n";

    /* --- Group anagrams --- */
    cout << "=== Group Anagrams ===\n";
    auto groups = group_anagrams({"eat", "tea", "tan", "ate", "nat", "bat"});
    for (const auto &group : groups) {
        cout << "  [";
        for (size_t i = 0; i < group.size(); i++) {
            cout << group[i];
            if (i < group.size() - 1) cout << ", ";
        }
        cout << "]\n";
    }

    /* --- Contains duplicate --- */
    cout << "\n=== Contains Duplicate ===\n";
    cout << boolalpha;
    cout << "  {1,2,3,4}: "    << contains_duplicate({1,2,3,4})   << '\n';
    cout << "  {1,2,2,4}: "    << contains_duplicate({1,2,2,4})   << '\n';

    return 0;
}

/*
 * Exercise:
 * 1. Implement a "top K frequent elements" function using unordered_map
 *    for counting and then partial_sort or a priority_queue for top-K.
 *
 * 2. Implement a simple graph as an adjacency list using
 *    unordered_map<string, vector<string>>. Add vertices, add edges,
 *    print all neighbors of a vertex, and check if an edge exists.
 *
 * 3. Use unordered_map to implement a memoized Fibonacci function.
 *    Compare its runtime to the naive recursive version for fib(40).
 */
