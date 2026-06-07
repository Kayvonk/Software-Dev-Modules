# .NET MAUI — Cross-Platform Desktop and Mobile Apps

## What You'll Learn
- What .NET MAUI is and what problems it solves
- Which platforms MAUI targets from one codebase
- How MAUI's XAML relates to WPF's XAML
- How to scaffold a MAUI project with `dotnet new maui`
- The MAUI project structure
- MAUI vs Electron vs native — when to choose each

## Explanation

**.NET MAUI** (Multi-platform App UI) is Microsoft's framework for building native cross-platform applications from a single C# and XAML codebase. It is the evolution of Xamarin.Forms, re-engineered for .NET 6+.

MAUI renders *native* controls on each platform — a Button on iOS is a `UIButton`, on Android it is an `android.widget.Button`, on Windows it is a WinUI `Button`. You write one codebase; MAUI translates it to native platform APIs at runtime.

This is fundamentally different from Electron (which wraps a Chromium browser) or PWAs (which run in a browser). MAUI apps look, feel, and perform like native apps.

## Key Concepts

### Platforms supported

```
One codebase
    │
    ├── Windows   (WinUI 3)
    ├── macOS     (Mac Catalyst / AppKit)
    ├── iOS       (UIKit)
    └── Android   (Android API)
```

All four from a single Visual Studio project. Platform-specific code lives in the `Platforms/` folder when needed.

### XAML — shared with WPF

MAUI uses XAML for UI layout, identical in syntax to WPF XAML. If you know WPF, MAUI XAML is immediately familiar.

Key differences from WPF:
- No `Window` root — use `ContentPage`
- Layout panels: `VerticalStackLayout`, `HorizontalStackLayout`, `Grid` (same as WPF Grid)
- Controls: `Entry` (TextBox), `Label` (TextBlock), `Button`, `ListView`, `CollectionView`
- Styles and resources work the same way

### Scaffold a new MAUI project

```bash
# Install .NET MAUI workload (one-time)
dotnet workload install maui

# Create a new MAUI app
dotnet new maui -n MyChatApp
cd MyChatApp

# Run on Windows
dotnet run -f net8.0-windows10.0.19041.0

# Run on Android (requires Android SDK and emulator)
dotnet run -f net8.0-android

# Run on iOS/macOS (requires Mac with Xcode)
dotnet run -f net8.0-ios
dotnet run -f net8.0-maccatalyst
```

### Project structure

```
MyChatApp/
├── MauiProgram.cs          ← App entry point; registers services (DI)
├── App.xaml / App.xaml.cs  ← Application-level resources and startup
├── AppShell.xaml           ← Navigation shell (tab bar, flyout menu)
├── MainPage.xaml           ← Your first page (UI)
├── MainPage.xaml.cs        ← Code-behind
├── Platforms/
│   ├── Android/            ← Android-specific code (MainActivity, permissions)
│   ├── iOS/                ← iOS-specific (AppDelegate, Info.plist)
│   ├── MacCatalyst/
│   └── Windows/
├── Resources/
│   ├── Images/             ← SVG/PNG auto-converted per platform
│   ├── Fonts/
│   └── Styles/             ← Global styles and colours
└── MyChatApp.csproj        ← Multi-target project file
```

### Architecture diagram

```
┌─────────────────────────────────────────┐
│            Your C# + XAML Code          │
│   (MainPage.xaml, ViewModels, Services) │
└──────────────────┬──────────────────────┘
                   │ .NET MAUI Abstraction Layer
     ┌─────────────┼─────────────┐
     │             │             │
┌────▼────┐  ┌────▼────┐  ┌────▼────┐  ┌──────────┐
│ Windows │  │  macOS  │  │   iOS   │  │ Android  │
│  WinUI3 │  │Catalyst │  │  UIKit  │  │  Views   │
└─────────┘  └─────────┘  └─────────┘  └──────────┘
  Native        Native       Native       Native
  Controls     Controls     Controls     Controls
```

### App.xaml — application resources

```xml
<?xml version="1.0" encoding="UTF-8" ?>
<Application xmlns="http://schemas.microsoft.com/dotnet/2021/maui"
             xmlns:x="http://schemas.microsoft.com/winfx/2009/xaml"
             x:Class="MyChatApp.App">
    <Application.Resources>
        <ResourceDictionary>
            <!-- Merged dictionaries from Resources/Styles/ -->
            <ResourceDictionary.MergedDictionaries>
                <ResourceDictionary Source="Resources/Styles/Colors.xaml" />
                <ResourceDictionary Source="Resources/Styles/Styles.xaml" />
            </ResourceDictionary.MergedDictionaries>

            <!-- App-wide colour -->
            <Color x:Key="PrimaryColor">#5865F2</Color>
        </ResourceDictionary>
    </Application.Resources>
</Application>
```

### MainPage.xaml — a simple chat-style page

```xml
<?xml version="1.0" encoding="utf-8" ?>
<ContentPage xmlns="http://schemas.microsoft.com/dotnet/2021/maui"
             xmlns:x="http://schemas.microsoft.com/winfx/2009/xaml"
             x:Class="MyChatApp.MainPage"
             Title="Chat">

    <Grid RowDefinitions="*, Auto">
        <!-- Message list -->
        <CollectionView Grid.Row="0"
                        ItemsSource="{Binding Messages}">
            <CollectionView.ItemTemplate>
                <DataTemplate>
                    <VerticalStackLayout Padding="12,4">
                        <Label Text="{Binding Author}"
                               FontAttributes="Bold"
                               TextColor="{StaticResource PrimaryColor}" />
                        <Label Text="{Binding Content}" />
                    </VerticalStackLayout>
                </DataTemplate>
            </CollectionView.ItemTemplate>
        </CollectionView>

        <!-- Input bar -->
        <HorizontalStackLayout Grid.Row="1" Padding="8" Spacing="8">
            <Entry x:Name="MessageEntry"
                   Placeholder="Type a message..."
                   HorizontalOptions="FillAndExpand" />
            <Button Text="Send"
                    Command="{Binding SendCommand}" />
        </HorizontalStackLayout>
    </Grid>
</ContentPage>
```

### MauiProgram.cs — dependency injection

```csharp
using Microsoft.Extensions.DependencyInjection;

public static class MauiProgram
{
    public static MauiApp CreateMauiApp()
    {
        var builder = MauiApp.CreateBuilder();
        builder
            .UseMauiApp<App>()
            .ConfigureFonts(fonts =>
            {
                fonts.AddFont("OpenSans-Regular.ttf", "OpenSansRegular");
            });

        // Register services (same DI as ASP.NET Core)
        builder.Services.AddSingleton<ChatService>();
        builder.Services.AddTransient<MainPage>();
        builder.Services.AddTransient<MainViewModel>();

        return builder.Build();
    }
}
```

### MAUI vs Electron vs Native — when to choose each

| | .NET MAUI | Electron | Native (Swift/Kotlin) |
|---|---|---|---|
| Languages | C# + XAML | JavaScript/TypeScript | Swift / Kotlin / C++ |
| UI | Native controls | HTML/CSS in Chromium | Native controls |
| Performance | Native | Heavy (Chromium overhead) | Best |
| Bundle size | ~30–80MB | ~120–200MB | ~5–20MB |
| Cross-platform | Win/Mac/iOS/Android | Win/Mac/Linux | Single platform |
| Web tech in UI | No | Yes | No |
| Best for | Business apps, mobile+desktop | Web dev teams, VSCode-style tools | Platform-specific apps |

**Choose MAUI when:** you're a C# team building apps for Windows + mobile, or you want native controls everywhere.

**Choose Electron when:** your team lives in JavaScript, you need Linux support, or your UI is complex enough that HTML/CSS is faster to build.

**Choose native when:** you're building for one platform only, performance is critical, or you need deep OS integration (Metal, ARKit, etc.).

## Try It

1. Run `dotnet workload install maui` and scaffold a project with `dotnet new maui -n ChatApp`. Run it on Windows.
2. Add a second page (`SettingsPage.xaml`) and wire it up in `AppShell.xaml` as a tab.
3. Create a `Message` record (`Author`, `Content`, `Timestamp`) and a `List<Message>` in a ViewModel. Bind it to a `CollectionView` on the main page.
4. Add a platform-specific behaviour: on Windows, set the window title; on Android, request the `VIBRATE` permission in `Platforms/Android/AndroidManifest.xml`.

## Summary

.NET MAUI lets C# developers target Windows, macOS, iOS, and Android from one codebase using native controls. XAML syntax is shared with WPF — if you know one, you know the other. `dotnet new maui` scaffolds a project with DI already wired. Choose MAUI over Electron when you want native performance and native look-and-feel; choose native tooling when you need deep platform-specific APIs on a single platform.
