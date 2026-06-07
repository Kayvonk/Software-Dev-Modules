// 16-03: IPC Communication — Renderer Process
// This file runs in the Chromium renderer — it is a web page.
// It has NO access to Node.js, fs, or ipcRenderer directly.
// It can ONLY call functions on window.electronAPI (exposed by the preload).

// ─── State ────────────────────────────────────────────────────────────────────
let currentFilePath: string | null = null; // tracks the currently open file's path

// ─── DOM References ───────────────────────────────────────────────────────────
const textarea = document.getElementById("editor") as HTMLTextAreaElement;
const openBtn = document.getElementById("open-btn") as HTMLButtonElement;
const saveBtn = document.getElementById("save-btn") as HTMLButtonElement;
const saveAsBtn = document.getElementById("save-as-btn") as HTMLButtonElement;
const statusBar = document.getElementById("status-bar") as HTMLElement;
const filePathDisplay = document.getElementById("file-path") as HTMLElement;
const charCount = document.getElementById("char-count") as HTMLElement;
const versionInfo = document.getElementById("version-info") as HTMLElement;

// ─── Helpers ──────────────────────────────────────────────────────────────────
function setStatus(message: string, type: "info" | "success" | "error" = "info"): void {
  statusBar.textContent = message;
  statusBar.className = `status-bar status-${type}`;
}

function updateCharCount(): void {
  const count = textarea.value.length;
  const lines = textarea.value.split("\n").length;
  charCount.textContent = `${count} chars | ${lines} lines`;
}

function setCurrentFile(filePath: string | null): void {
  currentFilePath = filePath;
  filePathDisplay.textContent = filePath ?? "Unsaved file";
  document.title = filePath ? `${filePath.split(/[\\/]/).pop()} — File Editor` : "File Editor";
}

// ─── Event Handlers ───────────────────────────────────────────────────────────

// Open File — calls the main process via window.electronAPI
openBtn.addEventListener("click", async () => {
  try {
    setStatus("Opening file dialog...");
    // This call goes: renderer → preload → ipcRenderer.invoke → main process → ipcMain.handle
    const result = await window.electronAPI.readFile();

    if (!result) {
      setStatus("File open cancelled");
      return;
    }

    textarea.value = result.content;
    setCurrentFile(result.filePath);
    updateCharCount();
    setStatus(`Opened: ${result.filePath}`, "success");
  } catch (error) {
    const message = error instanceof Error ? error.message : "Unknown error";
    setStatus(`Error opening file: ${message}`, "error");
  }
});

// Save File — saves to current path or opens a save dialog if new file
saveBtn.addEventListener("click", async () => {
  try {
    setStatus("Saving...");
    const result = await window.electronAPI.saveFile(currentFilePath, textarea.value);

    if (result.cancelled) {
      setStatus("Save cancelled");
      return;
    }

    if (!result.success) {
      setStatus(`Save failed: ${result.error}`, "error");
      return;
    }

    if (result.filePath) {
      setCurrentFile(result.filePath);
    }
    setStatus("Saved successfully", "success");
  } catch (error) {
    const message = error instanceof Error ? error.message : "Unknown error";
    setStatus(`Error saving: ${message}`, "error");
  }
});

// Save As — always opens a save dialog (passes null as filePath)
saveAsBtn.addEventListener("click", async () => {
  try {
    const result = await window.electronAPI.saveFile(null, textarea.value);

    if (result.cancelled) {
      setStatus("Save As cancelled");
      return;
    }

    if (!result.success) {
      setStatus(`Save failed: ${result.error}`, "error");
      return;
    }

    if (result.filePath) {
      setCurrentFile(result.filePath);
    }
    setStatus("Saved successfully", "success");
  } catch (error) {
    const message = error instanceof Error ? error.message : "Unknown error";
    setStatus(`Error saving: ${message}`, "error");
  }
});

// Update character count as user types
textarea.addEventListener("input", updateCharCount);

// ─── Initialization ───────────────────────────────────────────────────────────
async function init(): Promise<void> {
  // Load version info from the main process
  try {
    const versions = await window.electronAPI.getAppVersion();
    versionInfo.textContent = `Electron ${versions.electron} | Node ${versions.node} | ${versions.platform}`;
  } catch {
    versionInfo.textContent = "Version info unavailable";
  }

  // Set initial state
  setStatus("Ready — open a file to begin");
  setCurrentFile(null);
  updateCharCount();
}

init();
