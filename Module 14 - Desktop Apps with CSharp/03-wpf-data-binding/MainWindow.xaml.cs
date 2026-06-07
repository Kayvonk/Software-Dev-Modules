// =============================================================================
// Module 14 - Lesson 03: WPF Data Binding
// MainWindow.xaml.cs — minimal code-behind
//
// With MVVM, the code-behind is as thin as possible.
// Its only job is to:
//   1. Call InitializeComponent()
//   2. Set the DataContext to the ViewModel
//
// All business logic and state live in the ViewModel.
// =============================================================================

namespace WpfDataBinding;

/// <summary>
/// Code-behind for MainWindow.xaml.
/// When following MVVM, this file should be nearly empty.
/// </summary>
public partial class MainWindow : Window
{
    public MainWindow()
    {
        InitializeComponent();

        // Set the DataContext — this is the object all bindings in the XAML
        // resolve against. The ViewModel is the source of truth.
        DataContext = new MainViewModel();

        // Set focus to the first input when the window loads
        Loaded += (_, _) => NameBox.Focus();
    }
}
