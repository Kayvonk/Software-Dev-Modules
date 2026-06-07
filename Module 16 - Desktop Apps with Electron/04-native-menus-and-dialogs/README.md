# Native Menus and Dialogs

## What You'll Learn
- Building an application menu with `Menu.buildFromTemplate`
- Native file open/save dialogs with `dialog.showOpenDialog` / `dialog.showSaveDialog`
- Message boxes with `dialog.showMessageBox`
- Sending native OS notifications with the `Notification` API
- Opening external URLs safely with `shell.openExternal`
- Context menus (right-click menus)

## Explanation

### Application Menus

The application menu is the menu bar at the top of the window (Windows/Linux) or the screen (macOS). Build it with `Menu.buildFromTemplate`:

```typescript
import { Menu, MenuItemConstructorOptions } from "electron";

const template: MenuItemConstructorOptions[] = [
  {
    label: "File",
    submenu: [
      {
        label: "Open",
        accelerator: "CmdOrCtrl+O", // keyboard shortcut
        click() {
          // handle the menu click
        },
      },
      { type: "separator" }, // horizontal divider line
      { role: "quit" },      // built-in quit behavior
    ],
  },
  {
    label: "Edit",
    submenu: [
      { role: "undo" },
      { role: "redo" },
      { type: "separator" },
      { role: "cut" },
      { role: "copy" },
      { role: "paste" },
    ],
  },
];

const menu = Menu.buildFromTemplate(template);
Menu.setApplicationMenu(menu); // sets as the app's menu bar
```

**Roles** are built-in menu behaviors that Electron handles automatically — they also use the platform-native labels and shortcuts. Common roles: `"undo"`, `"redo"`, `"cut"`, `"copy"`, `"paste"`, `"selectAll"`, `"quit"`, `"close"`, `"reload"`, `"toggleDevTools"`, `"zoomIn"`, `"zoomOut"`, `"togglefullscreen"`.

**Communicating menu clicks to the renderer:**
```typescript
{
  label: "Save",
  accelerator: "CmdOrCtrl+S",
  click() {
    // Send a message to the renderer process
    mainWindow?.webContents.send("menu-save");
  }
}
```

The renderer listens with `ipcRenderer.on("menu-save", handler)`.

### Dialogs

All dialogs are native OS dialogs — they look and feel like the OS's own file pickers and message boxes.

**Open File Dialog:**
```typescript
const result = await dialog.showOpenDialog(mainWindow, {
  title: "Select file",
  filters: [{ name: "Text Files", extensions: ["txt", "md"] }],
  properties: ["openFile"], // "multiSelections", "openDirectory"
});

if (!result.canceled) {
  console.log(result.filePaths); // array of selected file paths
}
```

**Save File Dialog:**
```typescript
const result = await dialog.showSaveDialog(mainWindow, {
  defaultPath: "document.txt",
  filters: [{ name: "Text", extensions: ["txt"] }],
});

if (!result.canceled) {
  console.log(result.filePath); // the chosen save path
}
```

**Message Box:**
```typescript
const result = await dialog.showMessageBox(mainWindow, {
  type: "question", // "info" | "warning" | "error" | "question"
  title: "Confirm",
  message: "Are you sure?",
  buttons: ["Cancel", "Yes"],
  defaultId: 1, // "Yes" is focused by default
  cancelId: 0,  // pressing Escape = "Cancel"
});

console.log(result.response); // index of the clicked button
```

### Notifications

```typescript
import { Notification } from "electron";

const notification = new Notification({
  title: "New message",
  body: "Alice: Hello!",
});

notification.on("click", () => {
  mainWindow?.focus(); // bring app to foreground
});

notification.show();
```

Notifications appear in the OS notification area (Action Center on Windows, Notification Center on macOS). They survive app focus changes — the user can interact with them from anywhere.

### shell.openExternal

For opening URLs, files, or folders in the default OS handler:

```typescript
import { shell } from "electron";

shell.openExternal("https://example.com"); // opens in default browser
shell.openPath("/path/to/folder");         // opens in file explorer
```

**Security rule:** Always validate URLs before passing to `openExternal`. A `javascript:` URL could execute code.

```typescript
function safeOpenExternal(url: string): void {
  const parsed = new URL(url);
  if (parsed.protocol === "https:" || parsed.protocol === "http:") {
    shell.openExternal(url);
  }
}
```

### macOS Differences

macOS has platform-specific conventions:
- The app menu is the first menu (always named after the app)
- The app stays open in the Dock even when all windows are closed
- Menus have platform-specific roles: `"services"`, `"hide"`, `"hideOthers"`, `"unhide"`
- `"CmdOrCtrl"` in accelerators maps to Cmd on macOS, Ctrl on Windows/Linux

Handle platform differences with:
```typescript
const isMac = process.platform === "darwin";
```

## Key Concepts

- **Menu.buildFromTemplate**: creates a native menu from a JavaScript array
- **role**: uses Electron's built-in behavior for common operations (undo, quit, etc.)
- **accelerator**: keyboard shortcut string — `"CmdOrCtrl+S"`, `"Shift+F5"`
- **dialog.showOpenDialog**: native file picker — returns cancelled flag + file paths
- **dialog.showMessageBox**: native alert/confirm — returns which button was clicked
- **Notification**: native OS notification — appears in notification center
- **shell.openExternal**: open URL in browser, file in explorer — outside the app

## Try It

```bash
npm install && npm run build && npm start
```

1. Explore the menu bar — notice each platform gets native-looking menus
2. Use `Actions → Show Message Dialog` — note the native OS styling
3. Use `Actions → Send Notification` — look for it in your notification area
4. Click a Help menu link — it opens in your default browser
5. Try the keyboard shortcuts (`Ctrl+O`, `Ctrl+S`)

## Summary

Electron exposes native OS UI elements through its API — menus, file dialogs, message boxes, notifications. All of these are main process operations — the renderer requests them via IPC. `Menu.buildFromTemplate` creates platform-appropriate menus; `dialog.*` opens native OS dialogs; `Notification` creates system notifications; `shell.openExternal` opens external URLs safely in the default browser. Always validate URLs before passing them to `shell.openExternal`.
