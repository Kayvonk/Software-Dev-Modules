# IPC Communication

## What You'll Learn
- Why contextBridge exists and how it protects users
- The invoke/handle IPC pattern (request/response)
- How data flows from renderer → preload → main → back
- How to open native file dialogs from the renderer
- Type-safe IPC with TypeScript

## Explanation

### The IPC Flow

IPC (Inter-Process Communication) is how the renderer and main process exchange data. Electron provides two mechanisms:

**invoke/handle — Request/Response (preferred):**
```
Renderer          →  preload  →  Main Process
ipcRenderer.invoke  (bridge)     ipcMain.handle
      ↑                               ↓
      ←─────── returns a Promise ─────←
```

**send/on — Fire and Forget:**
```
Renderer          →  Main
ipcRenderer.send     ipcMain.on
(no response)
```

Use `invoke`/`handle` for most operations — it returns a Promise so you get the result and can handle errors properly.

### Why contextBridge Is Required

Without contextBridge (old, insecure way with `nodeIntegration: true`):
```typescript
// renderer.js — DANGEROUS — direct Node.js access in the browser context
const fs = require("fs"); // If XSS hits, attacker has full file system access
```

With contextBridge (modern, secure way):
```typescript
// preload.ts — runs in a privileged context
contextBridge.exposeInMainWorld("electronAPI", {
  readFile: () => ipcRenderer.invoke("read-file"),
  // The renderer gets a proxy to this function — not ipcRenderer itself
});

// renderer.ts — only has access to the specific functions we chose to expose
window.electronAPI.readFile(); // safe — goes through the controlled bridge
// require("fs")              // ReferenceError — Node.js not accessible
```

The contextBridge is not just a convenience — it is a **security boundary**. Even if malicious JavaScript is injected into the renderer (via a compromised npm package, XSS vulnerability, or injected script), it can only call the functions you explicitly chose to expose.

### The Three-File Architecture

```
┌─────────────────────────────────────────────────────┐
│ renderer.ts (web page)                              │
│   window.electronAPI.readFile()                     │
└─────────────────┬───────────────────────────────────┘
                  │ contextBridge — controlled bridge
┌─────────────────▼───────────────────────────────────┐
│ preload.ts (privileged bridge)                      │
│   ipcRenderer.invoke("read-file")                   │
└─────────────────┬───────────────────────────────────┘
                  │ IPC channel — process boundary
┌─────────────────▼───────────────────────────────────┐
│ main.ts (Node.js — full OS access)                  │
│   ipcMain.handle("read-file", async () => {         │
│     return await dialog.showOpenDialog(...)         │
│     return await fs.readFile(...)                   │
│   })                                                │
└─────────────────────────────────────────────────────┘
```

### Setting Up an IPC Channel

**Main process — register the handler:**
```typescript
import { ipcMain, dialog } from "electron";
import fs from "fs/promises";

ipcMain.handle("read-file", async (_event, filePath: string) => {
  // _event contains the WebContents that sent the message
  // You can verify the sender: _event.senderFrame.url
  const content = await fs.readFile(filePath, "utf-8");
  return content; // becomes the resolved value of invoke()
});
```

**Preload — expose via contextBridge:**
```typescript
import { contextBridge, ipcRenderer } from "electron";

contextBridge.exposeInMainWorld("electronAPI", {
  readFile: (path: string) => ipcRenderer.invoke("read-file", path),
});
```

**Renderer — call through the API:**
```typescript
const content = await window.electronAPI.readFile("/path/to/file");
```

### Never Expose Full Node.js APIs

Common security mistake — exposing too much:
```typescript
// WRONG — gives the renderer access to the entire ipcRenderer module
contextBridge.exposeInMainWorld("ipc", ipcRenderer);

// WRONG — gives the renderer access to arbitrary IPC channels
contextBridge.exposeInMainWorld("send", (channel, data) => {
  ipcRenderer.invoke(channel, data); // renderer can call ANY channel
});

// RIGHT — expose only specific, named functions
contextBridge.exposeInMainWorld("electronAPI", {
  readFile: () => ipcRenderer.invoke("read-file"),
  saveFile: (path, content) => ipcRenderer.invoke("save-file", path, content),
  // That's it — nothing else
});
```

### TypeScript Types for IPC

To get type safety in the renderer, declare `window.electronAPI` in the global scope:

```typescript
// In a global.d.ts file (shared between preload and renderer configs):
interface Window {
  electronAPI: {
    readFile(): Promise<{ filePath: string; content: string } | null>;
    saveFile(path: string | null, content: string): Promise<SaveResult>;
    getAppVersion(): Promise<VersionInfo>;
  };
}
```

## Key Concepts

- **contextBridge**: the security boundary — expose only what the renderer needs
- **ipcMain.handle**: registers a request handler in the main process
- **ipcRenderer.invoke**: sends a request and returns a Promise of the result
- **invoke/handle**: the request/response pattern — use this for most IPC
- **send/on**: fire-and-forget — use when you don't need a response
- **Channel names**: strings like "read-file", "save-file" — define them in one place

## Try It

```bash
npm install && npm run build && npm start
```

1. Click "Open File" — observe the native OS file dialog
2. Edit the file content and click "Save" — it saves back to the same path
3. Click "Save As" — observe the save dialog, creates a new file
4. Open DevTools and check the Network tab — there is no HTTP request (it's IPC!)
5. Try to call `require` in the DevTools console — observe the error

## Summary

IPC is the communication backbone of every Electron app. The renderer invokes named channels, the preload bridges those calls to ipcRenderer, and the main process handles them with full Node.js access. The contextBridge is not optional — it is the security mechanism that prevents a compromised renderer from gaining full OS access. Always expose the minimum necessary API surface through the preload, and never expose raw ipcRenderer or Node.js modules to the renderer.
