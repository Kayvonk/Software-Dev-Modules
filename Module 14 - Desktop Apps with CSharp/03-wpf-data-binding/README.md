# WPF Data Binding and MVVM

## What You'll Learn
- The MVVM (Model-View-ViewModel) pattern and why it matters
- `INotifyPropertyChanged` — how the binding engine knows when data changes
- `ObservableCollection<T>` — a list that automatically updates the UI
- `ICommand` and the `RelayCommand` pattern — commands without code-behind
- Two-way data binding (`Mode=TwoWay`, `UpdateSourceTrigger`)
- `DataTemplate` — defining how each item in a list looks
- How data binding eliminates boilerplate event handlers

---

## Explanation

### What Is MVVM?

MVVM (Model-View-ViewModel) separates an application into three layers:

```
┌─────────────────┐     binds to      ┌──────────────────────┐
│      View       │ ──────────────────▶│    ViewModel         │
│  (XAML + .cs)   │◀────────────────── │  (INotifyPropertyChanged) │
│   No logic      │  property changed  │  Commands, State     │
└─────────────────┘                    └──────────┬───────────┘
                                                  │ uses
                                       ┌──────────▼───────────┐
                                       │       Model          │
                                       │  (domain objects,    │
                                       │   services, repos)   │
                                       └──────────────────────┘
```

**Model** — plain data classes and business logic. No UI dependencies.

**ViewModel** — adapts the model for the View. Holds commands and observable properties. No UI types (`Window`, `Button`, etc.) — fully testable.

**View** — XAML markup only. Binds to ViewModel properties. Minimal code-behind (just `InitializeComponent` and setting `DataContext`).

### Why Data Binding?

Without data binding, updating the UI is manual:
```csharp
// Manual (code-behind only, fragile)
nameTextBox.Text = person.Name;
ageLabel.Content = person.Age.ToString();
listBox.Items.Clear();
foreach (var p in people) listBox.Items.Add(p.Name);
```

With data binding, the UI updates automatically when data changes:
```xml
<!-- Declarative — the binding engine handles synchronization -->
<TextBox Text="{Binding Person.Name, Mode=TwoWay}"/>
<TextBlock Text="{Binding Person.Age}"/>
<ListBox ItemsSource="{Binding People}"/>
```

---

## Key Concepts

### INotifyPropertyChanged
```csharp
// The binding engine subscribes to PropertyChanged.
// When you raise it, WPF re-reads the property and updates the UI.
public class PersonViewModel : INotifyPropertyChanged
{
    public event PropertyChangedEventHandler? PropertyChanged;

    private string _name = "";
    public string Name
    {
        get => _name;
        set
        {
            if (_name == value) return;
            _name = value;
            // Tell the binding engine "Name changed, re-read it"
            PropertyChanged?.Invoke(this, new PropertyChangedEventArgs(nameof(Name)));
        }
    }
}

// ViewModelBase base class uses [CallerMemberName] to avoid magic strings:
protected void OnPropertyChanged([CallerMemberName] string? name = null)
    => PropertyChanged?.Invoke(this, new PropertyChangedEventArgs(name));

// SetProperty helper reduces boilerplate to one line per property:
private string _name = "";
public string Name
{
    get => _name;
    set => SetProperty(ref _name, value); // raises PropertyChanged automatically
}
```

### ObservableCollection\<T\>
```csharp
// A List<T> that fires CollectionChanged when items are added/removed.
// WPF's ItemsControl (ListBox, ListView, DataGrid) subscribes automatically.
public ObservableCollection<Person> People { get; } = new();

People.Add(new Person { Name = "Alice" });   // ListBox updates immediately
People.Remove(selectedPerson);               // ListBox updates immediately
People.Clear();                              // ListBox clears immediately

// Note: modifying a PROPERTY of an item in the list does NOT trigger
// CollectionChanged — the item itself must implement INotifyPropertyChanged.
```

### Binding Modes
```xml
<!-- OneWay (default for most): ViewModel → View -->
<TextBlock Text="{Binding Name}"/>

<!-- TwoWay: View ↔ ViewModel (for user input) -->
<TextBox Text="{Binding Name, Mode=TwoWay}"/>

<!-- UpdateSourceTrigger: when the ViewModel is updated -->
<!-- PropertyChanged: every keystroke (use for live preview) -->
<!-- LostFocus (default for TextBox): when focus leaves the control -->
<TextBox Text="{Binding Name, Mode=TwoWay, UpdateSourceTrigger=PropertyChanged}"/>

<!-- OneTime: bind once at startup, never update again -->
<TextBlock Text="{Binding AppVersion, Mode=OneTime}"/>
```

### ICommand and RelayCommand
```csharp
// ICommand: Execute(parameter) + CanExecute(parameter) + CanExecuteChanged event
// RelayCommand wraps these as lambdas — no need to create a class per command.
AddCommand = new RelayCommand(
    execute:    () => People.Add(NewPerson),
    canExecute: () => !string.IsNullOrWhiteSpace(NewPerson.Name));

DeleteCommand = new RelayCommand(
    execute:    () => People.Remove(SelectedPerson!),
    canExecute: () => SelectedPerson is not null);
```

```xml
<!-- Bind a button to a command — it auto-disables when CanExecute is false -->
<Button Content="Add" Command="{Binding AddCommand}"/>

<!-- Pass a parameter to the command -->
<Button Command="{Binding DeleteCommand}"
        CommandParameter="{Binding SelectedPerson}"/>
```

### DataTemplate
```xml
<!-- Define how each item in a collection looks -->
<ListBox ItemsSource="{Binding People}">
    <ListBox.ItemTemplate>
        <DataTemplate>
            <!-- DataContext here is each Person in the list -->
            <StackPanel Orientation="Horizontal" Margin="4">
                <TextBlock Text="{Binding Name}" FontWeight="Bold" Width="120"/>
                <TextBlock Text="{Binding Email}" Foreground="Gray"/>
            </StackPanel>
        </DataTemplate>
    </ListBox.ItemTemplate>
</ListBox>
```

### StringFormat in Bindings
```xml
<!-- Format the bound value with a .NET format string -->
<TextBlock Text="{Binding Price, StringFormat=C}"/>         <!-- $9.99 -->
<TextBlock Text="{Binding Score, StringFormat={}{0:F2}}"/>  <!-- 3.14 -->
<TextBlock Text="{Binding Count, StringFormat={}{0} items}"/>
```

---

## Common Mistakes

- **Implementing `INotifyPropertyChanged` incorrectly.** A common bug is raising `PropertyChanged` with a hardcoded string (`"Name"`) that doesn't match the property name. Use `[CallerMemberName]` or `nameof(Name)`.
- **Using `List<T>` instead of `ObservableCollection<T>`.** `List<T>` does not notify WPF of changes — the UI will not update when items are added or removed.
- **Mutating items in `ObservableCollection<T>` without `INotifyPropertyChanged` on the item.** Adding/removing items fires `CollectionChanged`. But if an item's property changes, the item needs its own `PropertyChanged`.
- **Heavy business logic in the constructor.** The constructor should only set up commands and initial state. Load data asynchronously in a separate method called after construction.
- **Accessing UI elements from the ViewModel.** The ViewModel must not reference any WPF types. Pass data to the View through bindings only.
- **Not calling `CommandManager.InvalidateRequerySuggested()`** after state changes. Without it, `CanExecute` is not re-evaluated and buttons stay enabled/disabled incorrectly.

---

## Try It

1. Add a `SearchText` property to the ViewModel. Bind a `TextBox` to it. Filter `People` based on `SearchText` using a computed property.
2. Add a `ClearCommand` that resets `NewPerson` and `SelectedPerson`.
3. Add validation: make the `Age` TextBox show a red border if the value is not between 0 and 120.
4. Add a `SortCommand` that re-sorts `People` alphabetically by name.
5. Challenge: convert the `People` property to use a `CollectionViewSource` for filtering without modifying the underlying collection. Bind the `ListBox` to the view.

---

## Summary

MVVM separates UI (XAML) from logic (ViewModel) using data binding. The binding engine watches for `PropertyChanged` events (from `INotifyPropertyChanged`) and automatically updates the UI. `ObservableCollection<T>` notifies the UI when items are added or removed. `ICommand` (via `RelayCommand`) replaces event handlers for user actions — buttons auto-disable when `CanExecute` returns false. `DataTemplate` defines how each item in a collection looks. This pattern makes WPF applications testable (ViewModels have no UI dependencies), maintainable (logic is not scattered in event handlers), and readable (XAML describes structure, bindings describe data flow).
