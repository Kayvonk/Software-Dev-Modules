// 16-02: First Electron App — Main Process
// The main process is the heart of an Electron app.
// It has full Node.js access and is responsible for:
//   - Creating and managing BrowserWindow instances
//   - Handling the application lifecycle (ready, quit, etc.)
//   - Security configuration (contextIsolation, webSecurity)
//   - Native OS integrations (menus, dialogs, tray)

import { app, BrowserWindow } from "electron";
import path from "path";

// ─── Window Management ────────────────────────────────────────────────────────
// Keep a global reference to the window object.
// If we don't, the window will close when the variable is garbage collected.
let mainWindow: BrowserWindow | null = null;

function createWindow(): void {
  mainWindow = new BrowserWindow({
    width: 1024,
    height: 768,
    minWidth: 600,
    minHeight: 400,
    title: "My First Electron App",
    webPreferences: {
      // Security best practices:
      contextIsolation: true,     // keeps renderer JS and Node.js in separate worlds
      nodeIntegration: false,     // NEVER enable — gives renderer full Node.js access (dangerous)
      webSecurity: true,          // enforces same-origin policy (default true — don't disable)
      // preload script runs before the page loads — the ONLY safe bridge to main process
      preload: path.join(__dirname, "preload.js"),
    },
  });

  // Load the app's HTML file
  mainWindow.loadFile(path.join(__dirname, "..", "index.html"));

  // Open DevTools in development mode
  // Remove this for production builds
  if (process.env["NODE_ENV"] === "development") {
    mainWindow.webContents.openDevTools();
  }

  // Emitted when the window is closed
  mainWindow.on("closed", () => {
    // Dereference the window — allow garbage collection
    mainWindow = null;
  });
}

// ─── App Lifecycle Events ─────────────────────────────────────────────────────
// app.whenReady() resolves when Electron has initialized.
// On macOS, apps stay active even with no windows — hence creating a new window
// when the app is re-activated (clicking the dock icon).

app.whenReady().then(() => {
  createWindow();

  // macOS: re-create the window when the dock icon is clicked and no windows exist
  app.on("activate", () => {
    if (BrowserWindow.getAllWindows().length === 0) {
      createWindow();
    }
  });
});

// Windows/Linux: quit the app when all windows are closed
// macOS: apps conventionally stay in the dock even with all windows closed
app.on("window-all-closed", () => {
  if (process.platform !== "darwin") {
    app.quit();
  }
});

// ─── Security: Limit Navigation ───────────────────────────────────────────────
// Prevent the app from navigating to external URLs (security best practice).
// Without this, a compromised renderer could navigate to malicious content
// that might try to exploit the elevated Node.js environment.

app.on("web-contents-created", (_event, contents) => {
  contents.on("will-navigate", (event, navigationUrl) => {
    const parsedUrl = new URL(navigationUrl);

    // Only allow navigation within the app (file:// protocol)
    if (parsedUrl.protocol !== "file:") {
      event.preventDefault();
      console.warn(`Navigation to ${navigationUrl} was blocked`);
    }
  });

  // Prevent opening new windows (e.g., from target="_blank" links)
  contents.setWindowOpenHandler(({ url }) => {
    console.warn(`New window to ${url} was blocked`);
    return { action: "deny" };
  });
});
