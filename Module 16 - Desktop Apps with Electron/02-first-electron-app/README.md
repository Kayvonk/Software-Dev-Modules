# Your First Electron App

## What You'll Learn
- The structure of an Electron project
- What each file does in the main/renderer/preload architecture
- How to run an Electron app
- Security settings: contextIsolation, nodeIntegration, webSecurity
- How the main process and renderer process communicate through the preload

## Explanation

### Project Structure

```
16-02-first-electron-app/
├── main.ts          — Main process (Node.js entry point)
├── index.html       — Renderer process (the visible window)
├── style.css        — Styles for the renderer
├── tsconfig.json    — TypeScript compiler configuration
├── package.json     — Project metadata and scripts
└── dist/            — Compiled JavaScript (created by tsc)
    ├── main.js
    └── renderer.js
```

### What Each File Does

**`main.ts` — The Main Process**

This is where your app starts. Electron runs this file with Node.js — it has full access to the file system, OS APIs, and native Electron features. The main process:
- Creates `BrowserWindow` instances (each window is a renderer process)
- Sets security options (`contextIsolation`, `nodeIntegration`, `webSecurity`)
- Handles the app lifecycle (`app.whenReady`, `window-all-closed`, `activate`)
- Is the gatekeeper for all OS-level operations

**`index.html` — The Renderer Process**

The HTML file that gets loaded into the BrowserWindow. This runs inside Chromium — it's a web page. It has:
- No direct access to Node.js or the file system
- Access to all web APIs (DOM, fetch, localStorage, etc.)
- Access to `window.electronAPI` — the safe interface exposed by the preload script

**`style.css` — Styling**

Standard CSS. The CSS custom properties (`:root` variables) are the color palette used throughout all Electron lessons:
- `--color-primary: #55a0aa` — teal, used for nav background
- `--color-bg-dark: #333` — dark gray, used for page background
- `--color-bg-light: #bbb` — light gray, used for main content area
- `--color-hover: #cc0eee` — purple, used for hover states
- `--color-footer: #222` — near-black, used for footer

**`tsconfig.json` — Compiler Config**

Compiles TypeScript to CommonJS (Node.js format). The `outDir: ./dist` puts compiled files in `dist/`. `package.json` points `"main": "dist/main.js"` to the compiled output.

### How to Run

```bash
# 1. Install dependencies
npm install

# 2. Compile TypeScript to JavaScript
npm run build

# 3. Start the Electron app
npm start

# Or do both at once:
npm run dev
```

### The Main vs Renderer Process Distinction

This is the most important concept in Electron:

```
Main Process (main.ts)               Renderer Process (index.html)
─────────────────────                ─────────────────────────────
Runs: Node.js                        Runs: Chromium (web browser)
Access: File system, OS APIs         Access: DOM, Web APIs
Creates: BrowserWindow instances     Renders: HTML/CSS/JavaScript
Count: One per app                   Count: One per window
Communicates: via IPC                Communicates: via IPC + preload
```

**Why the separation?**

Security. Chromium is a complex piece of software that renders arbitrary web content. Keeping it sandboxed (no Node.js access) prevents any bug in the renderer from giving attackers access to the file system or OS. The preload script is the secure checkpoint — it decides exactly what the renderer is allowed to do.

### Security Settings Explained

```typescript
new BrowserWindow({
  webPreferences: {
    contextIsolation: true,  // REQUIRED — keeps Node.js and web contexts separate
    nodeIntegration: false,  // REQUIRED — never give the renderer full Node.js access
    webSecurity: true,       // REQUIRED — enforces same-origin policy (default)
    preload: path.join(__dirname, "preload.js"), // the secure bridge
  }
});
```

| Setting | Value | Why |
|---|---|---|
| `contextIsolation` | `true` | Prevents renderer JS from accessing Node.js globals |
| `nodeIntegration` | `false` | If `true`, any XSS = full OS compromise |
| `webSecurity` | `true` | Prevent cross-origin requests to local files |

## Key Concepts

- **BrowserWindow**: the Electron class that creates a native window with a web renderer
- **`app.whenReady()`**: Promise that resolves when Electron is initialized
- **`window-all-closed`**: event fired when the last window closes — quit on Windows/Linux
- **`activate`**: macOS event — dock icon clicked, recreate window if none exist
- **contextIsolation**: the security setting that makes the preload bridge necessary
- **preload script**: runs before the page, bridges main and renderer safely

## Try It

```bash
npm install && npm run build && npm start
```

1. Observe the version cards — the data came from Node.js via the preload bridge
2. Open DevTools: `View → Toggle Developer Tools` or `Ctrl+Shift+I`
3. In DevTools console, type `window.electronAPI` — see what's exposed
4. Try `require("fs")` in the console — it should fail (contextIsolation working)
5. Change the window size in `main.ts` (width/height) and re-run

## Summary

An Electron app has three file types: `main.ts` (Node.js entry point), `index.html` (the web UI), and an optional preload script (the secure bridge). The main process creates windows and handles OS operations. The renderer process shows the UI but is sandboxed — it can only call functions exposed through the preload's contextBridge. Always set `contextIsolation: true` and `nodeIntegration: false` — these two settings are the foundation of Electron security.
