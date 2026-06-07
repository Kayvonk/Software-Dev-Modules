// 16-03: IPC Communication — Main Process
// IPC (Inter-Process Communication) is how the renderer talks to the main process.
// Pattern: renderer calls ipcRenderer.invoke('channel', args)
//          main handles with ipcMain.handle('channel', async (event, args) => result)
//
// This is the ONLY way to do file system operations — the renderer cannot
// access fs directly. Everything must go through the main process.

import { app, BrowserWindow, ipcMain, dialog } from "electron";
import fs from "fs/promises";
import path from "path";

let mainWindow: BrowserWindow | null = null;

function createWindow(): void {
  mainWindow = new BrowserWindow({
    width: 900,
    height: 650,
    title: "IPC File Editor",
    webPreferences: {
      contextIsolation: true,
      nodeIntegration: false,
      preload: path.join(__dirname, "preload.js"),
    },
  });

  mainWindow.loadFile(path.join(__dirname, "..", "index.html"));

  mainWindow.on("closed", () => {
    mainWindow = null;
  });
}

// ─── IPC Handler: read-file ───────────────────────────────────────────────────
// The renderer calls: window.electronAPI.readFile()
// This opens a file dialog and returns the file's contents.
//
// ipcMain.handle is the request/response pattern (invoke/handle).
// The return value of the handler is the resolved value of the renderer's invoke call.

ipcMain.handle("read-file", async () => {
  if (!mainWindow) return null;

  // Open a file picker dialog (native OS dialog)
  const result = await dialog.showOpenDialog(mainWindow, {
    title: "Open a file",
    filters: [
      { name: "Text Files", extensions: ["txt", "md", "ts", "js", "json", "html", "css"] },
      { name: "All Files", extensions: ["*"] },
    ],
    properties: ["openFile"], // one file at a time
  });

  // User cancelled
  if (result.canceled || result.filePaths.length === 0) {
    return null;
  }

  const filePath = result.filePaths[0];

  try {
    // Read the file content — fs.promises (Node.js API — not available in renderer)
    const content = await fs.readFile(filePath, "utf-8");
    return { filePath, content };
  } catch (error) {
    const message = error instanceof Error ? error.message : "Unknown error";
    throw new Error(`Failed to read file: ${message}`);
  }
});

// ─── IPC Handler: save-file ───────────────────────────────────────────────────
// The renderer calls: window.electronAPI.saveFile(filePath, content)
// If filePath is null, shows a save dialog first.

ipcMain.handle("save-file", async (_event, filePath: string | null, content: string) => {
  if (!mainWindow) return { success: false, error: "No window" };

  let targetPath = filePath;

  // If no path provided (new file), show a save dialog
  if (!targetPath) {
    const result = await dialog.showSaveDialog(mainWindow, {
      title: "Save file",
      defaultPath: "untitled.txt",
      filters: [
        { name: "Text Files", extensions: ["txt", "md"] },
        { name: "All Files", extensions: ["*"] },
      ],
    });

    if (result.canceled || !result.filePath) {
      return { success: false, cancelled: true };
    }

    targetPath = result.filePath;
  }

  try {
    await fs.writeFile(targetPath, content, "utf-8");
    return { success: true, filePath: targetPath };
  } catch (error) {
    const message = error instanceof Error ? error.message : "Unknown error";
    return { success: false, error: `Failed to save: ${message}` };
  }
});

// ─── IPC Handler: get-app-version ─────────────────────────────────────────────
// The renderer calls: window.electronAPI.getAppVersion()
// Returns version info from the main process (Node.js has this info).

ipcMain.handle("get-app-version", () => {
  return {
    app: app.getVersion(),
    electron: process.versions.electron,
    node: process.versions.node,
    chrome: process.versions.chrome,
    platform: process.platform,
  };
});

// ─── App Lifecycle ────────────────────────────────────────────────────────────
app.whenReady().then(() => {
  createWindow();

  app.on("activate", () => {
    if (BrowserWindow.getAllWindows().length === 0) {
      createWindow();
    }
  });
});

app.on("window-all-closed", () => {
  if (process.platform !== "darwin") {
    app.quit();
  }
});
