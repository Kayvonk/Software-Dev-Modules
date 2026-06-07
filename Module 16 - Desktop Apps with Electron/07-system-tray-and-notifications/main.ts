// system-tray-and-notifications: demonstrates Tray, Notification, and background app behaviour
//
// This pattern is used by Discord, Slack, and Spotify:
// - The app window can be hidden while the app keeps running in the tray
// - Users interact via the tray icon (right-click context menu, left-click to show)
// - System notifications appear even when the window is hidden
//
// Key APIs: Tray, Menu, Notification, nativeImage, app.setActivationPolicy (macOS)

import {
    app,
    BrowserWindow,
    Tray,
    Menu,
    Notification,
    nativeImage,
    ipcMain,
    shell,
} from 'electron';
import * as path from 'path';

// ── Global references ─────────────────────────────────────────────────────────
// Must be module-level — local variables get garbage collected and the
// tray/window disappears.
let mainWindow: BrowserWindow | null = null;
let tray: Tray | null = null;

// ── Tray icon ─────────────────────────────────────────────────────────────────
// In production: use a real 16x16 (Windows) or 22x22 (macOS) PNG.
// nativeImage.createEmpty() creates a placeholder so the code runs without
// an icon file present. Replace with:
//   nativeImage.createFromPath(path.join(__dirname, '../assets/tray-icon.png'))
function createTrayIcon(): nativeImage {
    // Create a simple 16x16 blank icon as a placeholder
    // In a real app, load from disk:
    //   return nativeImage.createFromPath(path.join(__dirname, '../assets/icon.png'))
    const icon = nativeImage.createEmpty();
    return icon;
}

// ── Context menu ──────────────────────────────────────────────────────────────
function buildContextMenu(): Menu {
    return Menu.buildFromTemplate([
        {
            label: 'ChatApp',
            enabled: false, // greyed-out label at top — shows app name
        },
        { type: 'separator' },
        {
            label: 'Show Window',
            click: () => showWindow(),
        },
        {
            label: 'Send Test Notification',
            click: () => sendTestNotification(),
        },
        { type: 'separator' },
        {
            label: 'Open on Startup',
            type: 'checkbox',
            checked: app.getLoginItemSettings().openAtLogin,
            click: (menuItem) => {
                // Toggle launch-at-login
                app.setLoginItemSettings({ openAtLogin: menuItem.checked });
            },
        },
        { type: 'separator' },
        {
            label: 'About ChatApp',
            click: () => {
                shell.openExternal('https://github.com/example/chatapp');
            },
        },
        {
            label: 'Quit',
            accelerator: process.platform === 'darwin' ? 'Cmd+Q' : 'Ctrl+Q',
            click: () => {
                app.isQuitting = true; // custom flag — see window close handler
                app.quit();
            },
        },
    ]);
}

// ── Show / hide window ────────────────────────────────────────────────────────
function showWindow() {
    if (!mainWindow) return;

    if (mainWindow.isMinimized()) mainWindow.restore();
    mainWindow.show();
    mainWindow.focus();

    // macOS: bring app to foreground (dock + menu bar)
    if (process.platform === 'darwin') {
        app.dock.show();
    }
}

function hideWindow() {
    if (!mainWindow) return;

    mainWindow.hide();

    // macOS: remove from dock when hidden (background app behaviour)
    // This is what makes apps like Discord disappear from the dock when minimised to tray
    if (process.platform === 'darwin') {
        app.dock.hide();
    }
}

// ── System notifications ──────────────────────────────────────────────────────
function sendTestNotification() {
    // Notification.isSupported() returns false on Linux without libnotify
    if (!Notification.isSupported()) {
        console.log('Notifications not supported on this platform');
        return;
    }

    const notification = new Notification({
        title: 'ChatApp',
        body: 'alice: Hey, are you there?',
        // icon: path.join(__dirname, '../assets/notification-icon.png'),
        silent: false, // play the default notification sound
        urgency: 'normal', // Linux: 'low' | 'normal' | 'critical'
        // timeoutType: 'default', // Windows: 'default' | 'never'
    });

    // Click the notification → show the window
    notification.on('click', () => {
        showWindow();
    });

    notification.on('close', () => {
        console.log('Notification closed');
    });

    notification.show();
}

function sendMessageNotification(author: string, content: string, channelName: string) {
    if (!Notification.isSupported()) return;

    const notification = new Notification({
        title: `#${channelName}`,
        body: `${author}: ${content}`,
        // On macOS, subtitle appears below title
        subtitle: 'ChatApp',
    });

    notification.on('click', () => showWindow());
    notification.show();
}

// ── Create main window ────────────────────────────────────────────────────────
function createWindow(): BrowserWindow {
    const win = new BrowserWindow({
        width: 900,
        height: 600,
        show: false,        // don't show until ready-to-show (prevents white flash)
        frame: true,
        webPreferences: {
            preload: path.join(__dirname, 'preload.js'),
            contextIsolation: true,
            nodeIntegration: false,
        },
    });

    // Show window once content has loaded (prevents flash of white)
    win.once('ready-to-show', () => {
        win.show();
    });

    // ── Minimize-to-tray on window close ─────────────────────────────────────
    // Instead of quitting, hide the window and keep the app alive.
    // The custom `app.isQuitting` flag (set in the Quit menu item) lets us
    // distinguish "user clicked X" from "user chose Quit".
    win.on('close', (event) => {
        if (!app.isQuitting) {
            event.preventDefault(); // prevent the window from closing
            hideWindow();
            return false;
        }
        // app.isQuitting is true → fall through and actually close
    });

    // Windows: minimize-to-tray instead of taskbar minimize
    win.on('minimize', (event: Event) => {
        // Uncomment to hide on minimize (aggressive minimize-to-tray):
        // event.preventDefault();
        // hideWindow();
    });

    // Load the UI
    win.loadFile(path.join(__dirname, '../index.html'));
    // Or for a dev server: win.loadURL('http://localhost:5173');

    return win;
}

// ── Create system tray ────────────────────────────────────────────────────────
function createTray(): Tray {
    const icon = createTrayIcon();
    const t = new Tray(icon);

    // Tooltip shown on hover
    t.setToolTip('ChatApp — 3 unread messages');

    // Context menu on right-click
    t.setContextMenu(buildContextMenu());

    // Left-click: toggle window visibility
    t.on('click', () => {
        if (mainWindow?.isVisible()) {
            hideWindow();
        } else {
            showWindow();
        }
    });

    // macOS: double-click to show
    t.on('double-click', () => {
        showWindow();
    });

    return t;
}

// ── IPC handlers ──────────────────────────────────────────────────────────────
function setupIPC() {
    // Renderer can request notifications
    ipcMain.handle('send-notification', (_, author: string, content: string, channel: string) => {
        sendMessageNotification(author, content, channel);
    });

    // Renderer can update the tray badge / tooltip
    ipcMain.handle('set-unread-count', (_, count: number) => {
        if (!tray) return;
        tray.setToolTip(`ChatApp${count > 0 ? ` — ${count} unread` : ''}`);

        // macOS dock badge
        if (process.platform === 'darwin') {
            app.dock.setBadge(count > 0 ? String(count) : '');
        }

        // Rebuild context menu (to reflect new state if needed)
        tray.setContextMenu(buildContextMenu());
    });

    // Renderer can show/hide the window
    ipcMain.handle('show-window', () => showWindow());
    ipcMain.handle('hide-window', () => hideWindow());
}

// ── App lifecycle ─────────────────────────────────────────────────────────────

// Extend the Electron app type with our custom flag
declare module 'electron' {
    interface App {
        isQuitting: boolean;
    }
}
app.isQuitting = false;

app.whenReady().then(() => {
    // macOS: start hidden (like Discord — only tray visible, no dock icon)
    if (process.platform === 'darwin') {
        // app.dock.hide(); // uncomment to start without a dock icon
    }

    // macOS: setActivationPolicy controls whether the app appears in the dock
    // 'regular'    — normal app with dock icon (default)
    // 'accessory'  — appears in tray but NOT in the dock or Cmd+Tab switcher
    // 'prohibited' — no dock, no menu bar, no Cmd+Tab
    //
    // Most tray apps use 'accessory' when the window is hidden:
    // app.setActivationPolicy('accessory');

    mainWindow = createWindow();
    tray = createTray();
    setupIPC();

    // macOS: re-create window if dock icon is clicked after all windows closed
    app.on('activate', () => {
        if (BrowserWindow.getAllWindows().length === 0) {
            mainWindow = createWindow();
        } else {
            showWindow();
        }
    });
});

// Quit when all windows are closed (Windows/Linux)
// On macOS this is suppressed so the app lives in the tray
app.on('window-all-closed', () => {
    if (process.platform !== 'darwin') {
        // On Windows/Linux, keep running in tray instead of quitting
        // Comment out `app.quit()` to stay alive:
        // app.quit();
    }
});

// Before the app actually quits — clean up the tray
app.on('before-quit', () => {
    app.isQuitting = true;
    if (tray) {
        tray.destroy();
        tray = null;
    }
});
