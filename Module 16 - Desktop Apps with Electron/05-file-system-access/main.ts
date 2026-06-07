// 16-05: File System Access
// The main process is the only place where Node.js file system APIs are available.
// The renderer must request file operations via IPC — never directly.
// This lesson builds a basic file explorer with directory listing and file viewing.

import { app, BrowserWindow, ipcMain, dialog } from "electron";
import fs from "fs/promises";
import fsSync from "fs";
import path from "path";

let mainWindow: BrowserWindow | null = null;

// ─── Types ────────────────────────────────────────────────────────────────────
interface FileEntry {
  name: string;
  path: string;
  isDirectory: boolean;
  size: number;
  modified: string; // ISO date string
}

interface FileContent {
  path: string;
  content: string;
  encoding: "utf-8";
}

interface WriteResult {
  success: boolean;
  error?: string;
}

// ─── IPC Handler: list-directory ──────────────────────────────────────────────
// Returns a listing of files and folders in a directory.
// If no path provided, opens a folder picker dialog.

ipcMain.handle("list-directory", async (_event, dirPath?: string): Promise<FileEntry[] | null> => {
  let targetPath = dirPath;

  if (!targetPath) {
    if (!mainWindow) return null;

    const result = await dialog.showOpenDialog(mainWindow, {
      title: "Select a folder to explore",
      properties: ["openDirectory"],
    });

    if (result.canceled || result.filePaths.length === 0) return null;
    targetPath = result.filePaths[0];
  }

  try {
    const entries = await fs.readdir(targetPath, { withFileTypes: true });

    const fileEntries: FileEntry[] = await Promise.all(
      entries.map(async (entry): Promise<FileEntry> => {
        const fullPath = path.join(targetPath!, entry.name);
        let size = 0;
        let modified = new Date().toISOString();

        try {
          const stats = await fs.stat(fullPath);
          size = stats.size;
          modified = stats.mtime.toISOString();
        } catch {
          // Ignore stat errors (permissions, etc.)
        }

        return {
          name: entry.name,
          path: fullPath,
          isDirectory: entry.isDirectory(),
          size,
          modified,
        };
      })
    );

    // Sort: directories first, then files, both alphabetically
    return fileEntries.sort((a, b) => {
      if (a.isDirectory !== b.isDirectory) {
        return a.isDirectory ? -1 : 1;
      }
      return a.name.localeCompare(b.name);
    });
  } catch (error) {
    const message = error instanceof Error ? error.message : "Unknown error";
    throw new Error(`Cannot read directory: ${message}`);
  }
});

// ─── IPC Handler: read-file ───────────────────────────────────────────────────
// Reads a file's contents. Enforces a size limit for safety.
// Returns null for binary files (won't try to read images, executables, etc.).

const MAX_FILE_SIZE = 5 * 1024 * 1024; // 5MB limit

const TEXT_EXTENSIONS = new Set([
  "txt", "md", "ts", "js", "tsx", "jsx", "json", "html", "css",
  "scss", "yaml", "yml", "toml", "xml", "svg", "sh", "py",
  "rb", "go", "rs", "java", "c", "cpp", "h", "cs", "php",
  "sql", "env", "gitignore", "dockerfile", "conf", "log",
]);

ipcMain.handle("read-file", async (_event, filePath: string): Promise<FileContent | null> => {
  try {
    const stats = await fs.stat(filePath);

    if (stats.size > MAX_FILE_SIZE) {
      throw new Error(`File too large (${(stats.size / 1024 / 1024).toFixed(1)} MB). Maximum: 5 MB`);
    }

    // Check if this looks like a text file
    const ext = path.extname(filePath).slice(1).toLowerCase();
    if (!TEXT_EXTENSIONS.has(ext) && ext !== "") {
      throw new Error(`Binary file type (.${ext}) — cannot display as text`);
    }

    const content = await fs.readFile(filePath, "utf-8");
    return { path: filePath, content, encoding: "utf-8" };
  } catch (error) {
    const message = error instanceof Error ? error.message : "Unknown error";
    throw new Error(`Cannot read file: ${message}`);
  }
});

// ─── IPC Handler: write-file ─────────────────────────────────────────────────
// Writes content to a file. Creates the file if it doesn't exist.

ipcMain.handle("write-file", async (_event, filePath: string, content: string): Promise<WriteResult> => {
  try {
    await fs.writeFile(filePath, content, "utf-8");
    return { success: true };
  } catch (error) {
    const message = error instanceof Error ? error.message : "Unknown error";
    return { success: false, error: message };
  }
});

// ─── IPC Handler: watch-directory ────────────────────────────────────────────
// Sets up a file system watcher on a directory.
// When files change, sends an event to the renderer.

const watchers = new Map<string, fsSync.FSWatcher>();

ipcMain.handle("watch-directory", (_event, dirPath: string): boolean => {
  if (watchers.has(dirPath)) return true; // already watching

  try {
    const watcher = fsSync.watch(
      dirPath,
      { recursive: false }, // don't watch subdirectories
      (eventType, filename) => {
        // Send change notification to all renderer windows
        mainWindow?.webContents.send("directory-changed", {
          dirPath,
          eventType,   // "rename" or "change"
          filename,
        });
      }
    );

    watchers.set(dirPath, watcher);
    return true;
  } catch (error) {
    console.error("Failed to watch directory:", error);
    return false;
  }
});

ipcMain.handle("unwatch-directory", (_event, dirPath: string): void => {
  const watcher = watchers.get(dirPath);
  if (watcher) {
    watcher.close();
    watchers.delete(dirPath);
  }
});

// ─── IPC Handler: get-parent-directory ───────────────────────────────────────
ipcMain.handle("get-parent-directory", (_event, dirPath: string): string => {
  return path.dirname(dirPath);
});

// ─── IPC Handler: get-home-directory ─────────────────────────────────────────
ipcMain.handle("get-home-directory", (): string => {
  return app.getPath("home");
});

// ─── App Lifecycle ────────────────────────────────────────────────────────────
function createWindow(): void {
  mainWindow = new BrowserWindow({
    width: 1100,
    height: 700,
    title: "File Explorer",
    webPreferences: {
      contextIsolation: true,
      nodeIntegration: false,
      preload: path.join(__dirname, "preload.js"),
    },
  });

  mainWindow.loadFile(path.join(__dirname, "..", "index.html"));

  mainWindow.on("closed", () => {
    // Close all file watchers when the window closes
    for (const watcher of watchers.values()) {
      watcher.close();
    }
    watchers.clear();
    mainWindow = null;
  });
}

app.whenReady().then(() => {
  createWindow();

  app.on("activate", () => {
    if (BrowserWindow.getAllWindows().length === 0) createWindow();
  });
});

app.on("window-all-closed", () => {
  if (process.platform !== "darwin") app.quit();
});
