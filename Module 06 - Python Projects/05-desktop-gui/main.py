"""
Lesson 05: Desktop GUI — Note-Taking App
Module 06 — Python Projects

A complete tkinter note-taking application with:
  - Listbox + Text area layout (notes list on the left, edit area on the right)
  - New, Save, Delete toolbar buttons
  - Keyboard shortcuts: Ctrl+N (new), Ctrl+S (save), Delete (delete selected)
  - Persistent storage in notes.json
  - Auto-generated title from the first line of each note
  - Unsaved changes prompt on close
  - Auto-select first note on startup

No third-party dependencies — tkinter ships with Python.

Run:
    python main.py
"""

import json
import tkinter as tk
from tkinter import messagebox, ttk
from datetime import datetime
from pathlib import Path


# ─────────────────────────────────────────────────────────────────────────────
# STORAGE
# ─────────────────────────────────────────────────────────────────────────────

NOTES_FILE = Path(__file__).parent / "notes.json"

def load_notes() -> list[dict]:
    """Load notes from disk. Return [] if file doesn't exist."""
    if not NOTES_FILE.exists():
        return []
    try:
        return json.loads(NOTES_FILE.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return []

def save_notes(notes: list[dict]) -> None:
    NOTES_FILE.write_text(
        json.dumps(notes, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )

def title_from_content(content: str) -> str:
    """Extract the first non-empty line as the note title."""
    for line in content.splitlines():
        stripped = line.strip()
        if stripped:
            return stripped[:60]     # cap at 60 characters
    return "Untitled"


# ─────────────────────────────────────────────────────────────────────────────
# MAIN APPLICATION CLASS
# ─────────────────────────────────────────────────────────────────────────────

class NoteApp(tk.Tk):
    """
    The main application window.

    Inheriting from tk.Tk means this class IS the window. We set it up
    in __init__ and hand control to mainloop() at the end.
    """

    def __init__(self) -> None:
        super().__init__()

        # ── Window setup ─────────────────────────────────────────────────────
        self.title("Notes")
        self.geometry("900x600")
        self.minsize(600, 400)

        # ── Application state ────────────────────────────────────────────────
        self.notes: list[dict] = load_notes()
        self._dirty = False          # True if the current note has unsaved changes
        self._current_id: int | None = None   # ID of the note being edited

        # ── Build the UI ─────────────────────────────────────────────────────
        self._build_menu()
        self._build_toolbar()
        self._build_layout()

        # ── Keyboard shortcuts ───────────────────────────────────────────────
        self.bind("<Control-n>", lambda e: self.cmd_new())
        self.bind("<Control-s>", lambda e: self.cmd_save())
        # Delete key on the listbox is handled there

        # ── Close prompt ─────────────────────────────────────────────────────
        self.protocol("WM_DELETE_WINDOW", self._on_close)

        # ── Populate and select ───────────────────────────────────────────────
        self._refresh_list()
        if self.notes:
            self._select_note_by_index(0)

    # ── UI CONSTRUCTION ───────────────────────────────────────────────────────

    def _build_menu(self) -> None:
        """Menu bar — File and Edit menus."""
        menubar = tk.Menu(self)

        file_menu = tk.Menu(menubar, tearoff=False)
        file_menu.add_command(label="New Note",  accelerator="Ctrl+N", command=self.cmd_new)
        file_menu.add_command(label="Save Note", accelerator="Ctrl+S", command=self.cmd_save)
        file_menu.add_separator()
        file_menu.add_command(label="Exit",      command=self._on_close)
        menubar.add_cascade(label="File", menu=file_menu)

        edit_menu = tk.Menu(menubar, tearoff=False)
        edit_menu.add_command(label="Delete Note", command=self.cmd_delete)
        menubar.add_cascade(label="Edit", menu=edit_menu)

        self.config(menu=menubar)

    def _build_toolbar(self) -> None:
        """Top toolbar with New / Save / Delete buttons."""
        toolbar = tk.Frame(self, bd=1, relief=tk.FLAT, bg="#f0f0f0")
        toolbar.pack(side=tk.TOP, fill=tk.X)

        btn_style = {"padx": 10, "pady": 4, "relief": tk.FLAT, "bg": "#f0f0f0",
                     "activebackground": "#d0d0d0", "cursor": "hand2"}

        tk.Button(toolbar, text="+ New",  command=self.cmd_new,    **btn_style).pack(side=tk.LEFT, padx=(4, 0), pady=2)
        tk.Button(toolbar, text="Save",   command=self.cmd_save,   **btn_style).pack(side=tk.LEFT, pady=2)
        tk.Button(toolbar, text="Delete", command=self.cmd_delete,
                  fg="#cc0000", **btn_style).pack(side=tk.LEFT, pady=2)

        # Status label on the right side of the toolbar
        self.status_var = tk.StringVar(value="Ready")
        status_lbl = tk.Label(toolbar, textvariable=self.status_var,
                              bg="#f0f0f0", fg="#666666", font=("", 9))
        status_lbl.pack(side=tk.RIGHT, padx=8)

    def _build_layout(self) -> None:
        """Main content area: notes list on the left, editor on the right."""
        # PanedWindow lets the user drag the divider between the two panes
        paned = tk.PanedWindow(self, orient=tk.HORIZONTAL, sashwidth=4,
                               sashrelief=tk.FLAT, bg="#cccccc")
        paned.pack(fill=tk.BOTH, expand=True)

        # ── Left pane: notes list ────────────────────────────────────────────
        left_frame = tk.Frame(paned, bg="white")
        paned.add(left_frame, minsize=160, width=220)

        search_frame = tk.Frame(left_frame, bg="white")
        search_frame.pack(fill=tk.X, padx=4, pady=4)
        self.search_var = tk.StringVar()
        self.search_var.trace_add("write", self._on_search_change)
        search_entry = tk.Entry(search_frame, textvariable=self.search_var,
                                 relief=tk.FLAT, bg="#eeeeee", fg="#333333")
        search_entry.pack(fill=tk.X, ipady=4)
        search_entry.insert(0, "Search...")
        search_entry.bind("<FocusIn>",  lambda e: search_entry.delete(0, tk.END) if search_entry.get() == "Search..." else None)
        search_entry.bind("<FocusOut>", lambda e: search_entry.insert(0, "Search...") if not search_entry.get() else None)

        list_frame = tk.Frame(left_frame, bg="white")
        list_frame.pack(fill=tk.BOTH, expand=True)

        scrollbar = tk.Scrollbar(list_frame, orient=tk.VERTICAL)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        self.listbox = tk.Listbox(
            list_frame,
            yscrollcommand=scrollbar.set,
            selectbackground="#4a90d9",
            selectforeground="white",
            activestyle="none",
            relief=tk.FLAT,
            bd=0,
            font=("", 10),
            bg="white",
        )
        self.listbox.pack(fill=tk.BOTH, expand=True)
        scrollbar.config(command=self.listbox.yview)

        self.listbox.bind("<<ListboxSelect>>", self._on_list_select)
        self.listbox.bind("<Delete>",           lambda e: self.cmd_delete())
        self.listbox.bind("<Return>",           lambda e: self.editor.focus_set())

        # ── Right pane: editor ───────────────────────────────────────────────
        right_frame = tk.Frame(paned, bg="white")
        paned.add(right_frame, minsize=300)

        # Title label above the text area
        self.title_var = tk.StringVar(value="Select or create a note")
        title_lbl = tk.Label(right_frame, textvariable=self.title_var,
                             font=("", 13, "bold"), bg="white", anchor="w",
                             padx=10, pady=6)
        title_lbl.pack(fill=tk.X)

        tk.Frame(right_frame, height=1, bg="#dddddd").pack(fill=tk.X)

        editor_frame = tk.Frame(right_frame, bg="white")
        editor_frame.pack(fill=tk.BOTH, expand=True)

        v_scroll = tk.Scrollbar(editor_frame, orient=tk.VERTICAL)
        v_scroll.pack(side=tk.RIGHT, fill=tk.Y)

        self.editor = tk.Text(
            editor_frame,
            yscrollcommand=v_scroll.set,
            wrap=tk.WORD,
            relief=tk.FLAT,
            bd=0,
            padx=12,
            pady=10,
            font=("", 11),
            bg="white",
            fg="#222222",
            insertbackground="#333333",
            undo=True,                # enable Ctrl+Z
        )
        self.editor.pack(fill=tk.BOTH, expand=True)
        v_scroll.config(command=self.editor.yview)

        # Track modifications to set the dirty flag
        self.editor.bind("<<Modified>>", self._on_editor_modified)

    # ── COMMANDS ──────────────────────────────────────────────────────────────

    def cmd_new(self) -> None:
        """Create a new blank note."""
        if self._dirty and not self._confirm_discard():
            return

        new_note = {
            "id":      self._next_id(),
            "title":   "Untitled",
            "content": "",
            "created": datetime.now().isoformat(timespec="seconds"),
            "updated": datetime.now().isoformat(timespec="seconds"),
        }
        self.notes.insert(0, new_note)    # new notes go to the top
        save_notes(self.notes)
        self._refresh_list()
        self._select_note_by_index(0)
        self.editor.focus_set()
        self._set_status("New note created")

    def cmd_save(self) -> None:
        """Save the current note."""
        if self._current_id is None:
            return

        content = self.editor.get("1.0", tk.END).rstrip("\n")
        title   = title_from_content(content)

        for note in self.notes:
            if note["id"] == self._current_id:
                note["content"] = content
                note["title"]   = title
                note["updated"] = datetime.now().isoformat(timespec="seconds")
                break

        save_notes(self.notes)
        self._dirty = False
        self.title_var.set(title)
        self._refresh_list(keep_selection=True)
        self._set_status(f"Saved: {title}")

    def cmd_delete(self) -> None:
        """Delete the currently selected note after confirmation."""
        if self._current_id is None:
            return

        title = self._current_title()
        if not messagebox.askyesno(
            "Delete note",
            f'Permanently delete "{title}"?',
            icon="warning",
        ):
            return

        self.notes = [n for n in self.notes if n["id"] != self._current_id]
        save_notes(self.notes)
        self._current_id = None
        self._dirty      = False
        self._refresh_list()

        if self.notes:
            self._select_note_by_index(0)
        else:
            self._clear_editor()

        self._set_status("Note deleted")

    # ── INTERNAL HELPERS ──────────────────────────────────────────────────────

    def _next_id(self) -> int:
        return max((n["id"] for n in self.notes), default=0) + 1

    def _current_title(self) -> str:
        for note in self.notes:
            if note["id"] == self._current_id:
                return note["title"]
        return "Untitled"

    def _refresh_list(self, keep_selection: bool = False) -> None:
        """Repopulate the listbox from self.notes (filtered by search term)."""
        query   = self.search_var.get().strip().lower()
        if query in ("", "search..."):
            visible = self.notes
        else:
            visible = [
                n for n in self.notes
                if query in n["title"].lower() or query in n["content"].lower()
            ]

        self._visible_notes = visible   # store for index → note mapping

        # Remember current selection index
        sel = self.listbox.curselection()
        prev_index = sel[0] if sel else None

        self.listbox.delete(0, tk.END)
        for note in visible:
            self.listbox.insert(tk.END, f"  {note['title']}")

        if keep_selection and self._current_id is not None:
            for i, note in enumerate(visible):
                if note["id"] == self._current_id:
                    self.listbox.selection_set(i)
                    self.listbox.see(i)
                    break

    def _select_note_by_index(self, index: int) -> None:
        """Programmatically select a note by its listbox index."""
        if not self._visible_notes:
            return
        index = max(0, min(index, len(self._visible_notes) - 1))
        self.listbox.selection_clear(0, tk.END)
        self.listbox.selection_set(index)
        self.listbox.see(index)
        self._load_note(self._visible_notes[index])

    def _load_note(self, note: dict) -> None:
        """Load note content into the editor."""
        self._current_id = note["id"]
        self._dirty      = False

        self.editor.config(state=tk.NORMAL)
        self.editor.delete("1.0", tk.END)
        self.editor.insert("1.0", note["content"])

        # Reset the modified flag that <<Modified>> watches
        self.editor.edit_modified(False)

        self.title_var.set(note["title"])
        self._set_status(f"Loaded: {note['title']}")

    def _clear_editor(self) -> None:
        """Clear the editor when there are no notes."""
        self._current_id = None
        self.editor.delete("1.0", tk.END)
        self.title_var.set("No notes — press Ctrl+N to create one")

    def _confirm_discard(self) -> bool:
        """Ask user if they want to discard unsaved changes. Returns True = discard."""
        return messagebox.askyesno(
            "Unsaved changes",
            "You have unsaved changes. Discard them?",
            icon="warning",
        )

    def _set_status(self, message: str) -> None:
        self.status_var.set(message)
        # Clear the status after 3 seconds
        self.after(3000, lambda: self.status_var.set("Ready"))

    # ── EVENT HANDLERS ────────────────────────────────────────────────────────

    def _on_list_select(self, event=None) -> None:
        """User clicked a note in the list."""
        sel = self.listbox.curselection()
        if not sel:
            return
        index    = sel[0]
        if not self._visible_notes or index >= len(self._visible_notes):
            return
        note     = self._visible_notes[index]
        if note["id"] == self._current_id:
            return   # same note — do nothing

        if self._dirty and not self._confirm_discard():
            # Re-select the previous note in the list
            for i, n in enumerate(self._visible_notes):
                if n["id"] == self._current_id:
                    self.listbox.selection_clear(0, tk.END)
                    self.listbox.selection_set(i)
                    break
            return

        self._load_note(note)

    def _on_editor_modified(self, event=None) -> None:
        """Called whenever the Text widget content changes."""
        if self.editor.edit_modified():
            self._dirty = True
            self.editor.edit_modified(False)   # reset the flag

    def _on_search_change(self, *args) -> None:
        self._refresh_list()

    def _on_close(self) -> None:
        """Handle window close — prompt if unsaved changes exist."""
        if self._dirty:
            response = messagebox.askyesnocancel(
                "Unsaved changes",
                "You have unsaved changes.\n\nSave before closing?",
                icon="warning",
            )
            if response is None:       # Cancel
                return
            if response:               # Yes — save first
                self.cmd_save()
        self.destroy()


# ─────────────────────────────────────────────────────────────────────────────
# ENTRY POINT
# ─────────────────────────────────────────────────────────────────────────────

def main() -> None:
    app = NoteApp()
    app.mainloop()   # starts the event loop — blocks until the window closes


if __name__ == "__main__":
    main()


# ─────────────────────────────────────────────────────────────────────────────
# Exercise:
# 1. Add a word count label at the bottom of the editor that updates in real
#    time as the user types (use the <<Modified>> event and after() to avoid
#    updating on every single keystroke).
#
# 2. Add a "duplicate note" button that copies the current note's content
#    into a new note with "Copy of " prepended to the title.
# ─────────────────────────────────────────────────────────────────────────────
