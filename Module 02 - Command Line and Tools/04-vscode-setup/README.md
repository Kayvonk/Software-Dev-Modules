# VSCode Setup

## What You'll Learn

- How to install and configure Visual Studio Code
- The essential VSCode interface: panels, editor, terminal, and sidebar
- Which extensions to install for a productive development environment
- How to customize settings, themes, and keybindings
- How to use the integrated terminal and version control panel

---

## Explanation

A **code editor** is where you'll spend the majority of your time as a developer. While you technically can write code in any text editor (even Notepad), a proper **IDE (Integrated Development Environment)** or advanced editor dramatically increases your productivity by providing syntax highlighting, code completion, error detection, debugging tools, and integration with terminals and version control — all in one place.

**Visual Studio Code (VSCode)** has become the most popular code editor in the world, used by beginners and professionals alike. It's free, open-source, cross-platform (Windows, macOS, Linux), and extensible through a massive marketplace of extensions. Unlike heavyweight IDEs like Visual Studio or IntelliJ, VSCode starts fast, stays lightweight, and can be configured to support virtually any programming language or workflow.

VSCode's power comes from its **extension ecosystem**. Out of the box it's a capable editor, but extensions add language-specific intelligence (autocomplete, linting, formatting), Git integration, Docker support, live collaboration, database viewers, and much more. The key is knowing which extensions are worth installing and which ones just add noise. This lesson covers the essential setup for a developer who will be working with Python, JavaScript, Git, and general web development.

The **integrated terminal** is one of VSCode's most important features. Instead of switching between your editor and a separate terminal window, you can run commands right inside VSCode with `Ctrl+`` ` (backtick). This keeps your workflow in one place and lets you run code, manage Git, and install packages without leaving the editor.

---

## Key Concepts

### Installing VSCode

```
Download: https://code.visualstudio.com

Windows: Run the installer, check "Add to PATH" during install
macOS:   Drag to Applications. Then open Command Palette →
         Shell Command: Install 'code' command in PATH
Linux:   Use the .deb or .rpm package, or:
         sudo snap install code --classic
```

Verify installation:
```bash
code --version
# Expected output: 1.8x.x  (or similar)
```

Open a folder from the terminal:
```bash
code .              # open current directory in VSCode
code myfile.py      # open a specific file
code /path/to/dir   # open a specific directory
```

### The VSCode Interface

```
┌─────────────────────────────────────────────────────┐
│  Menu Bar                                           │
├───────┬─────────────────────────────────────────────┤
│       │  EXPLORER (files)    │                      │
│ Acti- │  ├── src/            │   EDITOR             │
│ vity  │  │   ├── main.py     │                      │
│ Bar   │  │   └── utils.py    │   (your code goes    │
│       │  └── README.md       │    here)             │
│  [ ]  │                      │                      │
│  [ ]  ├──────────────────────┤                      │
│  [ ]  │  OUTLINE             │                      │
│  [ ]  │  TIMELINE            │                      │
│  [ ]  ├──────────────────────┴──────────────────────┤
│       │  INTEGRATED TERMINAL                        │
│       │  $ █                                        │
└───────┴─────────────────────────────────────────────┘

Activity Bar icons (left column):
  Explorer      (files & folders)
  Search        (find in files)
  Source Control (git)
  Run & Debug
  Extensions
```

### Essential Keyboard Shortcuts

```
Ctrl+Shift+P    → Command Palette (search all commands)
Ctrl+P          → Quick Open (search files by name)
Ctrl+`          → Toggle integrated terminal
Ctrl+Shift+`    → New terminal instance
Ctrl+/          → Toggle line comment
Ctrl+Shift+/    → Toggle block comment
Alt+Up/Down     → Move line up/down
Shift+Alt+Up/Down → Copy line up/down
Ctrl+D          → Select next occurrence of selection
Ctrl+Shift+L    → Select all occurrences
Ctrl+B          → Toggle sidebar
Ctrl+Shift+E    → Focus Explorer
Ctrl+Shift+F    → Find in files
Ctrl+,          → Open Settings
Ctrl+Shift+X    → Open Extensions panel
F2              → Rename symbol (refactor)
F12             → Go to definition
Alt+F12         → Peek definition
Ctrl+G          → Go to line number
Ctrl+Home/End   → Jump to top/bottom of file
```

**macOS:** Replace `Ctrl` with `Cmd` for most shortcuts.

### Essential Extensions

Install via the Extensions panel (`Ctrl+Shift+X`) or command line:

```bash
# Install extensions from the terminal
code --install-extension <extension-id>
```

**Universal (all developers):**
```
Extension ID                              Purpose
─────────────────────────────────────────────────────────
esbenp.prettier-vscode                    Code formatter
streetsidesoftware.code-spell-checker    Spell check in code
eamodio.gitlens                          Advanced Git blame/history
GitHub.vscode-pull-request-github        GitHub PR integration
usernamehw.errorlens                     Show errors inline in editor
```

**Python:**
```
ms-python.python                          Python language support
ms-python.pylint                          Linting
ms-python.black-formatter                 Auto-formatting
```

**Web Development:**
```
dbaeumer.vscode-eslint                    JavaScript linting
bradlc.vscode-tailwindcss                 Tailwind CSS intellisense
ritwickdey.LiveServer                     Live reload server for HTML/CSS
formulahendry.auto-rename-tag             Auto rename matching HTML tags
```

**General utility:**
```
PKief.material-icon-theme                 Better file icons
zhuangtongfa.material-theme              Clean dark theme
```

### Settings Configuration

Open Settings: `Ctrl+,` or `File > Preferences > Settings`

For precise control, edit `settings.json` directly (`Ctrl+Shift+P` → "Open User Settings JSON"):

```json
{
  "editor.fontSize": 14,
  "editor.tabSize": 4,
  "editor.insertSpaces": true,
  "editor.wordWrap": "on",
  "editor.formatOnSave": true,
  "editor.defaultFormatter": "esbenp.prettier-vscode",
  "editor.minimap.enabled": true,
  "editor.lineNumbers": "on",
  "editor.renderWhitespace": "boundary",
  "editor.bracketPairColorization.enabled": true,
  "editor.guides.bracketPairs": true,
  "files.autoSave": "afterDelay",
  "files.autoSaveDelay": 1000,
  "terminal.integrated.fontSize": 13,
  "workbench.colorTheme": "One Dark Pro",
  "workbench.iconTheme": "material-icon-theme",
  "[python]": {
    "editor.defaultFormatter": "ms-python.black-formatter"
  }
}
```

### Workspace Settings vs. User Settings

```
User Settings     → Apply to ALL projects
                    Location: ~/.config/Code/User/settings.json (Linux)
                              ~/Library/Application Support/Code/User/ (Mac)
                              %APPDATA%\Code\User\ (Windows)

Workspace Settings → Apply only to the current project
                    Location: .vscode/settings.json in project root
                    Committed to the repo with your code

Recommended: put project-specific settings in .vscode/settings.json
so your whole team uses the same config.
```

---

## Try It

### Exercise 1 — Install VSCode and Configure It

1. Download and install VSCode from https://code.visualstudio.com
2. Verify you can open it from the terminal: `code --version`
3. Install at least these two extensions:
   ```bash
   code --install-extension esbenp.prettier-vscode
   code --install-extension eamodio.gitlens
   ```
4. Open Settings (`Ctrl+,`) and configure:
   - Font size to 14
   - Tab size to 4
   - Enable "Format On Save"
5. Choose a color theme: `Ctrl+Shift+P` → "Color Theme" → browse and pick one you like

---

### Exercise 2 — Use the Integrated Terminal

1. Open VSCode and open a folder: `File > Open Folder`
2. Open the integrated terminal: `` Ctrl+` ``
3. Run a few commands from the previous lessons directly in VSCode's terminal:
   ```bash
   pwd
   ls -la
   echo "I'm coding inside VSCode!"
   ```
4. Split the terminal: click the split button (or `Ctrl+Shift+5` on some systems) to have two terminals side by side
5. In the second terminal, run a long command:
   ```bash
   python3 -m http.server 8080
   ```
6. Open your browser and go to `http://localhost:8080` — you should see a directory listing

---

### Exercise 3 — Explore Multi-Cursor Editing

Multi-cursor editing is one of the most powerful VSCode features:

1. Create a new file in VSCode (`Ctrl+N`)
2. Paste this text:
   ```
   firstName: Alice
   firstName: Bob
   firstName: Carol
   firstName: Dave
   ```
3. Click on the first `firstName`
4. Press `Ctrl+D` three times — it will select each subsequent `firstName`
5. Now type `name` — all four are renamed at once!

Also try:
- `Alt+Click` to place cursors at multiple positions
- `Ctrl+Shift+L` to select ALL occurrences of the current selection
- `Alt+Up/Down` to move a selected line up or down

---

## Summary

VSCode is the industry-standard code editor for most modern development workflows. Its combination of a clean interface, an integrated terminal, powerful keyboard shortcuts, and an enormous extension marketplace makes it suitable for every language and project type covered in this curriculum. Investing time to configure it well — correct formatter, useful extensions, comfortable theme — pays dividends in productivity every single day you write code.
