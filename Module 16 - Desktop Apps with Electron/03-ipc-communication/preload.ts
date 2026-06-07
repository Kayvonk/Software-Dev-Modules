// 16-03: IPC Communication — Preload Script
// The preload script is the ONLY file that can talk to both worlds:
//   - It has access to Electron's ipcRenderer (limited Node.js)
//   - It runs in the renderer's context (has access to the DOM/window)
//
// contextBridge.exposeInMainWorld() safely exposes a specific, limited API
// to the renderer. The renderer can ONLY call what we expose here.
// It cannot access ipcRenderer directly, or any other Node.js API.

import { contextBridge, ipcRenderer } from "electron";

// ─── Type Definitions ─────────────────────────────────────────────────────────
// Define the shape of the data returned by IPC handlers.
// These types are not available in the renderer — they exist only in this preload.

interface ReadFileResult {
  filePath: string;
  content: string;
}

interface SaveFileResult {
  success: boolean;
  filePath?: string;
  cancelled?: boolean;
  error?: string;
}

interface AppVersionInfo {
  app: string;
  electron: string;
  node: string;
  chrome: string;
  platform: string;
}

// ─── Expose the Safe API via contextBridge ────────────────────────────────────
// exposeInMainWorld(name, api) makes `window.electronAPI` available in the renderer.
// The name must be a string. The API object can contain functions, strings, numbers.
// Functions in the API are proxies — the renderer can call them but cannot
// access ipcRenderer or any Node.js modules directly.

contextBridge.exposeInMainWorld("electronAPI", {
  // Read a file — opens native file dialog, returns path + content
  readFile: (): Promise<ReadFileResult | null> => {
    return ipcRenderer.invoke("read-file");
  },

  // Save a file — pass null for filePath to show a save dialog
  saveFile: (filePath: string | null, content: string): Promise<SaveFileResult> => {
    return ipcRenderer.invoke("save-file", filePath, content);
  },

  // Get version info from the main process
  getAppVersion: (): Promise<AppVersionInfo> => {
    return ipcRenderer.invoke("get-app-version");
  },
});

// ─── TypeScript: Augment the Window type ──────────────────────────────────────
// This block runs at type-check time only (it's a declaration, not runtime code).
// It tells TypeScript about `window.electronAPI` so the renderer gets type safety.
// In a real project, put this in a separate `global.d.ts` file and share it
// between the preload and renderer TypeScript configurations.
declare global {
  interface Window {
    electronAPI: {
      readFile(): Promise<ReadFileResult | null>;
      saveFile(filePath: string | null, content: string): Promise<SaveFileResult>;
      getAppVersion(): Promise<AppVersionInfo>;
    };
  }
}
