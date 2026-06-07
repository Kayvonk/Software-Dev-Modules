// =============================================================================
// Module 14 - Lesson 03: WPF Data Binding
// ViewModel.cs — ViewModel and supporting types for the MVVM pattern
//
// Contains:
//   - INotifyPropertyChanged implementation (via ViewModelBase)
//   - RelayCommand — the standard ICommand implementation
//   - Person model
//   - MainViewModel — the DataContext for MainWindow
// =============================================================================

using System.Collections.ObjectModel;
using System.ComponentModel;
using System.Runtime.CompilerServices;
using System.Windows.Input;

namespace WpfDataBinding;

// =============================================================================
// ViewModelBase — provides INotifyPropertyChanged for all ViewModels
// =============================================================================

/// <summary>
/// Base class for all ViewModels.
/// Implements INotifyPropertyChanged so the WPF binding engine knows
/// when to update the UI.
/// </summary>
public abstract class ViewModelBase : INotifyPropertyChanged
{
    // The binding engine subscribes to this event.
    // When you raise it for a property, WPF re-reads that property and updates the UI.
    public event PropertyChangedEventHandler? PropertyChanged;

    /// <summary>
    /// Call this in a property setter to notify the binding engine of a change.
    /// [CallerMemberName] automatically fills in the property name — no magic strings.
    /// </summary>
    protected void OnPropertyChanged([CallerMemberName] string? propertyName = null)
    {
        PropertyChanged?.Invoke(this, new PropertyChangedEventArgs(propertyName));
    }

    /// <summary>
    /// Sets a backing field and raises PropertyChanged if the value actually changed.
    /// Returns true if the value changed, false if it was the same.
    /// </summary>
    protected bool SetProperty<T>(ref T field, T value, [CallerMemberName] string? propertyName = null)
    {
        if (EqualityComparer<T>.Default.Equals(field, value))
            return false;  // value unchanged — do nothing

        field = value;
        OnPropertyChanged(propertyName);
        return true;
    }
}

// =============================================================================
// RelayCommand — the standard ICommand implementation for MVVM
// =============================================================================

/// <summary>
/// A simple ICommand implementation that delegates execute and canExecute
/// to lambda expressions passed in the constructor.
///
/// XAML Command binding:
///   Command="{Binding MyCommand}"
///
/// The button is automatically disabled when CanExecute returns false.
/// </summary>
public class RelayCommand : ICommand
{
    private readonly Action<object?> _execute;
    private readonly Func<object?, bool>? _canExecute;

    public RelayCommand(Action<object?> execute, Func<object?, bool>? canExecute = null)
    {
        _execute    = execute ?? throw new ArgumentNullException(nameof(execute));
        _canExecute = canExecute;
    }

    // Convenience constructor for commands that don't use the parameter
    public RelayCommand(Action execute, Func<bool>? canExecute = null)
        : this(_ => execute(), canExecute is null ? null : _ => canExecute()) { }

    /// <summary>
    /// Called by WPF to check whether the command is currently executable.
    /// If false, bound buttons and menu items are automatically disabled.
    /// </summary>
    public bool CanExecute(object? parameter) => _canExecute?.Invoke(parameter) ?? true;

    /// <summary>
    /// Called when the user activates the command (e.g., clicks a bound button).
    /// </summary>
    public void Execute(object? parameter) => _execute(parameter);

    /// <summary>
    /// Raise this to tell WPF to re-evaluate CanExecute.
    /// Hook into CommandManager.RequerySuggested for automatic re-evaluation.
    /// </summary>
    public event EventHandler? CanExecuteChanged
    {
        add    => CommandManager.RequerySuggested += value;
        remove => CommandManager.RequerySuggested -= value;
    }

    /// <summary>
    /// Manually trigger CanExecute re-evaluation on all commands.
    /// </summary>
    public static void RaiseCanExecuteChanged() =>
        CommandManager.InvalidateRequerySuggested();
}

// =============================================================================
// Person — the model class
// =============================================================================

/// <summary>
/// Represents a person in the directory.
/// Inherits ViewModelBase so the form preview updates as you type.
/// In a real app, the model would be a plain class (POCO) and the ViewModel
/// would wrap it in a separate EditViewModel.
/// </summary>
public class Person : ViewModelBase
{
    private string _name  = "";
    private string _email = "";
    private int    _age;

    public string Name
    {
        get => _name;
        set => SetProperty(ref _name, value);
    }

    public string Email
    {
        get => _email;
        set => SetProperty(ref _email, value);
    }

    public int Age
    {
        get => _age;
        set => SetProperty(ref _age, value);
    }

    /// <summary>Creates a fresh empty Person for the add form.</summary>
    public static Person Empty() => new();

    public override string ToString() => $"{Name} <{Email}> (age {Age})";
}

// =============================================================================
// MainViewModel — the DataContext for MainWindow
// =============================================================================

/// <summary>
/// The ViewModel for MainWindow.
/// Holds all state and commands that the View binds to.
/// No references to UI types (Window, Button, etc.) — this class is testable.
/// </summary>
public class MainViewModel : ViewModelBase
{
    // -----------------------------------------------------------------------
    // Properties
    // -----------------------------------------------------------------------

    /// <summary>
    /// The collection of people displayed in the ListBox.
    /// ObservableCollection<T> raises CollectionChanged when items are added/removed,
    /// which WPF uses to automatically update the ListBox — no manual refresh needed.
    /// </summary>
    public ObservableCollection<Person> People { get; } = new();

    /// <summary>The person currently being edited in the form.</summary>
    private Person _newPerson = Person.Empty();
    public Person NewPerson
    {
        get => _newPerson;
        set => SetProperty(ref _newPerson, value);
    }

    /// <summary>The item selected in the ListBox.</summary>
    private Person? _selectedPerson;
    public Person? SelectedPerson
    {
        get => _selectedPerson;
        set
        {
            SetProperty(ref _selectedPerson, value);
            // Notify commands that depend on SelectedPerson to re-evaluate CanExecute
            RelayCommand.RaiseCanExecuteChanged();
        }
    }

    /// <summary>Average age of all people in the list, shown in the stats panel.</summary>
    public double AverageAge => People.Count > 0 ? People.Average(p => p.Age) : 0;

    /// <summary>Status bar message.</summary>
    private string _statusMessage = "Ready — add a person using the form.";
    public string StatusMessage
    {
        get => _statusMessage;
        set => SetProperty(ref _statusMessage, value);
    }

    // -----------------------------------------------------------------------
    // Commands
    // -----------------------------------------------------------------------

    /// <summary>
    /// Command bound to the "Add Person" button.
    /// CanExecute: the Name field must not be empty.
    /// Execute: creates a new Person, adds to the collection, resets the form.
    /// </summary>
    public ICommand AddPersonCommand { get; }

    /// <summary>
    /// Command bound to the "Remove Selected" button.
    /// CanExecute: a person must be selected.
    /// Execute: removes the selected person.
    /// </summary>
    public ICommand RemovePersonCommand { get; }

    // -----------------------------------------------------------------------
    // Constructor
    // -----------------------------------------------------------------------

    public MainViewModel()
    {
        // Wire up commands with execute and canExecute lambdas
        AddPersonCommand = new RelayCommand(
            execute:    AddPerson,
            canExecute: () => !string.IsNullOrWhiteSpace(NewPerson.Name));

        RemovePersonCommand = new RelayCommand(
            execute:    RemovePerson,
            canExecute: () => SelectedPerson is not null);

        // Seed some initial data so the ListBox is not empty
        SeedData();

        // When the collection changes, update the AverageAge computed property
        People.CollectionChanged += (_, _) => OnPropertyChanged(nameof(AverageAge));
    }

    // -----------------------------------------------------------------------
    // Command Implementations
    // -----------------------------------------------------------------------

    private void AddPerson()
    {
        // Validate
        if (string.IsNullOrWhiteSpace(NewPerson.Name))
        {
            StatusMessage = "Name is required.";
            return;
        }

        // Create a new Person with the form values and add to the collection
        var person = new Person
        {
            Name  = NewPerson.Name.Trim(),
            Email = NewPerson.Email.Trim(),
            Age   = NewPerson.Age,
        };

        People.Add(person);
        StatusMessage = $"Added: {person.Name}";

        // Reset the form — assign a fresh empty Person
        NewPerson = Person.Empty();
    }

    private void RemovePerson()
    {
        if (SelectedPerson is null) return;

        string name = SelectedPerson.Name;
        People.Remove(SelectedPerson);
        SelectedPerson = null;
        StatusMessage = $"Removed: {name}";
    }

    // -----------------------------------------------------------------------
    // Helpers
    // -----------------------------------------------------------------------

    private void SeedData()
    {
        People.Add(new Person { Name = "Alice Smith",   Email = "alice@example.com",   Age = 30 });
        People.Add(new Person { Name = "Bob Jones",     Email = "bob@example.com",     Age = 25 });
        People.Add(new Person { Name = "Carol White",   Email = "carol@example.com",   Age = 34 });
    }
}
