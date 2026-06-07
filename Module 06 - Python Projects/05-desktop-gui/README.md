# Desktop GUI — Note-Taking App

## What You'll Learn

- The tkinter widget toolkit (ships with Python — no install needed)
- The event loop and how GUI programs are structured differently from scripts
- Common layout managers: `pack` and `PanedWindow`
- Key widgets: `Frame`, `Label`, `Button`, `Text`, `Listbox`, `Scrollbar`
- `StringVar` — a tkinter observable variable that automatically updates labels
- Event bindings: mouse clicks, keyboard shortcuts, window close
- Persistent storage with JSON

## Explanation

GUI programs work differently from scripts. Instead of running top-to-bottom
and exiting, a GUI program:

1. Creates widgets (windows, buttons, text areas)
2. Binds event handlers (functions to call when events happen)
3. Enters the **event loop** (`mainloop()`) — this loops forever, waiting for
   events (mouse clicks, key presses, window resize) and calling the registered handlers

The event loop is invisible but it's the heart of every GUI app.

## Key Concepts

**The event loop:**

```python
import tkinter as tk

root = tk.Tk()
root.title("My App")
root.geometry("800x600")

# ... create widgets and bind events ...

root.mainloop()   # blocks here until the window is closed
```

**Common widgets:**

```python
# Label — display text
lbl = tk.Label(root, text="Hello", font=("", 14, "bold"), bg="white")
lbl.pack(padx=10, pady=5)

# Button — clickable element
btn = tk.Button(root, text="Click me", command=my_function)
btn.pack()

# Text — multi-line editable text area
editor = tk.Text(root, wrap=tk.WORD, font=("", 11))
editor.pack(fill=tk.BOTH, expand=True)
content = editor.get("1.0", tk.END)   # read all text
editor.insert("1.0", "Hello!")        # insert at position row.col
editor.delete("1.0", tk.END)          # clear

# Listbox — scrollable list of items
listbox = tk.Listbox(root, selectmode=tk.SINGLE)
listbox.insert(tk.END, "Item 1")
listbox.insert(tk.END, "Item 2")
```

**Layout managers:**

```python
# pack — stack widgets in a direction
tk.Label(root, text="Top").pack(side=tk.TOP, fill=tk.X)
tk.Label(root, text="Left").pack(side=tk.LEFT, fill=tk.Y)

# PanedWindow — two resizable panes with a draggable divider
paned = tk.PanedWindow(root, orient=tk.HORIZONTAL, sashwidth=4)
paned.add(left_frame, minsize=200, width=250)
paned.add(right_frame, minsize=400)
paned.pack(fill=tk.BOTH, expand=True)

# grid — row/column layout
tk.Label(root, text="Name").grid(row=0, column=0, sticky="w")
tk.Entry(root).grid(row=0, column=1, sticky="ew")
root.columnconfigure(1, weight=1)   # column 1 expands
```

**`StringVar` — observable variables that auto-update labels:**

```python
title_var = tk.StringVar(value="No note selected")
lbl = tk.Label(root, textvariable=title_var)   # bound to the variable

# Later, updating the variable automatically updates the label:
title_var.set("My First Note")   # label text changes immediately
```

**Event bindings:**

```python
# Keyboard shortcut
root.bind("<Control-s>", lambda event: save())
root.bind("<Control-n>", lambda event: new_note())

# Widget-specific events
listbox.bind("<<ListboxSelect>>", on_select)  # fires when selection changes
editor.bind("<<Modified>>",       on_edit)    # fires when content changes
text_widget.bind("<KeyRelease>",  on_key)     # fires after any key release

# Window close
root.protocol("WM_DELETE_WINDOW", on_close)
```

**Scrollbars — connect to a scrollable widget:**

```python
scrollbar = tk.Scrollbar(frame, orient=tk.VERTICAL)
scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

listbox = tk.Listbox(frame, yscrollcommand=scrollbar.set)
listbox.pack(fill=tk.BOTH, expand=True)

scrollbar.config(command=listbox.yview)   # link them together
```

**`after()` — schedule a callback after a delay:**

```python
# Clear a status message after 3 seconds (non-blocking):
root.after(3000, lambda: status_var.set("Ready"))

# Don't use time.sleep() in GUI code — it freezes the event loop!
```

**Inheriting from `tk.Tk`:**

```python
class MyApp(tk.Tk):
    def __init__(self):
        super().__init__()   # creates the window
        self.title("My App")
        self._build_widgets()

    def _build_widgets(self): ...

app = MyApp()
app.mainloop()
```

## Try It

```bash
python main.py
```

Try all the features:
- `Ctrl+N` — new note
- Type a title on the first line, then content below
- `Ctrl+S` — save (notice the listbox title updates)
- Click different notes in the list
- Try closing without saving — the dialog should appear
- Use the search box to filter notes by keyword

## Summary

| Concept | Widget / method |
|---|---|
| Main window | `tk.Tk()` |
| Event loop | `root.mainloop()` |
| Label | `tk.Label(parent, text=...)` |
| Editable text | `tk.Text(parent, wrap=tk.WORD)` |
| List | `tk.Listbox(parent)` |
| Button | `tk.Button(parent, command=fn)` |
| Observable variable | `tk.StringVar()`, `textvariable=var` |
| Stack layout | `.pack(side=tk.LEFT, fill=tk.X)` |
| Resizable panes | `tk.PanedWindow` |
| Key binding | `widget.bind("<Control-s>", handler)` |
| Delayed callback | `root.after(ms, callback)` |
| Close hook | `root.protocol("WM_DELETE_WINDOW", handler)` |

tkinter is great for small tools — file converters, configuration editors,
log viewers. For larger applications, look at PyQt6 or wxPython.
