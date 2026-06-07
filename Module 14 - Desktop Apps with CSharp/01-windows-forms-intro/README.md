# Windows Forms Introduction

## What You'll Learn
- The history of Windows Forms and why it is still relevant
- How to create a WinForms app in code (without the designer)
- Common controls: `Form`, `Button`, `Label`, `TextBox`, `StatusStrip`
- Layout with `TableLayoutPanel` and `FlowLayoutPanel`
- The event-driven programming model
- `Application.EnableVisualStyles()` and why it matters

---

## Explanation

### History

Windows Forms (WinForms) was introduced in 2002 as part of .NET Framework 1.0. It is a wrapper around the Win32 API and the native Windows controls — the same controls that Windows itself uses. WinForms apps are Windows-only.

Despite its age, WinForms is still actively maintained in .NET 8 and is widely used in:
- Enterprise line-of-business (LOB) applications
- Internal tools at companies running on Windows
- Legacy applications being migrated from VB6 or .NET Framework
- Rapid prototyping of Windows desktop tools

### Designer vs Code

WinForms supports two workflows:
1. **Visual Studio Designer** — drag-and-drop controls onto a form surface. The designer generates code in a `Form1.Designer.cs` file.
2. **Code-first** — create all controls in code (as shown in this lesson). This is more verbose but easier to understand, diff, and review in source control.

Both are valid. In practice, many teams use the designer for initial layout and code for event logic.

### Event-Driven Programming

WinForms is built on the **event-driven model**:
1. The user interacts with a control (clicks a button, presses a key, moves the mouse).
2. Windows sends a **message** to the application's message queue.
3. The WinForms message loop (`Application.Run()`) processes messages and fires **events**.
4. Your **event handler** method is called.

```
User Action → Windows Message → Message Loop → Event → Your Handler
```

Every control exposes dozens of events. The most common:
| Event | Fired when |
|-------|-----------|
| `Click` | User clicks a `Button` |
| `TextChanged` | Text in a `TextBox` changes |
| `KeyDown` / `KeyUp` | Key is pressed / released |
| `FormClosing` | User tries to close the form |
| `Load` | Form finishes initializing |
| `Paint` | Control needs to redraw |

---

## Key Concepts

### Application Entry Point
```csharp
// Always call these before creating any Form
Application.EnableVisualStyles();                       // modern Windows theming
Application.SetCompatibleTextRenderingDefault(false);  // consistent font rendering

// Start the message loop — the app runs until this form closes
Application.Run(new MainForm());
```

### Creating a Form in Code
```csharp
public class MainForm : Form
{
    public MainForm()
    {
        Text        = "My Application";   // title bar text
        Size        = new Size(600, 400); // width, height in pixels
        StartPosition = FormStartPosition.CenterScreen;

        // Create a button
        var btn = new Button
        {
            Text     = "Click me",
            Location = new Point(100, 100),  // absolute position (avoid for flexible UIs)
            Size     = new Size(100, 32),
        };
        btn.Click += Button_Click;          // subscribe to event

        Controls.Add(btn);  // add to the form
    }

    private void Button_Click(object? sender, EventArgs e)
    {
        MessageBox.Show("You clicked me!");
    }
}
```

### TableLayoutPanel — Grid Layout
```csharp
// Avoids brittle absolute positioning.
// Controls resize proportionally with the form.
var grid = new TableLayoutPanel
{
    Dock        = DockStyle.Fill,   // fill the parent container
    ColumnCount = 2,
    RowCount    = 3,
    Padding     = new Padding(10),
};

// Define column widths
grid.ColumnStyles.Add(new ColumnStyle(SizeType.Absolute, 80));   // fixed 80px
grid.ColumnStyles.Add(new ColumnStyle(SizeType.Percent, 100));   // remaining %

// Define row heights
grid.RowStyles.Add(new RowStyle(SizeType.Absolute, 40));
grid.RowStyles.Add(new RowStyle(SizeType.Absolute, 40));
grid.RowStyles.Add(new RowStyle(SizeType.Percent, 100));

// Add controls at specific grid cells
grid.Controls.Add(myLabel,   column: 0, row: 0);
grid.Controls.Add(myTextBox, column: 1, row: 0);

// Span multiple columns
grid.Controls.Add(myButton, column: 0, row: 1);
grid.SetColumnSpan(myButton, 2);

Controls.Add(grid);
```

### Common Controls
```csharp
// TextBox — user input
var input = new TextBox
{
    PlaceholderText = "Enter name...",
    MaxLength       = 100,
    Dock            = DockStyle.Fill,
};

// Label — display text
var output = new Label
{
    Text      = "Result will appear here",
    TextAlign = ContentAlignment.MiddleCenter,
    Font      = new Font("Segoe UI", 12, FontStyle.Bold),
    ForeColor = Color.DarkBlue,
};

// Button
var btn = new Button
{
    Text = "Submit",
    UseVisualStyleBackColor = true,  // uses the OS theme color
};
btn.Click += OnSubmit;

// CheckBox
var chk = new CheckBox
{
    Text    = "Remember me",
    Checked = false,
};

// ComboBox (dropdown)
var combo = new ComboBox();
combo.Items.AddRange(new[] { "Option A", "Option B", "Option C" });
combo.SelectedIndex = 0;

// ListBox
var list = new ListBox();
list.Items.Add("Item 1");
list.Items.Add("Item 2");

// StatusStrip (bottom status bar)
var statusLabel = new ToolStripStatusLabel("Ready");
var strip = new StatusStrip();
strip.Items.Add(statusLabel);
```

### Event Handler Pattern
```csharp
// All Windows Forms event handlers follow this signature:
// void HandlerName(object? sender, EventArgs e)
//
// sender = the control that raised the event
// e = event-specific arguments (can be subclassed: KeyEventArgs, MouseEventArgs, etc.)

private void SubmitButton_Click(object? sender, EventArgs e)
{
    // sender is the Button — cast to access its properties:
    var button = (Button)sender!;
    button.Enabled = false;  // disable while processing

    // ... do work ...

    button.Enabled = true;
}

// Key events carry which key was pressed:
private void TextBox_KeyDown(object? sender, KeyEventArgs e)
{
    if (e.KeyCode == Keys.Enter)
    {
        e.SuppressKeyPress = true;  // prevent the ding sound
        Submit();
    }
    if (e.Control && e.KeyCode == Keys.A)
    {
        ((TextBox)sender!).SelectAll();  // Ctrl+A to select all
    }
}
```

---

## Common Mistakes

- **Not calling `Application.EnableVisualStyles()`.** Controls will look like Windows 95 without it. Always call this before `Application.Run()`.
- **Using absolute positioning (`Location = new Point(...)`) for layout.** The UI breaks when the form is resized. Use layout panels like `TableLayoutPanel` instead.
- **Creating a new `HttpClient` or `Form` inside event handlers in a loop.** Expensive objects should be created once and reused.
- **Performing long-running work on the UI thread.** This freezes the form. Use `async/await` or `BackgroundWorker`. Update UI controls only from the UI thread.
- **Forgetting to unsubscribe event handlers.** If a short-lived object subscribes to an event on a long-lived object, the short-lived object will not be garbage collected. Use `+=` and `-=`.
- **Accessing controls from a background thread.** WinForms controls are not thread-safe. Use `Control.Invoke()` or `BeginInvoke()` to marshal calls to the UI thread.

---

## Try It

1. Create a new WinForms project: `dotnet new winforms -n MyFirstWinForms`
2. Open `Form1.cs` and add a `Label`, `TextBox`, and `Button` in code.
3. Subscribe to the `Button.Click` event and display the TextBox content in the Label.
4. Add a `StatusStrip` with a status label that updates on each button click.
5. Add a `MenuStrip` with `File > Exit` that calls `Application.Exit()`.

---

## Summary

Windows Forms is a mature, well-supported framework for Windows desktop apps. It follows an event-driven model — controls raise events, and your handlers respond to them. Use `TableLayoutPanel` and `FlowLayoutPanel` for flexible, resize-friendly layouts instead of absolute positioning. Always call `Application.EnableVisualStyles()` before `Application.Run()`. Keep long-running work off the UI thread using `async/await`.
