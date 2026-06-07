// =============================================================================
// Module 14 - Lesson 01: Windows Forms Introduction
// A "Hello, [name]!" app demonstrating:
//   - Form creation, layout with TableLayoutPanel
//   - TextBox, Label, Button controls
//   - Event-driven programming (Click handler)
//   - Visual styles and proper application entry point
// =============================================================================

// Enable visual styles BEFORE creating any form — this enables modern Windows theming
Application.EnableVisualStyles();

// Use GDI+ compatible text rendering (important for consistent font rendering)
Application.SetCompatibleTextRenderingDefault(false);

// Run the application with our main form
// Application.Run() starts the message loop — the app stays alive until the form closes.
Application.Run(new MainForm());

// =============================================================================
// MainForm — the application's primary window
// =============================================================================

/// <summary>
/// The main application window. Demonstrates layout, controls, and event handling.
/// </summary>
public class MainForm : Form
{
    // Control references — kept as fields so event handlers can access them
    private TextBox   _nameTextBox   = null!;
    private Label     _greetingLabel = null!;
    private Button    _greetButton   = null!;
    private Button    _clearButton   = null!;
    private Label     _titleLabel    = null!;
    private StatusStrip _statusStrip = null!;
    private ToolStripStatusLabel _statusLabel = null!;

    public MainForm()
    {
        // Set form properties
        Text            = "Hello World — Windows Forms Demo";
        Size            = new Size(480, 320);
        MinimumSize     = new Size(360, 260);
        StartPosition   = FormStartPosition.CenterScreen;
        FormBorderStyle = FormBorderStyle.Sizable;

        // Build the UI
        InitializeControls();
    }

    private void InitializeControls()
    {
        // -----------------------------------------------------------------------
        // Status strip (bottom bar) — shows app state
        // -----------------------------------------------------------------------
        _statusLabel = new ToolStripStatusLabel("Ready");
        _statusStrip = new StatusStrip();
        _statusStrip.Items.Add(_statusLabel);

        // -----------------------------------------------------------------------
        // TableLayoutPanel — grid layout manager
        // Rows and columns let us position controls without absolute coordinates.
        // Absolute positioning (Form.Location = ...) is brittle when the form resizes.
        // -----------------------------------------------------------------------
        var layout = new TableLayoutPanel
        {
            Dock        = DockStyle.Fill,      // fill the entire form client area
            ColumnCount = 2,
            RowCount    = 4,
            Padding     = new Padding(16),
            AutoSize    = true,
        };

        // Define column widths
        layout.ColumnStyles.Add(new ColumnStyle(SizeType.Absolute, 90));  // label column
        layout.ColumnStyles.Add(new ColumnStyle(SizeType.Percent, 100));  // input column

        // Define row heights
        layout.RowStyles.Add(new RowStyle(SizeType.Absolute, 50));  // title row
        layout.RowStyles.Add(new RowStyle(SizeType.Absolute, 40));  // input row
        layout.RowStyles.Add(new RowStyle(SizeType.Absolute, 50));  // button row
        layout.RowStyles.Add(new RowStyle(SizeType.Percent, 100)); // output row

        // -----------------------------------------------------------------------
        // Title label — spans both columns
        // -----------------------------------------------------------------------
        _titleLabel = new Label
        {
            Text      = "Enter your name to receive a greeting!",
            Dock      = DockStyle.Fill,
            Font      = new Font("Segoe UI", 11, FontStyle.Bold),
            TextAlign = ContentAlignment.MiddleCenter,
        };
        layout.Controls.Add(_titleLabel, column: 0, row: 0);
        layout.SetColumnSpan(_titleLabel, 2);  // span both columns

        // -----------------------------------------------------------------------
        // "Name:" label + TextBox
        // -----------------------------------------------------------------------
        var nameLabel = new Label
        {
            Text      = "Name:",
            Dock      = DockStyle.Fill,
            TextAlign = ContentAlignment.MiddleRight,
            Padding   = new Padding(0, 0, 8, 0),
        };
        layout.Controls.Add(nameLabel, column: 0, row: 1);

        _nameTextBox = new TextBox
        {
            Dock              = DockStyle.Fill,
            PlaceholderText   = "e.g. Alice",   // placeholder text hint
            Font              = new Font("Segoe UI", 10),
            MaxLength         = 50,
        };
        // Handle Enter key in the TextBox — pressing Enter triggers the greet action
        _nameTextBox.KeyDown += (sender, e) =>
        {
            if (e.KeyCode == Keys.Enter)
            {
                e.SuppressKeyPress = true;  // prevent the ding sound
                GreetButton_Click(sender, e);
            }
        };
        layout.Controls.Add(_nameTextBox, column: 1, row: 1);

        // -----------------------------------------------------------------------
        // Buttons — FlowLayoutPanel keeps them side by side
        // -----------------------------------------------------------------------
        _greetButton = new Button
        {
            Text    = "Greet!",
            Width   = 90,
            Height  = 32,
            Font    = new Font("Segoe UI", 9),
            UseVisualStyleBackColor = true,
        };
        _greetButton.Click += GreetButton_Click;

        _clearButton = new Button
        {
            Text    = "Clear",
            Width   = 75,
            Height  = 32,
            Font    = new Font("Segoe UI", 9),
            UseVisualStyleBackColor = true,
        };
        _clearButton.Click += ClearButton_Click;

        var buttonPanel = new FlowLayoutPanel
        {
            Dock          = DockStyle.Fill,
            FlowDirection = FlowDirection.LeftToRight,
            WrapContents  = false,
            Padding       = new Padding(0, 4, 0, 0),
        };
        buttonPanel.Controls.Add(_greetButton);
        buttonPanel.Controls.Add(_clearButton);
        layout.Controls.Add(buttonPanel, column: 0, row: 2);
        layout.SetColumnSpan(buttonPanel, 2);

        // -----------------------------------------------------------------------
        // Greeting label — output area
        // -----------------------------------------------------------------------
        _greetingLabel = new Label
        {
            Dock      = DockStyle.Fill,
            Text      = "",
            Font      = new Font("Segoe UI", 18, FontStyle.Bold),
            TextAlign = ContentAlignment.MiddleCenter,
            ForeColor = Color.DarkBlue,
            AutoSize  = false,
        };
        layout.Controls.Add(_greetingLabel, column: 0, row: 3);
        layout.SetColumnSpan(_greetingLabel, 2);

        // -----------------------------------------------------------------------
        // Add controls to the form
        // -----------------------------------------------------------------------
        Controls.Add(layout);
        Controls.Add(_statusStrip);

        // Set the default button (pressed when user hits Enter on the form)
        AcceptButton = _greetButton;
    }

    // -----------------------------------------------------------------------
    // Event Handlers
    // -----------------------------------------------------------------------

    /// <summary>
    /// Handles the Greet button click.
    /// Event handler signature: (object sender, EventArgs e)
    /// sender = the control that raised the event
    /// e = event arguments (empty for a simple Click event)
    /// </summary>
    private void GreetButton_Click(object? sender, EventArgs e)
    {
        string name = _nameTextBox.Text.Trim();

        if (string.IsNullOrEmpty(name))
        {
            // Show a built-in message dialog
            MessageBox.Show(
                "Please enter your name first.",
                "Input required",
                MessageBoxButtons.OK,
                MessageBoxIcon.Information);

            _nameTextBox.Focus();  // return focus to the text box
            return;
        }

        // Update the greeting label
        _greetingLabel.Text      = $"Hello, {name}!";
        _greetingLabel.ForeColor = Color.FromArgb(0, 100, 200);

        // Update the status bar
        _statusLabel.Text = $"Greeted {name} at {DateTime.Now:HH:mm:ss}";

        // Optional: animate the greeting (simple color cycle)
        AnimateGreeting(name);
    }

    private void ClearButton_Click(object? sender, EventArgs e)
    {
        _nameTextBox.Clear();
        _greetingLabel.Text = "";
        _statusLabel.Text   = "Cleared.";
        _nameTextBox.Focus();
    }

    // Simple animation — cycles the greeting text color through a few shades
    private async void AnimateGreeting(string name)
    {
        Color[] colors =
        {
            Color.FromArgb(0,   80,  160),
            Color.FromArgb(0,   120, 200),
            Color.FromArgb(0,   160, 220),
            Color.FromArgb(0,   120, 200),
            Color.FromArgb(0,   80,  160),
        };

        foreach (Color color in colors)
        {
            _greetingLabel.ForeColor = color;
            await Task.Delay(80);  // async void is acceptable for UI event animation
        }
    }
}

// =============================================================================
// Exercise:
// 1. Add a "Goodbye" button that shows "Goodbye, [name]!" in red.
// 2. Add a CheckBox "Formal greeting" — when checked, show "Good day, [name]."
//    instead of "Hello, [name]!"
// 3. Add a counter Label that tracks how many times Greet has been clicked.
// 4. Replace the greeting Label with a ListBox that accumulates greetings.
// 5. Challenge: add a MenuStrip with File > Exit and Help > About.
//    The About dialog should show the app name and version in a MessageBox.
// =============================================================================
