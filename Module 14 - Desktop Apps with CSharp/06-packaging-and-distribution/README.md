# Packaging and Distribution for C# Desktop Apps

## What You'll Learn
- Publishing self-contained executables with `dotnet publish`
- Targeting Windows, macOS, and Linux from the command line
- Trimming unused code to reduce binary size
- MSIX packaging for the Microsoft Store
- ClickOnce for enterprise deployment
- Code signing with `signtool.exe`
- Auto-updating with Squirrel.Windows
- Submitting to the Microsoft Store

## Explanation

Building an app is only half the job. Users need to install it, get updates, and trust that it hasn't been tampered with. .NET 8 ships powerful publishing tools that let you go from source code to a single signed installer with minimal ceremony.

## Key Concepts

### dotnet publish — the core command

`dotnet publish` compiles, packages, and outputs everything needed to run your app. The key flags:

```bash
# Self-contained single-file executable for Windows x64
dotnet publish -c Release \
  -r win-x64 \
  --self-contained true \
  -p:PublishSingleFile=true \
  -o ./publish/win-x64

# Self-contained single-file for macOS ARM64 (Apple Silicon)
dotnet publish -c Release \
  -r osx-arm64 \
  --self-contained true \
  -p:PublishSingleFile=true \
  -o ./publish/osx-arm64

# Self-contained single-file for macOS Intel
dotnet publish -c Release \
  -r osx-x64 \
  --self-contained true \
  -p:PublishSingleFile=true \
  -o ./publish/osx-x64

# Self-contained single-file for Linux x64
dotnet publish -c Release \
  -r linux-x64 \
  --self-contained true \
  -p:PublishSingleFile=true \
  -o ./publish/linux-x64

# Framework-dependent (requires .NET runtime installed) — smaller output
dotnet publish -c Release \
  -r win-x64 \
  --self-contained false \
  -o ./publish/win-x64-fdd
```

### Runtime Identifiers (RIDs)

| Platform | RID |
|---|---|
| Windows x64 | `win-x64` |
| Windows x86 | `win-x86` |
| Windows ARM64 | `win-arm64` |
| macOS Intel | `osx-x64` |
| macOS Apple Silicon | `osx-arm64` |
| Linux x64 | `linux-x64` |
| Linux ARM64 | `linux-arm64` |

### Trimming — reducing binary size

Trimming uses static analysis to remove unused .NET code. Significant size reduction for UI apps.

```bash
# Enable trimming (combine with PublishSingleFile for best results)
dotnet publish -c Release \
  -r win-x64 \
  --self-contained true \
  -p:PublishSingleFile=true \
  -p:PublishTrimmed=true \
  -p:TrimMode=link \
  -o ./publish/win-x64-trimmed
```

**Size comparison (typical WPF app):**

| Mode | Approximate size |
|---|---|
| Framework-dependent | ~1–5 MB |
| Self-contained (no trim) | ~80–200 MB |
| Self-contained + trimmed | ~20–60 MB |
| Self-contained + trimmed + compressed | ~15–40 MB |

Enable ReadyToRun (pre-JIT) for faster startup:
```bash
-p:PublishReadyToRun=true
```

Enable compression for single-file (slower startup, smaller download):
```bash
-p:EnableCompressionInSingleFile=true
```

### Complete publish configuration in .csproj

Instead of long command lines, set properties in the project file:

```xml
<Project Sdk="Microsoft.NET.Sdk">
  <PropertyGroup>
    <OutputType>WinExe</OutputType>
    <TargetFramework>net8.0-windows</TargetFramework>
    <UseWPF>true</UseWPF>
    <Nullable>enable</Nullable>

    <!-- Publish settings -->
    <PublishSingleFile>true</PublishSingleFile>
    <SelfContained>true</SelfContained>
    <RuntimeIdentifier>win-x64</RuntimeIdentifier>
    <PublishTrimmed>true</PublishTrimmed>
    <PublishReadyToRun>true</PublishReadyToRun>
  </PropertyGroup>
</Project>
```

Then just: `dotnet publish -c Release -o ./publish`

### Code signing with signtool.exe

Unsigned executables trigger Windows SmartScreen ("Windows protected your PC"). Code signing with a certificate removes this warning.

```powershell
# Sign with a PFX certificate file
signtool sign `
  /f "MyCert.pfx" `
  /p "certificate-password" `
  /tr "http://timestamp.digicert.com" `
  /td sha256 `
  /fd sha256 `
  "publish\ChatApp.exe"

# Sign with a certificate from the Windows certificate store
signtool sign `
  /n "My Company Name" `
  /tr "http://timestamp.digicert.com" `
  /td sha256 `
  /fd sha256 `
  "publish\ChatApp.exe"

# Verify the signature
signtool verify /pa "publish\ChatApp.exe"
```

Certificates can be obtained from:
- DigiCert, Sectigo, GlobalSign (commercial, ~$200–500/year)
- Azure Trusted Signing (Microsoft's service, usage-based pricing)

### MSIX packaging — Microsoft Store and enterprise

MSIX is the modern Windows packaging format. It supports clean install, clean uninstall, sandboxing, and auto-update.

```xml
<!-- Add to .csproj for MSIX publishing via Visual Studio -->
<Project Sdk="Microsoft.NET.Sdk">
  <ItemGroup>
    <PackageReference Include="Microsoft.Windows.SDK.BuildTools" Version="10.0.22621.756" />
  </ItemGroup>
</Project>
```

Build MSIX from Visual Studio:
1. Right-click project → Publish → MSIX Package
2. Or use `msbuild /p:Configuration=Release /p:AppxPackage=true`

From command line:
```bash
dotnet publish -c Release -p:GenerateAppxPackageOnBuild=true
```

MSIX gives you:
- Clean installs to `%ProgramFiles%\WindowsApps`
- Automatic rollback on failed install
- Side-loading for enterprise without the Store
- Microsoft Store submission

### ClickOnce — enterprise web deployment

ClickOnce is the original .NET deployment model. Users install from a URL and get automatic updates.

```bash
# Publish ClickOnce from command line
dotnet publish -c Release /p:PublishUrl=https://deploy.example.com/chatapp/ /p:InstallUrl=https://deploy.example.com/chatapp/ /p:PublishProtocol=Web /target:Publish
```

Or configure in Visual Studio: Project Properties → Publish → ClickOnce

Best for: internal enterprise apps where you control the distribution URL.

### Auto-update with Squirrel.Windows

Squirrel.Windows provides GitHub-style auto-update for desktop apps.

```bash
# Install Squirrel
dotnet add package Squirrel.Windows
```

```csharp
// In Program.cs — check for updates on startup
using Squirrel;

await using var mgr = await UpdateManager.GitHubUpdateManager("https://github.com/myorg/chatapp");
var newVersion = await mgr.UpdateApp();
if (newVersion != null)
    Console.WriteLine($"Updated to {newVersion.Version}");
```

```bash
# Package a release with Squirrel (creates installer + delta packages)
Squirrel --releasify ChatApp.exe --releaseDir ./releases --icon app.ico
```

Upload the `releases/` folder to GitHub Releases. Squirrel handles:
- NSIS-based installer creation
- Delta packages (only download changed files)
- Silent background updates
- Uninstaller registration in Add/Remove Programs

### Publishing to the Microsoft Store

1. Create a developer account at partner.microsoft.com (~$19 one-time fee)
2. Reserve your app name
3. Package as MSIX: `dotnet publish -c Release -p:GenerateAppxPackageOnBuild=true`
4. Run the Windows App Certification Kit (WACK): `appcert.exe run -apptype Desktop -apppath "ChatApp.exe" -reportoutputpath report.xml`
5. Submit through Partner Center — review takes 1–3 business days

Store gives you:
- Discovery among 1.3B Windows users
- Microsoft-managed code signing
- Auto-updates via the Store

## Try It

1. Run `dotnet publish -c Release -r win-x64 --self-contained true -p:PublishSingleFile=true -o ./publish` on any of the Module 14 projects. Open `./publish` and note the single `.exe` file.
2. Add `-p:PublishTrimmed=true` and compare the file size before and after.
3. Open the published `.exe` in Explorer, right-click → Properties → Digital Signatures tab. Notice it's unsigned. Research what a DigiCert OV certificate costs.
4. Add Squirrel.Windows to a project, call `UpdateManager.GitHubUpdateManager` on startup, and push a release to a test GitHub repo.

## Summary

`dotnet publish -r <rid> --self-contained true -p:PublishSingleFile=true` produces a single executable for any platform. `-p:PublishTrimmed=true` cuts the size dramatically. Code signing with `signtool.exe` removes Windows SmartScreen warnings. MSIX is the modern packaging format for the Microsoft Store and enterprise. ClickOnce is simpler for internal deployments. Squirrel.Windows enables GitHub-based auto-update with minimal code. The full pipeline: `dotnet publish` → sign → package as MSIX or Squirrel → distribute.
