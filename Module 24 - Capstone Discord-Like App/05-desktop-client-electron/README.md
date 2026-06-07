# Capstone Lesson 05 — Desktop Client with Electron

## What You'll Build
The Electron desktop client that connects to the chat API — a Discord-like UI with channel list and real-time messaging.

---

## Setup

```bash
cd client/
npm install
npm run build     # compiles TypeScript
npm start         # launches the Electron app
```

Make sure the backend server is running first (Lesson 04).

---

## Architecture

```
Main Process (main.ts / Node.js)
  ├── Creates the BrowserWindow
  ├── Handles IPC from renderer
  └── Manages native OS features

Preload Script (preload.ts)
  └── Exposes safe API to renderer via contextBridge

Renderer Process (app.ts / Chromium)
  ├── Renders the HTML/CSS UI
  ├── Calls window.api.* (via preload)
  └── Manages WebSocket connection
```

---

## UI Layout

```
┌─────────────────────────────────────────────────────┐
│  ChatApp                                             │
├────────────┬────────────────────────────────────────┤
│ CHANNELS   │ #general                               │
│            │                                        │
│ # general  │  alice: Hello everyone!                │
│ # tech     │  bob:   Hey Alice!                     │
│ # off-topic│  alice: How's it going?                │
│            │                                        │
│            │                                        │
│            ├────────────────────────────────────────┤
│            │ Message #general...          [Send]    │
└────────────┴────────────────────────────────────────┘
```

---

## Expected Output

The app opens a window with:
- Left sidebar showing channels
- Click a channel → loads message history
- Type a message and press Enter or click Send
- Messages from other users appear in real time (WebSocket)
