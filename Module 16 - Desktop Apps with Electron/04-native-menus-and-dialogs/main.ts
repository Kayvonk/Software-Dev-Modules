// 16-04: Native Menus and Dialogs
// Electron gives you access to native OS UI elements:
// menus, dialogs, notifications, and external links.
// These are all main-process operations — the renderer requests them via IPC.

import {
  app,
  BrowserWindow,
  Menu,
  MenuItem,
  MenuItemConstructorOptions,
  dialog,
  Notification,
  shell,
  ipcMain,
} from "electron";
import path from "path";

let mainWindow: BrowserWindow | null = null;

// ─── Application Menu ────────────────────────────────────────────────────────
// The application menu appears in the menu bar (Windows/Linux: top of window,
// macOS: top of screen). Build it from a template array.

function buildApplicationMenu(): void {
  const template: MenuItemConstructorOptions[] = [
    // macOS: the first menu is always the app name menu
    ...(process.platform === "darwin"
      ? [
          {
            label: app.name,
            submenu: [
              { role: "about" as const },
              { type: "separator" as const },
              { role: "services" as const },
              { type: "separator" as const },
              { role: "hide" as const },
              { role: "hideOthers" as const },
              { role: "unhide" as const },
              { type: "separator" as const },
              { role: "quit" as const },
            ],
          },
        ]
      : []),

    // File Menu
    {
      label: "File",
      submenu: [
        {
          label: "New",
          accelerator: "CmdOrCtrl+N",
          click() {
            mainWindow?.webContents.send("menu-new");
          },
        },
        {
          label: "Open...",
          accelerator: "CmdOrCtrl+O",
          click() {
            mainWindow?.webContents.send("menu-open");
          },
        },
        {
          label: "Save",
          accelerator: "CmdOrCtrl+S",
          click() {
            mainWindow?.webContents.send("menu-save");
          },
        },
        { type: "separator" },
        process.platform === "darwin"
          ? { role: "close" as const }
          : { role: "quit" as const },
      ],
    },

    // Edit Menu — standard editing operations
    {
      label: "Edit",
      submenu: [
        { role: "undo" as const },
        { role: "redo" as const },
        { type: "separator" as const },
        { role: "cut" as const },
        { role: "copy" as const },
        { role: "paste" as const },
        { role: "selectAll" as const },
      ],
    },

    // View Menu — window display options
    {
      label: "View",
      submenu: [
        { role: "reload" as const },
        { role: "forceReload" as const },
        { role: "toggleDevTools" as const },
        { type: "separator" as const },
        { role: "resetZoom" as const },
        { role: "zoomIn" as const },
        { role: "zoomOut" as const },
        { type: "separator" as const },
        { role: "togglefullscreen" as const },
      ],
    },

    // Custom Menu — app-specific actions
    {
      label: "Actions",
      submenu: [
        {
          label: "Show Message Dialog",
          accelerator: "CmdOrCtrl+Shift+M",
          async click() {
            await showMessageDialog();
          },
        },
        {
          label: "Show Input Dialog",
          async click() {
            await showInputDialog();
          },
        },
        {
          label: "Send Notification",
          click() {
            sendNotification("Hello from Electron!", "This is a native OS notification.");
          },
        },
        { type: "separator" },
        {
          label: "Open GitHub",
          click() {
            shell.openExternal("https://github.com/electron/electron");
          },
        },
      ],
    },

    // Help Menu
    {
      role: "help" as const,
      submenu: [
        {
          label: "Electron Documentation",
          click() {
            shell.openExternal("https://electronjs.org/docs");
          },
        },
        {
          label: "About This App",
          async click() {
            await dialog.showMessageBox({
              type: "info",
              title: "About",
              message: "Native Menus & Dialogs Demo",
              detail: `Electron: ${process.versions.electron}\nNode.js: ${process.versions.node}\nChrome: ${process.versions.chrome}`,
              buttons: ["OK"],
            });
          },
        },
      ],
    },
  ];

  const menu = Menu.buildFromTemplate(template);
  Menu.setApplicationMenu(menu);
}

// ─── Context Menu ─────────────────────────────────────────────────────────────
// A right-click context menu, shown at a specific position

function buildContextMenu(): Menu {
  return Menu.buildFromTemplate([
    {
      label: "Copy",
      role: "copy",
    },
    {
      label: "Paste",
      role: "paste",
    },
    { type: "separator" },
    {
      label: "Inspect Element",
      click() {
        mainWindow?.webContents.inspectElement(0, 0);
      },
    },
  ]);
}

// ─── Dialogs ─────────────────────────────────────────────────────────────────
// Native OS dialogs — file pickers, message boxes, etc.

// Open File Dialog
async function showOpenDialog(): Promise<string[] | null> {
  if (!mainWindow) return null;

  const result = await dialog.showOpenDialog(mainWindow, {
    title: "Select a file",
    filters: [
      { name: "Text Files", extensions: ["txt", "md"] },
      { name: "All Files", extensions: ["*"] },
    ],
    properties: ["openFile", "multiSelections"], // allow selecting multiple files
  });

  return result.canceled ? null : result.filePaths;
}

// Save File Dialog
async function showSaveDialog(): Promise<string | null> {
  if (!mainWindow) return null;

  const result = await dialog.showSaveDialog(mainWindow, {
    title: "Save as",
    defaultPath: "document.txt",
    filters: [
      { name: "Text Files", extensions: ["txt"] },
      { name: "Markdown", extensions: ["md"] },
    ],
  });

  return result.canceled ? null : (result.filePath ?? null);
}

// Message Box Dialog (information, warning, error, question)
async function showMessageDialog(): Promise<void> {
  if (!mainWindow) return;

  const result = await dialog.showMessageBox(mainWindow, {
    type: "question",           // info | warning | error | question
    title: "Confirm Action",
    message: "Are you sure you want to proceed?",
    detail: "This action cannot be undone.",
    buttons: ["Cancel", "Proceed"],  // index 0 = cancel, index 1 = proceed
    defaultId: 0,                    // which button is focused by default
    cancelId: 0,                     // which button maps to pressing Escape
    checkboxLabel: "Don't ask again", // optional checkbox
    checkboxChecked: false,
  });

  console.log("Button pressed:", result.response);    // 0 = Cancel, 1 = Proceed
  console.log("Checkbox:", result.checkboxChecked);
}

// "Input dialog" — Electron has no built-in input dialog, so we use a small window
async function showInputDialog(): Promise<void> {
  // The typical pattern is to create a small child BrowserWindow
  // For simplicity, we show a message instead
  await dialog.showMessageBox({
    type: "info",
    title: "Input Dialog",
    message: "Electron does not have a built-in input dialog.",
    detail: "Create a small child BrowserWindow with an HTML form for user input.",
    buttons: ["OK"],
  });
}

// ─── Notifications ────────────────────────────────────────────────────────────
// Native OS notifications (system tray area, notification center)

function sendNotification(title: string, body: string): void {
  if (!Notification.isSupported()) {
    console.log("Notifications not supported on this platform");
    return;
  }

  const notification = new Notification({
    title,
    body,
    // icon: path.join(__dirname, "icon.png"), // optional icon
    silent: false,
  });

  notification.on("click", () => {
    // Bring the window to focus when the notification is clicked
    mainWindow?.show();
    mainWindow?.focus();
  });

  notification.show();
}

// ─── shell.openExternal ───────────────────────────────────────────────────────
// Opens a URL in the user's default browser (not in the Electron window).
// Always use shell.openExternal for external links — never load them in your app.

// ─── IPC Handlers for Renderer Requests ──────────────────────────────────────
ipcMain.handle("show-open-dialog", async () => {
  return showOpenDialog();
});

ipcMain.handle("show-save-dialog", async () => {
  return showSaveDialog();
});

ipcMain.handle("show-message-dialog", async () => {
  return showMessageDialog();
});

ipcMain.handle("send-notification", (_event, title: string, body: string) => {
  sendNotification(title, body);
});

ipcMain.handle("open-external", (_event, url: string) => {
  // Validate the URL before opening (security best practice)
  const parsed = new URL(url);
  if (parsed.protocol === "https:" || parsed.protocol === "http:") {
    shell.openExternal(url);
  }
});

ipcMain.on("show-context-menu", (event) => {
  const menu = buildContextMenu();
  const webContents = event.sender;
  const win = BrowserWindow.fromWebContents(webContents);
  if (win) menu.popup({ window: win });
});

// ─── App Lifecycle ────────────────────────────────────────────────────────────
function createWindow(): void {
  mainWindow = new BrowserWindow({
    width: 900,
    height: 650,
    title: "Native Menus & Dialogs",
    webPreferences: {
      contextIsolation: true,
      nodeIntegration: false,
      preload: path.join(__dirname, "preload.js"),
    },
  });

  mainWindow.loadFile(path.join(__dirname, "..", "index.html"));
  mainWindow.on("closed", () => { mainWindow = null; });
}

app.whenReady().then(() => {
  buildApplicationMenu();
  createWindow();

  app.on("activate", () => {
    if (BrowserWindow.getAllWindows().length === 0) createWindow();
  });
});

app.on("window-all-closed", () => {
  if (process.platform !== "darwin") app.quit();
});
