# System Tray and Notifications in Electron

## What You'll Learn
- The system tray pattern and when to use it
- The `Tray` API: icon, tooltip, context menu, click events
- The `Notification` API for native system notifications
- How to run an app "in the background" (no window, tray only)
- Minimize-to-tray: hiding the window instead of closing on the X button
- `app.setActivationPolicy` on macOS for controlling dock visibility
- Hiding from the taskbar on Windows when the window is hidden

## Explanation

Apps like Discord, Slack, Spotify, and 1Password use the **system tray pattern**: the app lives in the tray (Windows notification area / macOS menu bar) and can be used without a window. When you "close" the window, the app doesn't quit — it hides. You bring it back via the tray icon.

This pattern is ideal for apps that:
- Need to receive push notifications in the background
- Run periodic background tasks (sync, polling)
- Should feel "always on" without cluttering the taskbar

## Key Concepts

### Tray API

```typescript
import { Tray, Menu, nativeImage, app } from 'electron';

// Create tray with an icon
// Icon requirements: 16x16 PNG on Windows, 22x22 PNG on macOS (Template image)
const icon = nativeImage.createFromPath(path.join(__dirname, 'assets/tray-icon.png'));
const tray = new Tray(icon);

// On macOS, Template images automatically invert for dark/light menu bar:
// const icon = nativeImage.createFromPath('assets/tray-iconTemplate.png');
// icon.setTemplateImage(true);

// Tooltip — shown on hover
tray.setToolTip('ChatApp — 3 unread messages');

// Context menu (shown on right-click)
const contextMenu = Menu.buildFromTemplate([
    { label: 'Show Window', click: () => mainWindow.show() },
    { type: 'separator' },
    { label: 'Quit', click: () => { app.isQuitting = true; app.quit(); } },
]);
tray.setContextMenu(contextMenu);

// Click events
tray.on('click', () => {
    mainWindow.isVisible() ? mainWindow.hide() : mainWindow.show();
});
tray.on('double-click', () => mainWindow.show());

// Update the icon (e.g., to show unread count indicator)
const unreadIcon = nativeImage.createFromPath('assets/tray-icon-unread.png');
tray.setImage(unreadIcon);

// Destroy tray on quit
app.on('before-quit', () => tray.destroy());
```

### Notification API

```typescript
import { Notification } from 'electron';

// Check support (may be false on some Linux setups)
if (Notification.isSupported()) {
    const notification = new Notification({
        title:    'New Message',
        body:     'alice: Hey, are you free?',
        subtitle: 'ChatApp',           // macOS only — appears below title
        // icon: path.join(__dirname, 'assets/notification-icon.png'),
        silent:   false,               // play default notification sound
        urgency:  'normal',            // Linux: 'low' | 'normal' | 'critical'
        // timeoutType: 'default',     // Windows: 'default' | 'never'
        // actions: [{ type: 'button', text: 'Reply' }], // macOS
    });

    notification.on('click', () => mainWindow.show());
    notification.on('action', (event, index) => {
        if (index === 0) openReplyDialog();
    });

    notification.show();
}
```

Notifications require:
- **Windows 10+**: works out of the box; app must have an AppUserModelId for action buttons
- **macOS**: requires the app to be code-signed for persistent notifications; in dev, sandbox rules are relaxed
- **Linux**: requires a notification daemon (libnotify); most desktops include one

### Minimize-to-tray: hiding instead of closing

The key is intercepting the `close` event on the window:

```typescript
let isQuitting = false;

// Set flag when user explicitly wants to quit
ipcMain.handle('quit-app', () => {
    isQuitting = true;
    app.quit();
});

win.on('close', (event) => {
    if (!isQuitting) {
        event.preventDefault(); // stop the window from actually closing
        win.hide();             // just hide it
        // macOS: remove from dock when hidden
        if (process.platform === 'darwin') app.dock.hide();
        return false;
    }
});
```

The context menu's "Quit" option sets `isQuitting = true` before calling `app.quit()`.

### app.setActivationPolicy — macOS dock behaviour

```typescript
// 'regular'   — normal app, appears in dock and Cmd+Tab (default)
// 'accessory' — menu bar / tray app, NOT in dock or Cmd+Tab
// 'prohibited' — completely background, no UI elements

// Hide from dock while window is hidden (Discord-style)
function hideWindow() {
    win.hide();
    if (process.platform === 'darwin') {
        app.dock.hide();
        // Or: app.setActivationPolicy('accessory');
    }
}

function showWindow() {
    if (process.platform === 'darwin') {
        app.dock.show();
        // Or: app.setActivationPolicy('regular');
    }
    win.show();
    win.focus();
}
```

### Hiding from taskbar on Windows

When hiding the window on Windows, set `skipTaskbar`:
```typescript
win.setSkipTaskbar(true);  // removes from Windows taskbar
win.hide();

// When showing again:
win.setSkipTaskbar(false);
win.show();
win.focus();
```

### macOS dock badge

```typescript
// Show unread count on dock icon
app.dock.setBadge('5');     // '5' unread
app.dock.setBadge('');      // clear badge

// Bounce the dock icon to get user attention
app.dock.bounce('informational'); // brief bounce
app.dock.bounce('critical');      // bounce until app is focused
```

### Windows taskbar badge (Windows 7+)

```typescript
// Set an overlay icon on the taskbar button
const badgeIcon = nativeImage.createFromPath('assets/badge.png');
win.setOverlayIcon(badgeIcon, '3 unread messages');

// Clear the overlay
win.setOverlayIcon(null, '');
```

### Complete tray app lifecycle

```
App starts
    │
    ▼
app.whenReady()
    ├── createWindow() — show: false initially
    ├── createTray()   — always visible in system tray
    └── setupIPC()

User clicks [X] on window
    │
    ├── close event fires
    ├── isQuitting? → No → event.preventDefault() → win.hide()
    └── Tray remains visible; app keeps running

User right-clicks tray → "Show Window"
    │
    └── win.show(), win.focus()

User right-clicks tray → "Quit"
    │
    ├── isQuitting = true
    ├── tray.destroy()
    └── app.quit()
```

## Common Mistakes

**1. Not keeping a module-level reference to Tray**
```typescript
function createTray() {
    const tray = new Tray(icon); // local variable gets GC'd
    // tray disappears from the system tray seconds later!
}

// Fix: store at module level
let tray: Tray | null = null;
tray = new Tray(icon);
```

**2. Calling `app.quit()` without setting the quit flag**
The `close` event fires again and `event.preventDefault()` loops forever.

**3. Using SVG icons for Tray**
Electron's Tray only accepts PNG or ICO. For macOS Template images, use PNG with `-Template` suffix.

**4. Showing notifications before app is ready**
`new Notification()` before `app.whenReady()` will throw.

**5. Forgetting `app.dock.hide()` / `app.dock.show()` on macOS**
Without this, the dock icon stays visible even when the window is hidden, confusing users.

## Try It

1. Build a complete tray app: window starts hidden, tray icon shows, left-click toggles window visibility. Add "Show" and "Quit" to the context menu.
2. Add a "Send Test Notification" menu item that fires a `Notification` with a click handler that shows the window.
3. Implement an unread message counter: add `ipcMain.handle('set-badge', ...)` that updates `tray.setToolTip` and `app.dock.setBadge` (macOS). The renderer sends an unread count every time a new message arrives.
4. On window close, call `win.setSkipTaskbar(true)` on Windows so the hidden window doesn't linger in the taskbar.

## Summary

The system tray pattern (Discord, Slack) keeps the app running in the background while the window is hidden. `Tray` provides the icon, tooltip, and context menu. The `close` event is intercepted with `event.preventDefault()` to hide instead of quit — a `isQuitting` flag distinguishes real quit from close. `Notification` fires native OS alerts that work even when the window is hidden. `app.dock.hide()` / `app.setActivationPolicy('accessory')` controls macOS dock presence. `win.setSkipTaskbar(true)` controls Windows taskbar presence. Always store `Tray` in a module-level variable — local variables get garbage collected and the icon disappears.
