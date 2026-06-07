# Modules and Visibility

## What You'll Learn
- How Rust's module system organises code
- The difference between `pub`, `pub(crate)`, `pub(super)`, and private
- How to write inline modules and file-based modules
- `use` statements, path syntax (`crate::`, `super::`, `self::`)
- The `pub use` re-export pattern for clean public APIs

## Explanation

Rust's module system is the mechanism by which code is organised and encapsulation is enforced. Unlike many languages where you rely on convention ("don't touch `_private`"), Rust enforces visibility at compile time. If an item is not marked `pub`, it cannot be accessed from outside its module — the compiler refuses.

This means: **if code compiles, you haven't accidentally exposed internal details.**

A crate is the top-level compilation unit. Inside a crate you declare modules with `mod`. Modules can be inline (written in the same file) or file-based (Rust loads `src/module_name.rs` or `src/module_name/mod.rs`).

## Key Concepts

### Visibility modifiers

```rust
pub struct Foo { ... }           // visible everywhere
pub(crate) struct Bar { ... }    // visible anywhere in this crate
pub(super) fn baz() { ... }      // visible in parent module only
fn internal() { ... }            // private — default, no keyword needed
```

### Inline modules

```rust
mod math {
    pub fn add(a: i32, b: i32) -> i32 { a + b }

    fn secret() -> i32 { 42 }  // only math can call this

    pub mod geometry {
        // super:: = parent module (math)
        pub fn something() { super::secret(); } // OK — same crate, child can reach parent
    }
}
```

### File-based modules

Given this file structure:
```
src/
  main.rs          ← declares `mod auth;` and `mod messaging;`
  auth.rs          ← contains auth module content
  messaging/
    mod.rs         ← contains messaging module content
    types.rs       ← sub-module, declared in mod.rs
```

`main.rs` declares the modules:
```rust
mod auth;        // Rust loads src/auth.rs
mod messaging;   // Rust loads src/messaging/mod.rs
```

### use statements and paths

```rust
// Absolute — from crate root
use crate::math::geometry::circle_area;

// Relative — from current module
use self::types::Message;
use super::validate; // from parent module

// Rename on import
use std::collections::HashMap as Map;

// Glob import (use sparingly — hides where names come from)
use math::geometry::*;

// Multiple items from one path
use messaging::{Message, MessageKind, format_message};
```

### pub use — re-exporting

```rust
mod messaging {
    pub use self::types::Message;   // callers see messaging::Message
    pub use self::types::Kind;

    mod types {                     // private module
        pub struct Message { ... }
        pub enum Kind { ... }
    }
}

// Caller never needs to know about the internal types module:
use my_crate::messaging::Message;  // clean!
```

This is how library crates build ergonomic public APIs while keeping their internal structure private.

### Rust's module system enforces encapsulation

Only `pub` items escape a module. Everything else — structs, functions, constants, inner modules — is private by default. The compiler checks this at build time, not at runtime.

```rust
mod auth {
    pub struct Session {
        pub token: String,
        expires_at: u64,   // private field
    }
}

// In main:
let s = auth::Session { token: "x".into(), expires_at: 0 };
//                                          ^^^^^^^^^^^ ERROR: private field
```

### Common patterns

```rust
// Struct with private fields + public constructor (common in library design)
pub struct Config {
    host: String,
    port: u16,
}

impl Config {
    pub fn new(host: impl Into<String>, port: u16) -> Self {
        Config { host: host.into(), port }
    }
    pub fn host(&self) -> &str { &self.host }
    pub fn port(&self) -> u16  { self.port }
}
```

## Common Mistakes

**1. Forgetting `pub` on a struct field**
Even if the struct is `pub`, each field is private by default.

**2. Trying to use `super::` to escape the crate**
`super::` only goes up one module level within the same crate.

**3. Circular modules**
A module cannot declare another module that tries to declare it back. Organise as a tree.

**4. Shadowing names with glob imports**
`use some_module::*` can silently shadow names from an earlier import. Prefer explicit imports.

## Try It

1. Create a `permissions` inline module with a `pub enum Role { Admin, Moderator, Member }`. Write a private function `can_manage_channels(role: &Role) -> bool` (Admin/Moderator = true). Expose it via a `pub fn check_permission` wrapper.
2. Add a nested `audit` module inside `permissions` that logs permission checks. Use `super::can_manage_channels` from inside `audit`.
3. Re-export `Role` from the top-level with `pub use permissions::Role;` so callers don't need the full path.
4. Move the `math` module into its own file `src/math.rs`. Verify it compiles with just `mod math;` in `main.rs`.

## Summary

Rust's module system makes private the default and public the exception — the compiler enforces this, not convention. Inline modules are great for small helpers; file-based modules keep larger codebases navigable. `use` brings paths into scope. `pub use` re-exports items to flatten your public API. `crate::` gives absolute paths; `super::` and `self::` give relative paths. If it compiles, the visibility rules have been satisfied.
