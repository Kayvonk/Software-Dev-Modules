# Packaging Electron Apps

## What You'll Learn
- Setting up `electron-builder` for cross-platform packaging
- Building Windows installers (.exe, NSIS)
- Building macOS disk images (.dmg)
- Building Linux packages (.AppImage)
- Code signing for Windows and macOS
- Auto-update with `electron-updater`
- Publishing releases to GitHub Releases

## Explanation

Shipping an Electron app to end users requires more than just running `electron .`. You need to bundle the app with its dependencies, create a platform-appropriate installer, optionally sign the binary, and ideally provide automatic updates.

`electron-builder` is the community-standard tool for all of this. It wraps complex packaging steps behind a simple configuration.

## Key Concepts

### Install electron-builder

```bash
npm install --save-dev electron-builder
npm install electron-updater  # for auto-update at runtime
```

### package.json build configuration

```json
{
  "name": "chatapp",
  "version": "1.0.0",
  "description": "A cross-platform chat application",
  "main": "dist/main.js",
  "author": {
    "name": "Your Name",
    "email": "you@example.com"
  },
  "scripts": {
    "start":        "tsc && electron .",
    "build":        "tsc",
    "dist":         "npm run build && electron-builder",
    "dist:win":     "npm run build && electron-builder --win",
    "dist:mac":     "npm run build && electron-builder --mac",
    "dist:linux":   "npm run build && electron-builder --linux",
    "dist:all":     "npm run build && electron-builder -mwl",
    "release":      "npm run build && electron-builder --publish always"
  },
  "build": {
    "appId": "com.example.chatapp",
    "productName": "ChatApp",
    "copyright": "Copyright © 2025 Your Name",
    "directories": {
      "output": "dist-packages"
    },
    "files": [
      "dist/**/*",
      "node_modules/**/*",
      "!node_modules/.cache",
      "!**/*.map"
    ],
    "extraResources": [
      { "from": "assets/", "to": "assets/" }
    ],
    "win": {
      "target": [
        { "target": "nsis", "arch": ["x64", "arm64"] },
        { "target": "portable", "arch": ["x64"] }
      ],
      "icon": "assets/icon.ico",
      "publisherName": "Your Company",
      "signingHashAlgorithms": ["sha256"],
      "signAndEditExecutable": true
    },
    "nsis": {
      "oneClick": false,
      "allowToChangeInstallationDirectory": true,
      "createDesktopShortcut": true,
      "createStartMenuShortcut": true,
      "shortcutName": "ChatApp",
      "installerIcon": "assets/icon.ico",
      "uninstallerIcon": "assets/icon.ico",
      "installerHeader": "assets/installer-header.bmp",
      "runAfterFinish": true
    },
    "mac": {
      "target": [
        { "target": "dmg",  "arch": ["x64", "arm64"] },
        { "target": "zip",  "arch": ["x64", "arm64"] }
      ],
      "icon": "assets/icon.icns",
      "category": "public.app-category.productivity",
      "hardenedRuntime": true,
      "gatekeeperAssess": false,
      "entitlements":        "assets/entitlements.mac.plist",
      "entitlementsInherit": "assets/entitlements.mac.plist",
      "notarize": {
        "teamId": "YOUR_APPLE_TEAM_ID"
      }
    },
    "dmg": {
      "title": "${productName} ${version}",
      "icon": "assets/icon.icns",
      "background": "assets/dmg-background.png",
      "window": { "width": 540, "height": 380 }
    },
    "linux": {
      "target": [
        { "target": "AppImage", "arch": ["x64", "arm64"] },
        { "target": "deb",      "arch": ["x64"] },
        { "target": "rpm",      "arch": ["x64"] }
      ],
      "icon": "assets/icon.png",
      "category": "Network",
      "maintainer": "you@example.com",
      "desktop": {
        "StartupWMClass": "ChatApp"
      }
    },
    "publish": {
      "provider": "github",
      "owner": "your-github-username",
      "repo": "chatapp",
      "releaseType": "release"
    }
  },
  "devDependencies": {
    "electron": "^28.0.0",
    "electron-builder": "^24.0.0",
    "typescript": "^5.3.0",
    "@types/node": "^20.0.0"
  },
  "dependencies": {
    "electron-updater": "^6.1.0"
  }
}
```

### electron-builder.yml (alternative — YAML config)

```yaml
appId: com.example.chatapp
productName: ChatApp
copyright: "Copyright © 2025 Your Name"

directories:
  output: dist-packages

files:
  - dist/**/*
  - node_modules/**/*
  - "!node_modules/.cache"
  - "!**/*.map"

win:
  target:
    - target: nsis
      arch: [x64, arm64]
  icon: assets/icon.ico

nsis:
  oneClick: false
  allowToChangeInstallationDirectory: true
  createDesktopShortcut: true

mac:
  target:
    - target: dmg
      arch: [x64, arm64]
  icon: assets/icon.icns
  hardenedRuntime: true
  entitlements: assets/entitlements.mac.plist
  entitlementsInherit: assets/entitlements.mac.plist

linux:
  target:
    - target: AppImage
      arch: [x64]
  category: Network

publish:
  provider: github
  owner: your-github-username
  repo: chatapp
```

### Build commands

```bash
# Build for current platform (simplest)
npx electron-builder

# Build for specific platforms
npx electron-builder --win    # Windows: requires wine on Linux/macOS for cross-build
npx electron-builder --mac    # macOS: must run on macOS for notarization
npx electron-builder --linux  # Linux: can cross-build from any platform

# Build all platforms at once (CI)
npx electron-builder -mwl

# Build without publishing
npx electron-builder --publish never

# Build and publish to GitHub Releases (requires GH_TOKEN)
GH_TOKEN=your-token npx electron-builder --publish always
```

### Code signing

**Windows** — requires a code signing certificate:

```bash
# Set environment variables before building
export CSC_LINK=path/to/cert.pfx
export CSC_KEY_PASSWORD=your-cert-password

npx electron-builder --win
```

Or use Azure Trusted Signing:
```json
{
  "win": {
    "azureSignOptions": {
      "endpoint": "https://eus.codesigning.azure.net/",
      "certificateProfileName": "your-profile",
      "codeSigningAccountName": "your-account"
    }
  }
}
```

**macOS** — requires Apple Developer account ($99/year):
1. Create a "Developer ID Application" certificate in Xcode/Apple Developer portal
2. Export and install in Keychain
3. Set up notarization credentials:

```bash
# Store credentials in keychain (one-time setup)
xcrun notarytool store-credentials "notarytool-profile" \
  --apple-id "you@example.com" \
  --team-id "YOUR_TEAM_ID" \
  --password "app-specific-password"
```

electron-builder handles notarization automatically if `notarize.teamId` is set.

### Auto-update with electron-updater

```typescript
// main.ts — check for updates on startup
import { autoUpdater } from 'electron-updater';
import { ipcMain, BrowserWindow } from 'electron';
import log from 'electron-log';

export function setupAutoUpdater(mainWindow: BrowserWindow) {
    autoUpdater.logger = log;
    (autoUpdater.logger as any).transports.file.level = 'info';

    // Send update events to renderer for UI feedback
    autoUpdater.on('checking-for-update', () => {
        mainWindow.webContents.send('update-status', 'Checking for updates...');
    });
    autoUpdater.on('update-available', (info) => {
        mainWindow.webContents.send('update-status', `Update available: ${info.version}`);
    });
    autoUpdater.on('update-not-available', () => {
        mainWindow.webContents.send('update-status', 'App is up to date.');
    });
    autoUpdater.on('download-progress', (progress) => {
        mainWindow.webContents.send('update-progress', progress.percent);
    });
    autoUpdater.on('update-downloaded', (info) => {
        mainWindow.webContents.send('update-downloaded', info.version);
    });
    autoUpdater.on('error', (err) => {
        mainWindow.webContents.send('update-error', err.message);
    });

    // Allow renderer to trigger update install
    ipcMain.handle('install-update', () => {
        autoUpdater.quitAndInstall();
    });

    // Check on startup (delay to avoid slowing app open)
    setTimeout(() => {
        autoUpdater.checkForUpdatesAndNotify();
    }, 3000);
}
```

Renderer-side update UI:
```typescript
// Show update notification when download completes
ipcRenderer.on('update-downloaded', (_, version) => {
    const shouldUpdate = confirm(`Version ${version} is ready. Restart now?`);
    if (shouldUpdate) ipcRenderer.invoke('install-update');
});
```

### Publishing to GitHub Releases

1. Create a GitHub Personal Access Token with `repo` scope
2. Set `GH_TOKEN` environment variable
3. Tag your release:

```bash
# Bump version in package.json, then:
git tag v1.0.0
git push origin v1.0.0

# Build and publish
GH_TOKEN=ghp_your_token npm run release
```

electron-builder creates:
- `ChatApp-1.0.0-Setup.exe` (Windows NSIS installer)
- `ChatApp-1.0.0.dmg` (macOS)
- `ChatApp-1.0.0.AppImage` (Linux)
- `latest.yml` / `latest-mac.yml` — metadata files that `electron-updater` reads to check for updates

### CI/CD with GitHub Actions

```yaml
# .github/workflows/release.yml
name: Release

on:
  push:
    tags: ['v*']

jobs:
  release:
    strategy:
      matrix:
        os: [ubuntu-latest, windows-latest, macos-latest]
    runs-on: ${{ matrix.os }}
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-node@v4
        with:
          node-version: '20'
      - run: npm ci
      - name: Build and publish
        env:
          GH_TOKEN: ${{ secrets.GITHUB_TOKEN }}
          CSC_LINK:         ${{ secrets.WIN_CSC_LINK }}
          CSC_KEY_PASSWORD: ${{ secrets.WIN_CSC_KEY_PASSWORD }}
        run: npm run release
```

## Try It

1. Install `electron-builder` and run `npm run dist` on any Module 16 project. Open `dist-packages/` and note the installer format for your OS.
2. Add the `publish` configuration pointing to a test GitHub repo. Run `GH_TOKEN=... npm run release` and verify that the release assets appear on GitHub.
3. Integrate `electron-updater` in the main process. Set the version to `1.0.0`, build and "install" it. Then bump to `1.0.1`, publish, and verify the running app detects the update.
4. Set up a GitHub Actions workflow that builds for all three platforms on every tag push.

## Summary

`electron-builder` wraps all platform packaging into one tool with JSON/YAML config. NSIS produces Windows installers; DMG is the macOS standard; AppImage runs on any Linux without installation. Code signing prevents OS security warnings — required for distribution. `electron-updater` reads `latest.yml` from GitHub Releases to deliver silent background updates. Publishing is one command: `GH_TOKEN=... electron-builder --publish always`. CI automates the whole pipeline across all three platforms simultaneously.
