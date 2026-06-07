# WPF Basics

## What You'll Learn
- What WPF is and how it differs from WinForms
- XAML syntax — the markup language for WPF UIs
- Code-behind — the C# file paired with each XAML file
- Core layout panels: `StackPanel`, `DockPanel`, `Grid`
- Common controls: `TextBox`, `Button`, `TextBlock`, `Border`
- WPF's retained-mode rendering model
- Why WPF is still relevant in 2024

---

## Explanation

### What Is WPF?

WPF (Windows Presentation Foundation) was introduced in .NET Framework 3.0 (2006). It replaced the aging GDI+ rendering engine with a GPU-accelerated DirectX pipeline.

Key differences from WinForms:
| | WinForms | WPF |
|--|---------|-----|
| Rendering | GDI+ (CPU) | DirectX / GPU |
| Layout | Absolute positioning | Declarative, flexible layouts |
| UI definition | Code or designer | XAML markup |
| Data binding | Basic | Powerful two-way binding |
| Styling | Limited | Full CSS-like styles and templates |
| Animation | Manual | Built-in animation system |
| Scalability | Fixed pixel sizes | Resolution-independent (DPI-aware) |
| Learning curve | Low | Moderate |

### Why WPF Is Still Relevant

WPF powers the majority of complex Windows desktop applications written in C#:
- Visual Studio itself is a WPF application
- Microsoft Office 365 desktop apps
- Bloomberg terminal and financial trading platforms
- CAD and engineering software
- Internal enterprise tools at most large companies

The MVVM pattern used in WPF is also the foundation for MAUI, Blazor, and Xamarin — learning WPF data binding transfers directly.

### Retained-Mode Rendering

WinForms is **immediate-mode**: you draw pixels directly and must redraw everything when the window is resized.

WPF is **retained-mode**: you declare a *visual tree* of objects. WPF manages rendering — you change object properties and WPF figures out what to redraw. This is why WPF animations and data binding are so seamless.

---

## Key Concepts

### XAML Syntax
```xml
<!-- XAML is XML — every element is a .NET type, every attribute is a property -->

<!-- Simple element with properties as attributes -->
<Button Content="Click me" Width="100" Height="32"/>

<!-- Complex property using child element syntax -->
<Button>
    <Button.Content>
        <StackPanel>
            <Image Source="icon.png" Width="16"/>
            <TextBlock Text="Submit"/>
        </StackPanel>
    </Button.Content>
</Button>

<!-- Attached property — DockPanel.Dock is set on a child element -->
<DockPanel>
    <TextBlock DockPanel.Dock="Top" Text="Header"/>
    <Button    DockPanel.Dock="Bottom" Content="Footer"/>
    <TextBox/>  <!-- fills remaining space -->
</DockPanel>
```

### Layout Panels
```xml
<!-- StackPanel — vertical or horizontal stacking -->
<StackPanel Orientation="Vertical">
    <TextBlock Text="Line 1"/>
    <TextBlock Text="Line 2"/>
</StackPanel>

<!-- Grid — row/column layout (most powerful) -->
<Grid>
    <Grid.RowDefinitions>
        <RowDefinition Height="Auto"/>   <!-- shrinks to content -->
        <RowDefinition Height="*"/>      <!-- takes remaining space -->
        <RowDefinition Height="40"/>     <!-- fixed height -->
    </Grid.RowDefinitions>
    <Grid.ColumnDefinitions>
        <ColumnDefinition Width="100"/>
        <ColumnDefinition Width="*"/>
    </Grid.ColumnDefinitions>

    <Label   Grid.Row="0" Grid.Column="0" Content="Name:"/>
    <TextBox Grid.Row="0" Grid.Column="1"/>
    <Button  Grid.Row="2" Grid.Column="0" Grid.ColumnSpan="2" Content="Submit"/>
</Grid>

<!-- DockPanel — dock children to edges, last child fills center -->
<DockPanel>
    <Menu     DockPanel.Dock="Top"/>
    <StatusBar DockPanel.Dock="Bottom"/>
    <TreeView DockPanel.Dock="Left" Width="200"/>
    <TextEditor/>  <!-- fills remaining center area -->
</DockPanel>
```

### Controls
```xml
<!-- TextBox — editable text input -->
<TextBox x:Name="InputBox"
         FontSize="14"
         MaxLength="100"
         TextChanged="OnTextChanged"/>

<!-- TextBlock — read-only text display (lighter than Label) -->
<TextBlock x:Name="OutputBlock"
           Text="Output here"
           FontSize="16"
           FontWeight="Bold"
           TextWrapping="Wrap"
           Foreground="DarkBlue"/>

<!-- Button -->
<Button Content="Submit" Click="OnSubmit" IsDefault="True"/>

<!-- CheckBox -->
<CheckBox x:Name="RememberMe" Content="Remember me" IsChecked="False"/>

<!-- ComboBox -->
<ComboBox x:Name="ThemeCombo" SelectedIndex="0">
    <ComboBoxItem Content="Light"/>
    <ComboBoxItem Content="Dark"/>
</ComboBox>

<!-- ListBox -->
<ListBox x:Name="ItemList" SelectionChanged="OnSelectionChanged"/>
```

### Styles and Resources
```xml
<Window.Resources>
    <!-- Named style — apply with StaticResource -->
    <Style x:Key="Heading" TargetType="TextBlock">
        <Setter Property="FontSize"   Value="20"/>
        <Setter Property="FontWeight" Value="Bold"/>
        <Setter Property="Margin"     Value="0,0,0,8"/>
    </Style>

    <!-- Implicit style — applies to ALL TextBlocks with no explicit style -->
    <Style TargetType="TextBlock">
        <Setter Property="FontFamily" Value="Segoe UI"/>
    </Style>
</Window.Resources>

<!-- Usage -->
<TextBlock Style="{StaticResource Heading}" Text="Welcome"/>
```

### Code-Behind
```csharp
// The partial class must match the x:Class attribute in XAML
public partial class MainWindow : Window
{
    public MainWindow()
    {
        InitializeComponent(); // builds the visual tree from XAML
    }

    // Event handler — named in XAML with Click="OnButtonClick"
    private void OnButtonClick(object sender, RoutedEventArgs e)
    {
        // x:Name controls are accessible as fields
        string text = InputBox.Text;
        OutputBlock.Text = $"You typed: {text}";
    }
}
```

---

## Common Mistakes

- **Using `Label` instead of `TextBlock` for read-only text.** `TextBlock` is lighter and more flexible. Use `Label` only when you need the `Target` (accessibility) or `ContentTemplate` features.
- **Absolute positioning with `Canvas`.** Like WinForms absolute positioning, this breaks on resize. Use `Grid`, `StackPanel`, or `DockPanel`.
- **Not setting `TextWrapping="Wrap"` on `TextBlock`.** Long text is clipped silently. Always set `TextWrapping` for any text that might be longer than the control width.
- **Forgetting `x:Name` on controls you need to access in code-behind.** Without `x:Name`, the control is not accessible as a field.
- **Setting properties in code that should be in XAML.** Keep visual properties in XAML (or styles). Code-behind should contain only logic.
- **Blocking the UI thread with synchronous operations.** WPF is single-threaded. Use `async/await` for any I/O or slow operations.

---

## Try It

1. Create a WPF project: `dotnet new wpf -n MyWpfApp`
2. Replace the default content in `MainWindow.xaml` with a `Grid` that has a `TextBox`, `Button`, and `TextBlock`.
3. Wire up the button's `Click` event in code-behind to update the `TextBlock`.
4. Add a `Style` in `Window.Resources` to style all `Button` elements.
5. Add a `StatusBar` docked to the bottom that shows the current time, updated on each button click.

---

## Summary

WPF uses XAML to declare UI as a retained-mode visual tree, rendered via DirectX. Code-behind handles events. XAML attributes map to .NET properties; XML elements map to .NET objects. Layout is done with panels — `Grid` for complex layouts, `StackPanel` for simple stacking, `DockPanel` for sidebar-style layouts. Styles allow reusing visual properties across controls. WPF's data binding (covered in Lesson 03) is what makes it truly powerful — most event-handler code in code-behind can be eliminated with MVVM.
