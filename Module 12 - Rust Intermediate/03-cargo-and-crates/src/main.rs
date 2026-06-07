// cargo-and-crates: demonstrates using serde for JSON serialization/deserialization
// serde = "Serialize/Deserialize" — the most popular Rust serialization crate
// serde_json handles the JSON format specifically

use serde::{Deserialize, Serialize};
use std::fs;

// #[derive(Serialize, Deserialize)] lets serde auto-generate
// the code to convert this struct to/from JSON.
// Without the derive macro you would write hundreds of lines by hand.
#[derive(Debug, Serialize, Deserialize)]
struct User {
    id: u32,
    username: String,
    email: String,
    is_online: bool,
    // serde attribute: use "avatarUrl" in JSON, "avatar_url" in Rust
    #[serde(rename = "avatarUrl")]
    avatar_url: Option<String>,
}

fn main() {
    // ── 1. Create a User struct ──────────────────────────────────────────────
    let user = User {
        id: 1,
        username: String::from("alice"),
        email: String::from("alice@example.com"),
        is_online: true,
        avatar_url: Some(String::from("https://cdn.example.com/alice.png")),
    };
    println!("Original struct:\n{user:#?}\n");

    // ── 2. Serialize to a JSON string ────────────────────────────────────────
    // serde_json::to_string_pretty produces indented JSON
    let json_string = serde_json::to_string_pretty(&user)
        .expect("Failed to serialize User to JSON");
    println!("Serialized JSON:\n{json_string}\n");

    // ── 3. Deserialize from a JSON string ───────────────────────────────────
    // The type annotation on `decoded` tells serde what to deserialize into
    let json_input = r#"
        {
            "id": 2,
            "username": "bob",
            "email": "bob@example.com",
            "is_online": false,
            "avatarUrl": null
        }
    "#;

    let decoded: User = serde_json::from_str(json_input)
        .expect("Failed to deserialize JSON into User");
    println!("Deserialized from JSON string:\n{decoded:#?}\n");

    // ── 4. Serialize a Vec of users ──────────────────────────────────────────
    let users = vec![
        User {
            id: 3,
            username: "carol".to_string(),
            email: "carol@example.com".to_string(),
            is_online: true,
            avatar_url: None,
        },
        User {
            id: 4,
            username: "dave".to_string(),
            email: "dave@example.com".to_string(),
            is_online: false,
            avatar_url: Some("https://cdn.example.com/dave.png".to_string()),
        },
    ];

    let users_json = serde_json::to_string_pretty(&users)
        .expect("Failed to serialize Vec<User>");
    println!("Multiple users as JSON:\n{users_json}\n");

    // ── 5. Serialize to a file ───────────────────────────────────────────────
    let file_path = "users.json";
    fs::write(file_path, &users_json)
        .expect("Failed to write users.json");
    println!("Written to {file_path}");

    // ── 6. Read back from the file and deserialize ───────────────────────────
    let file_contents = fs::read_to_string(file_path)
        .expect("Failed to read users.json");
    let loaded_users: Vec<User> = serde_json::from_str(&file_contents)
        .expect("Failed to parse users.json");
    println!("Loaded {} users from file", loaded_users.len());
    for u in &loaded_users {
        println!("  - {} ({})", u.username, u.email);
    }

    // ── 7. Work with serde_json::Value for dynamic / unknown JSON ────────────
    // When you don't know the schema ahead of time, use Value
    let dynamic: serde_json::Value = serde_json::from_str(json_input)
        .expect("Failed to parse as Value");
    // Access fields with [] — returns Value::Null if missing
    println!("\nDynamic access: username = {}", dynamic["username"]);
    println!("Dynamic access: id = {}", dynamic["id"]);
}
