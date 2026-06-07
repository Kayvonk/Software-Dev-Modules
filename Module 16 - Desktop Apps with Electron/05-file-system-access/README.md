# File System Access in Electron

## What You'll Learn
- Why file operations belong in the main process (Electron's security model)
- Using IPC to bridge renderer requests to main-process file operations
- The `fs.promises` API for async file operations
- Watching for live file changes with `chokidar`
- Displaying directory contents in the renderer

## Explanation

In Electron, the **renderer process** runs in a sandboxed Chromium context — the same security model as a web page. By default, it cannot access the file system directly. File operations must go through the **main process**, which has full Node.js access.

This is intentional: if the renderer could freely access files, any malicious code injected through an XSS vulnerability could read your SSH keys. The IPC (Inter-Process Communication) bridge is the controlled gateway.

The pattern is:
```
Renderer            Main Process
(UI code)           (Node.js code)
    │── ipcRenderer.invoke("read-file", path) ──▶│
    │                                             │ fs.readFile(path)
    │◀──────────────── return content ────────────│
```

## Key Concepts

### Why file access goes through the main process

Chromium's renderer process operates under the same security restrictions as a browser tab:
- No direct access to `fs`, `path`, or other Node.js built-ins
- `contextIsolation: true` (default since Electron 12) prevents renderer code from accessing Node APIs
- The preload script is the only bridge — it runs with Node access but exposes only what you explicitly allow

This sandboxing means:
- A React/Vue component cannot call `fs.readFile()` directly
- Even if an attacker injects script into the renderer, they cannot read arbitrary files
- The main process can validate and sanitise all file paths before accessing them

### IPC for file operations

**Main process** (`main.ts`):
```typescript
import { ipcMain } from 'electron';
import * as fs from 'fs/promises';
import * as path from 'path';

// Handle renderer requests
ipcMain.handle('read-file', async (event, filePath: string) => {
    // Validate the path — prevent directory traversal attacks
    const resolved = path.resolve(filePath);
    const content = await fs.readFile(resolved, 'utf-8');
    return content;
});

ipcMain.handle('write-file', async (event, filePath: string, content: string) => {
    await fs.writeFile(filePath, content, 'utf-8');
    return { success: true };
});

ipcMain.handle('list-directory', async (event, dirPath: string) => {
    const entries = await fs.readdir(dirPath, { withFileTypes: true });
    return entries.map(e => ({
        name: e.name,
        isDirectory: e.isDirectory(),
        path: path.join(dirPath, e.name),
    }));
});
```

**Preload script** (`preload.ts`):
```typescript
import { contextBridge, ipcRenderer } from 'electron';

// Expose a safe, typed API to the renderer
contextBridge.exposeInMainWorld('fileSystem', {
    readFile:       (path: string)                    => ipcRenderer.invoke('read-file', path),
    writeFile:      (path: string, content: string)   => ipcRenderer.invoke('write-file', path, content),
    listDirectory:  (path: string)                    => ipcRenderer.invoke('list-directory', path),
    watchDirectory: (path: string, callback: Function) => ipcRenderer.invoke('watch-directory', path),
});
```

**Renderer** (React/Vue/plain HTML):
```typescript
// TypeScript type augmentation for the exposed API
declare global {
    interface Window {
        fileSystem: {
            readFile:      (path: string) => Promise<string>;
            writeFile:     (path: string, content: string) => Promise<{ success: boolean }>;
            listDirectory: (path: string) => Promise<DirEntry[]>;
        };
    }
}

// Usage in renderer code (e.g., a React component)
async function loadFile(filePath: string) {
    const content = await window.fileSystem.readFile(filePath);
    setFileContent(content);
}
```

### fs.promises API

```typescript
import * as fs from 'fs/promises';

// Read file as string
const text = await fs.readFile('notes.txt', 'utf-8');

// Write file (creates or overwrites)
await fs.writeFile('notes.txt', 'Hello!', 'utf-8');

// Append
await fs.appendFile('log.txt', `${new Date().toISOString()} - event\n`);

// Check existence
async function exists(filePath: string): Promise<boolean> {
    try {
        await fs.access(filePath);
        return true;
    } catch {
        return false;
    }
}

// Copy, rename, delete
await fs.copyFile('src.txt', 'dst.txt');
await fs.rename('old.txt', 'new.txt');
await fs.unlink('temp.txt');

// Directory operations
await fs.mkdir('new-folder', { recursive: true }); // recursive = no error if exists
const entries = await fs.readdir('.', { withFileTypes: true });
await fs.rm('folder', { recursive: true, force: true });

// File metadata
const stats = await fs.stat('notes.txt');
console.log(stats.size, stats.mtime, stats.isDirectory());

// Read directory recursively (Node 18+)
for await (const entry of await fs.opendir('.')) {
    console.log(entry.name);
}
```

### chokidar — file watching

The built-in `fs.watch` is unreliable (especially on macOS). `chokidar` is the standard solution.

```bash
npm install chokidar
npm install --save-dev @types/chokidar
```

```typescript
import chokidar from 'chokidar';

// Watch a directory
const watcher = chokidar.watch('/path/to/watch', {
    ignored:        /(^|[\/\\])\../,  // ignore dotfiles
    persistent:     true,
    ignoreInitial:  false,            // fire 'add' events for existing files on start
    depth:          2,                // how deep to recurse
    awaitWriteFinish: {               // wait for file write to complete before emitting
        stabilityThreshold: 200,
        pollInterval: 100
    },
});

watcher
    .on('add',    path => console.log(`File added: ${path}`))
    .on('change', path => console.log(`File changed: ${path}`))
    .on('unlink', path => console.log(`File removed: ${path}`))
    .on('addDir', path => console.log(`Directory added: ${path}`))
    .on('unlinkDir', path => console.log(`Directory removed: ${path}`))
    .on('error',  error => console.error(`Watcher error: ${error}`))
    .on('ready',  () => console.log('Initial scan complete'));

// Stop watching
await watcher.close();
```

Send file change events to the renderer via IPC:
```typescript
// In main process — push events to renderer
watcher.on('change', (filePath) => {
    mainWindow.webContents.send('file-changed', { path: filePath });
});

// In renderer — listen for pushed events
ipcRenderer.on('file-changed', (event, { path }) => {
    console.log(`File changed: ${path}`);
    reloadFileContents(path);
});
```

### Displaying directory contents in the renderer

```typescript
// Renderer component (pseudocode — works with any framework)
interface DirEntry {
    name: string;
    isDirectory: boolean;
    path: string;
}

async function renderDirectory(dirPath: string) {
    const entries = await window.fileSystem.listDirectory(dirPath);

    // Sort: directories first, then files, both alphabetically
    entries.sort((a, b) => {
        if (a.isDirectory !== b.isDirectory) return a.isDirectory ? -1 : 1;
        return a.name.localeCompare(b.name);
    });

    const container = document.getElementById('file-list')!;
    container.innerHTML = '';

    for (const entry of entries) {
        const item = document.createElement('div');
        item.className = entry.isDirectory ? 'directory' : 'file';
        item.textContent = (entry.isDirectory ? '📁 ' : '📄 ') + entry.name;
        item.addEventListener('click', () => {
            if (entry.isDirectory) renderDirectory(entry.path);
            else loadFileContent(entry.path);
        });
        container.appendChild(item);
    }
}
```

### Show file/directory picker dialogs

Use Electron's built-in `dialog` module — these are native OS dialogs:

```typescript
// Main process
import { dialog } from 'electron';

ipcMain.handle('open-file-dialog', async () => {
    const result = await dialog.showOpenDialog({
        properties: ['openFile'],
        filters: [
            { name: 'Text Files', extensions: ['txt', 'md'] },
            { name: 'All Files',  extensions: ['*'] },
        ],
    });
    return result.canceled ? null : result.filePaths[0];
});

ipcMain.handle('open-directory-dialog', async () => {
    const result = await dialog.showOpenDialog({
        properties: ['openDirectory'],
    });
    return result.canceled ? null : result.filePaths[0];
});

ipcMain.handle('save-file-dialog', async (_, defaultName: string) => {
    const result = await dialog.showSaveDialog({
        defaultPath: defaultName,
        filters: [{ name: 'Text', extensions: ['txt'] }],
    });
    return result.canceled ? null : result.filePath;
});
```

## Common Mistakes

**1. Calling `fs` directly in the renderer**
Even with `nodeIntegration: true` (deprecated), this bypasses security. Always use IPC.

**2. Not validating file paths in the main process**
A renderer can send any string. Validate and sanitise:
```typescript
// Prevent directory traversal
const safeBase = '/allowed/directory';
const resolved = path.resolve(safeBase, userProvidedPath);
if (!resolved.startsWith(safeBase)) throw new Error('Path traversal detected');
```

**3. Using `fs.watch` instead of chokidar**
`fs.watch` doesn't work reliably on macOS (network drives, some editors trigger no events).

**4. Forgetting `awaitWriteFinish` in chokidar**
Many editors (VS Code, vim) write files in stages. Without `awaitWriteFinish`, you get events for incomplete writes.

**5. Exposing the entire `fs` module via contextBridge**
Only expose specific operations you need. Exposing `fs` wholesale defeats the security model.

## Try It

1. Build an IPC file reader: add a button in the renderer that opens a file dialog, reads the selected file, and displays its content in a `<textarea>`.
2. Create a directory browser: render a tree view of the user's Documents folder. Clicking a folder expands it; clicking a file shows its content.
3. Add `chokidar` to watch the Documents folder. When any `.txt` file changes, show a notification in the renderer UI (not a system notification — just a banner in the app).
4. Implement a simple notepad: open a file, edit it in a `<textarea>`, save with Cmd/Ctrl+S using the keyboard shortcut registered in the main process.

## Summary

File access in Electron flows through the main process because the renderer is sandboxed like a browser. `ipcMain.handle` / `ipcRenderer.invoke` create the async bridge. `contextBridge.exposeInMainWorld` is the secure way to give the renderer typed access to specific operations. `fs.promises` provides a clean async API for all file and directory operations. `chokidar` is the reliable cross-platform solution for watching file changes. Always validate paths in the main process before acting on them.
