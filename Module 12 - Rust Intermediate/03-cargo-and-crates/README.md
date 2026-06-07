# Cargo and Crates

## What You'll Learn
- What crates.io is and how the Rust ecosystem is organised
- The difference between `Cargo.toml` and `Cargo.lock`
- Semantic versioning and how Cargo resolves versions
- Essential Cargo sub-commands: `add`, `update`, `doc`, `test`, `clippy`, `fmt`
- How to use `serde` — the ecosystem's serialization workhorse

## Explanation

Rust's build system and package manager is **Cargo**. A _crate_ is the unit of compilation — either a library (`lib.rs`) or a binary (`main.rs`). Published crates live on **crates.io**, the official registry.

When you add a dependency to `Cargo.toml`, Cargo downloads the crate, compiles it, and links it into your project. Transitive dependencies are resolved automatically through the lock file.

## Key Concepts

### Cargo.toml — the manifest

```toml
[package]
name    = "my-app"
version = "0.1.0"
edition = "2021"   # Rust edition — controls language defaults, not the compiler version

[dependencies]
serde      = { version = "1", features = ["derive"] }
serde_json = "1"
reqwest    = { version = "0.11", features = ["json"], optional = true }

[dev-dependencies]
# Only compiled for tests and benchmarks
assert_eq_unordered = "0.1"

[features]
# Opt-in feature flags — callers enable them
http = ["reqwest"]
```

### Cargo.lock — the reproducibility guarantee

- `Cargo.toml`: your *intent* ("I want serde 1.x")
- `Cargo.lock`: the *exact* resolved tree (serde 1.0.196 + all transitive deps)

**Rule of thumb:**
- Commit `Cargo.lock` for binaries (applications) — guarantees identical builds.
- Do NOT commit `Cargo.lock` for libraries — let downstream callers resolve versions.

### Semantic versioning (SemVer)

```
MAJOR.MINOR.PATCH   e.g.  1.47.3
```

| Change | Version bump |
|---|---|
| Breaking API change | MAJOR (1.x → 2.0) |
| New backwards-compatible feature | MINOR (1.2 → 1.3) |
| Bug fix | PATCH (1.2.3 → 1.2.4) |

Cargo version specifiers:

```toml
serde = "1"          # >=1.0.0, <2.0.0  (caret — default)
serde = "1.0"        # >=1.0.0, <2.0.0
serde = "=1.0.196"   # exactly this version
serde = ">=1.0, <1.5"
serde = "*"          # any version (avoid)
```

### Essential Cargo sub-commands

```bash
# Add a dependency (updates Cargo.toml automatically)
cargo add serde --features derive
cargo add serde_json
cargo add tokio --features full

# Remove a dependency
cargo remove serde_json

# Update dependencies to newest compatible version
cargo update              # all dependencies
cargo update serde_json   # one dependency

# Build
cargo build               # debug build → target/debug/
cargo build --release     # optimised → target/release/

# Run
cargo run
cargo run -- --arg1 value # pass args to your binary

# Test
cargo test                # run all tests
cargo test my_fn_name     # run tests matching a name filter
cargo test -- --nocapture # show println! output during tests

# Documentation
cargo doc                 # build docs for your crate + deps
cargo doc --open          # build and open in browser
cargo doc --no-deps       # only your crate, skip deps

# Linting — catches common mistakes and non-idiomatic code
cargo clippy
cargo clippy -- -D warnings  # treat warnings as errors (use in CI)

# Formatting
cargo fmt                 # format all source files in place
cargo fmt --check         # exit non-zero if any file needs formatting (CI)

# Check without producing binary (much faster than build)
cargo check

# Audit dependencies for known security vulnerabilities
cargo install cargo-audit
cargo audit
```

### serde — serialization/deserialization

`serde` is a framework; format crates plug into it:

| Crate | Format |
|---|---|
| `serde_json` | JSON |
| `toml` | TOML |
| `serde_yaml` | YAML |
| `bincode` | binary (compact, fast) |
| `postcard` | binary (embedded/no_std) |

```rust
use serde::{Deserialize, Serialize};

#[derive(Debug, Serialize, Deserialize)]
struct User {
    id: u32,
    username: String,
    #[serde(rename = "avatarUrl")]       // different name in JSON
    avatar_url: Option<String>,
    #[serde(skip_serializing_if = "Option::is_none")] // omit null fields
    bio: Option<String>,
    #[serde(default)]                    // use Default::default() if missing
    is_online: bool,
}

// Serialize → JSON string
let json = serde_json::to_string(&user)?;
let pretty = serde_json::to_string_pretty(&user)?;

// Deserialize ← JSON string
let user: User = serde_json::from_str(&json)?;

// Serialize → file (via serde_json::to_writer)
let file = std::fs::File::create("user.json")?;
serde_json::to_writer_pretty(file, &user)?;

// Deserialize ← file
let file = std::fs::File::open("user.json")?;
let user: User = serde_json::from_reader(file)?;
```

### Useful crates to know

| Crate | Purpose |
|---|---|
| `serde` / `serde_json` | Serialization |
| `tokio` | Async runtime |
| `reqwest` | HTTP client |
| `clap` | CLI argument parsing |
| `anyhow` / `thiserror` | Error handling |
| `tracing` | Structured logging |
| `sqlx` | Async SQL |
| `rand` | Random numbers |
| `chrono` | Date/time |
| `regex` | Regular expressions |

## Try It

1. Add `rand` as a dependency with `cargo add rand`. Generate 5 random numbers between 1 and 100.
2. Create a `Server` struct with fields `name: String`, `owner: String`, `member_count: u32`. Derive `Serialize` and `Deserialize`. Serialize a `Vec<Server>` to a JSON file and read it back.
3. Run `cargo clippy` on the project. Read any warnings and fix them.
4. Run `cargo doc --open` and explore the documentation for `serde_json`.

## Summary

Cargo is Rust's all-in-one build tool, package manager, test runner, and doc generator. Dependencies are declared in `Cargo.toml` with SemVer constraints. `Cargo.lock` pins exact versions for reproducibility. `serde` + `serde_json` handle JSON serialization with zero boilerplate via the `#[derive]` macro. Key commands to memorise: `cargo add`, `cargo build --release`, `cargo test`, `cargo clippy`, `cargo fmt`.
