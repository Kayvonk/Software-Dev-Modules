// modules-and-visibility: demonstrates Rust's module system
//
// Rust modules enforce encapsulation at the language level.
// Items are PRIVATE by default — you must explicitly opt into `pub`.
// This is the opposite of most languages where everything is public by default.

// ── Inline module: math ──────────────────────────────────────────────────────
// Defined directly inside this file with `mod name { ... }`
mod math {
    // pub makes this function visible outside the module
    pub fn add(a: i32, b: i32) -> i32 {
        a + b
    }

    pub fn subtract(a: i32, b: i32) -> i32 {
        a - b
    }

    // No `pub` — private to this module only
    fn internal_helper() -> &'static str {
        "you cannot call this from outside math"
    }

    // Nested module — geometry is private to math unless pub
    pub mod geometry {
        pub fn circle_area(radius: f64) -> f64 {
            std::f64::consts::PI * radius * radius
        }

        pub fn rectangle_area(w: f64, h: f64) -> f64 {
            w * h
        }

        // super:: refers to the parent module (math)
        pub fn describe_helper() -> &'static str {
            // We can call math::internal_helper via super::
            super::internal_helper()
        }
    }
}

// ── Inline module: auth ──────────────────────────────────────────────────────
mod auth {
    // pub(crate) — visible anywhere in this crate, but not to external crates
    pub(crate) struct Session {
        pub user_id: u32,
        pub token: String,
        // private field — only auth module code can set this
        expires_at: u64,
    }

    impl Session {
        pub fn new(user_id: u32) -> Self {
            Session {
                user_id,
                token: format!("tok_{user_id}_abc123"),
                expires_at: 9999999999,
            }
        }

        pub fn is_valid(&self) -> bool {
            // Pretend we check the clock
            self.expires_at > 0
        }

        // Public getter for the private field — controlled access
        pub fn expires_at(&self) -> u64 {
            self.expires_at
        }
    }

    pub fn validate_password(plain: &str, hash: &str) -> bool {
        // Real code would use bcrypt/argon2 — simplified here
        plain == hash
    }
}

// ── Inline module: messaging ─────────────────────────────────────────────────
mod messaging {
    // pub use re-exports an item from a sub-module at this module's level
    // Callers write `messaging::Message` instead of `messaging::types::Message`
    pub use self::types::Message;
    pub use self::types::MessageKind;

    mod types {
        #[derive(Debug)]
        pub struct Message {
            pub author: String,
            pub content: String,
            pub kind: MessageKind,
        }

        #[derive(Debug)]
        pub enum MessageKind {
            Text,
            Image,
            System,
        }
    }

    pub fn format_message(msg: &Message) -> String {
        match msg.kind {
            MessageKind::Text   => format!("[{}]: {}", msg.author, msg.content),
            MessageKind::Image  => format!("[{}] sent an image: {}", msg.author, msg.content),
            MessageKind::System => format!("*** {} ***", msg.content),
        }
    }
}

// ── use statements ───────────────────────────────────────────────────────────
// Bring items into scope so we don't need full paths everywhere
use math::geometry;
use messaging::{Message, MessageKind};

fn main() {
    // ── Calling functions from the math module ───────────────────────────────
    println!("=== Math Module ===");
    let sum = math::add(10, 5);          // full path
    let diff = math::subtract(10, 5);
    println!("10 + 5 = {sum}");
    println!("10 - 5 = {diff}");

    // Using the `geometry` module via `use` alias
    let area = geometry::circle_area(3.0);
    println!("Circle area (r=3): {area:.4}");
    println!("Rectangle area (4x6): {}", geometry::rectangle_area(4.0, 6.0));

    // ── auth module ──────────────────────────────────────────────────────────
    println!("\n=== Auth Module ===");
    let session = auth::Session::new(42);
    println!("Session token: {}", session.token);
    println!("Session valid: {}", session.is_valid());
    println!("Expires at: {}", session.expires_at());
    // session.expires_at = 0; // ERROR: field `expires_at` is private

    let password_ok = auth::validate_password("hunter2", "hunter2");
    println!("Password match: {password_ok}");

    // ── messaging module with pub use re-exports ─────────────────────────────
    println!("\n=== Messaging Module ===");
    // Message and MessageKind brought in via `use messaging::{...}` above
    let msg1 = Message {
        author: "alice".to_string(),
        content: "Hello, world!".to_string(),
        kind: MessageKind::Text,
    };
    let msg2 = Message {
        author: "system".to_string(),
        content: "alice joined the channel".to_string(),
        kind: MessageKind::System,
    };

    println!("{}", messaging::format_message(&msg1));
    println!("{}", messaging::format_message(&msg2));

    // ── crate:: path — absolute path from crate root ─────────────────────────
    // Inside any module, `crate::` refers to the top-level of this crate.
    // Example (would be written inside a nested module):
    //   use crate::math::add;  -- always refers to the crate root

    println!("\n=== Module Organisation Summary ===");
    println!("math::add         — full path");
    println!("geometry::circle  — via `use math::geometry`");
    println!("super::fn         — parent module (used inside nested modules)");
    println!("crate::module     — absolute path from crate root");
    println!("pub use           — re-export to flatten module hierarchy");

    // Exercise: Add a `permissions` module with a `Role` enum (Admin, Moderator, Member)
    // and a function `can_delete_message(role: &Role) -> bool`.
    // Make Role pub but keep the permission logic private. Re-export Role with pub use.
}
