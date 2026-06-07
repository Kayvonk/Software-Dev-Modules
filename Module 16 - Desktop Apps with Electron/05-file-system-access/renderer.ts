// 16-05: File System Access — Renderer Process
// The renderer has NO direct file system access.
// All file operations go through window.electronAPI (the preload bridge).

// ─── State ────────────────────────────────────────────────────────────────────
let currentDirectory: string | null = null;
let currentFile: string | null = null;
let isModified = false;

// ─── DOM References ───────────────────────────────────────────────────────────
const fileList = document.getElementById("file-list") as HTMLElement;
const fileContent = document.getElementById("file-content") as HTMLTextAreaElement;
const openFolderBtn = document.getElementById("open-folder") as HTMLButtonElement;
const saveBtn = document.getElementById("save-btn") as HTMLButtonElement;
const navPath = document.getElementById("nav-path") as HTMLElement;
const statusMsg = document.getElementById("status-msg") as HTMLElement;
const fileTitle = document.getElementById("file-title") as HTMLElement;

// ─── Helpers ──────────────────────────────────────────────────────────────────
function setStatus(message: string): void {
  statusMsg.textContent = message;
}

function formatSize(bytes: number): string {
  if (bytes === 0) return "—";
  if (bytes < 1024) return `${bytes} B`;
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
  return `${(bytes / 1024 / 1024).toFixed(1)} MB`;
}

function formatDate(isoString: string): string {
  return new Date(isoString).toLocaleDateString("en-US", {
    month: "short",
    day: "numeric",
    year: "numeric",
  });
}

// ─── File List Rendering ──────────────────────────────────────────────────────
function renderFileList(entries: Array<{
  name: string;
  path: string;
  isDirectory: boolean;
  size: number;
  modified: string;
}>): void {
  fileList.innerHTML = "";

  if (entries.length === 0) {
    fileList.innerHTML = '<div class="empty-msg">Empty directory</div>';
    return;
  }

  for (const entry of entries) {
    const item = document.createElement("div");
    item.className = `file-item ${entry.isDirectory ? "is-dir" : "is-file"}`;

    const icon = entry.isDirectory ? "&#128193;" : "&#128196;";
    item.innerHTML = `
      <span class="file-icon">${icon}</span>
      <span class="file-name">${entry.name}</span>
      <span class="file-meta">${entry.isDirectory ? "" : formatSize(entry.size)}</span>
    `;

    item.addEventListener("click", async () => {
      if (entry.isDirectory) {
        await navigateTo(entry.path);
      } else {
        await openFile(entry.path);
      }
    });

    fileList.appendChild(item);
  }
}

// ─── Navigation ───────────────────────────────────────────────────────────────
async function navigateTo(dirPath: string): Promise<void> {
  try {
    setStatus(`Loading ${dirPath}...`);

    // All IPC calls go through window.electronAPI
    const entries = await window.electronAPI.listDirectory(dirPath);

    if (!entries) {
      setStatus("Failed to list directory");
      return;
    }

    // Stop watching the old directory
    if (currentDirectory) {
      await window.electronAPI.unwatchDirectory(currentDirectory);
    }

    currentDirectory = dirPath;
    navPath.textContent = dirPath;
    renderFileList(entries);

    // Start watching for changes
    await window.electronAPI.watchDirectory(dirPath);
    setStatus(`${entries.length} items`);
  } catch (error) {
    const msg = error instanceof Error ? error.message : "Unknown error";
    setStatus(`Error: ${msg}`);
  }
}

async function openFile(filePath: string): Promise<void> {
  // Warn if there are unsaved changes
  if (isModified) {
    const confirmed = window.confirm("You have unsaved changes. Discard and open new file?");
    if (!confirmed) return;
  }

  try {
    setStatus(`Reading ${filePath}...`);
    const result = await window.electronAPI.readFile(filePath);

    if (!result) {
      setStatus("Cannot read this file type");
      return;
    }

    currentFile = result.path;
    fileContent.value = result.content;
    fileTitle.textContent = filePath.split(/[\\/]/).pop() ?? filePath;
    isModified = false;
    saveBtn.disabled = false;
    setStatus(`Opened: ${filePath}`);
  } catch (error) {
    const msg = error instanceof Error ? error.message : "Unknown error";
    setStatus(`Error: ${msg}`);
  }
}

// ─── Event Handlers ───────────────────────────────────────────────────────────
openFolderBtn.addEventListener("click", async () => {
  const entries = await window.electronAPI.listDirectory();
  if (!entries) {
    setStatus("Folder selection cancelled");
    return;
  }
  // navigateTo expects a path — extract from the first entry or use IPC
  // (simplified: the listDirectory with no args opens a dialog and returns entries)
  // In a real app, you'd get the selected path back separately
  setStatus(`${entries.length} items`);
  renderFileList(entries as any);
});

saveBtn.addEventListener("click", async () => {
  if (!currentFile) return;

  try {
    const result = await window.electronAPI.writeFile(currentFile, fileContent.value);
    if (result.success) {
      isModified = false;
      setStatus("Saved");
    } else {
      setStatus(`Save failed: ${result.error}`);
    }
  } catch (error) {
    setStatus("Save error");
  }
});

fileContent.addEventListener("input", () => {
  if (!isModified) {
    isModified = true;
    saveBtn.textContent = "Save *";
  }
});

// ─── Listen for directory change events from main process ─────────────────────
// The main process sends "directory-changed" when fs.watch detects a change.
// We need to listen for it via ipcRenderer.on in the preload, exposed to us as a method.
window.electronAPI.onDirectoryChanged(async ({ dirPath }) => {
  if (dirPath === currentDirectory) {
    // Refresh the file list without changing the selected file
    const entries = await window.electronAPI.listDirectory(dirPath);
    if (entries) {
      renderFileList(entries as any);
      setStatus(`Directory updated`);
    }
  }
});

// ─── Initialize ───────────────────────────────────────────────────────────────
async function init(): Promise<void> {
  setStatus("Click 'Open Folder' to browse files");
  fileContent.placeholder = "Select a text file to view its contents";
  saveBtn.disabled = true;
}

init();
