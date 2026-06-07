# Lesson 05 — Deploying a C# App

## What You'll Learn
How to publish and deploy C# applications — both desktop apps (self-contained executables) and web APIs (ASP.NET Core).

---

## 1. Publishing a Desktop App

`dotnet publish` packages your app into a distributable form.

### Self-Contained Executable (No .NET Required on Target)

```bash
# Produces a single .exe that includes the .NET runtime
dotnet publish -c Release -r win-x64 --self-contained true -p:PublishSingleFile=true

# Output: bin/Release/net8.0/win-x64/publish/YourApp.exe
```

The user gets one file. They double-click it. No .NET installation required.

### Framework-Dependent (Smaller, Requires .NET on Target)

```bash
# Smaller output — relies on the user having .NET installed
dotnet publish -c Release -r win-x64 --self-contained false
```

### Multi-Platform

```bash
# Windows x64
dotnet publish -c Release -r win-x64 --self-contained true

# macOS arm64 (Apple Silicon)
dotnet publish -c Release -r osx-arm64 --self-contained true

# Linux x64
dotnet publish -c Release -r linux-x64 --self-contained true
```

---

## 2. Creating an Installer

Raw executables work, but users expect installers. Options:

### NSIS (Free, Windows)
```nsi
; installer.nsi
Name "My App"
OutFile "MyAppSetup.exe"
InstallDir "$PROGRAMFILES\MyApp"

Section
  SetOutPath $INSTDIR
  File "publish\MyApp.exe"
  CreateShortcut "$DESKTOP\MyApp.lnk" "$INSTDIR\MyApp.exe"
SectionEnd
```

### WiX Toolset (MSI, Professional)
```bash
dotnet tool install --global wix
wix build installer.wxs -o MyApp.msi
```

### Inno Setup (Free, Easy)
Point and click GUI — generates a `setup.exe`.

---

## 3. Deploying an ASP.NET Core Web API

### Option A: Deploy to Azure App Service

```bash
# Publish locally
dotnet publish -c Release -o ./publish

# Deploy via Azure CLI
az login
az webapp create --resource-group MyGroup --plan MyPlan --name myapp --runtime "DOTNET:8"
az webapp deploy --resource-group MyGroup --name myapp --src-path ./publish.zip --type zip
```

Or from Visual Studio: Right-click project → Publish → Azure → App Service.

### Option B: Docker on any VPS

```dockerfile
# Dockerfile
FROM mcr.microsoft.com/dotnet/aspnet:8.0 AS base
WORKDIR /app
EXPOSE 80

FROM mcr.microsoft.com/dotnet/sdk:8.0 AS build
WORKDIR /src
COPY ["MyApi.csproj", "."]
RUN dotnet restore
COPY . .
RUN dotnet publish -c Release -o /app/publish

FROM base AS final
WORKDIR /app
COPY --from=build /app/publish .
ENTRYPOINT ["dotnet", "MyApi.dll"]
```

```bash
docker build -t myapi .
docker run -p 80:80 -e "DATABASE_URL=..." myapi
```

### Option C: Systemd on Ubuntu

```bash
# Install the .NET runtime on Ubuntu
wget https://packages.microsoft.com/config/ubuntu/22.04/packages-microsoft-prod.deb -O packages-microsoft-prod.deb
dpkg -i packages-microsoft-prod.deb
apt update && apt install -y aspnetcore-runtime-8.0

# Copy your published app
scp -r ./publish deploy@server:/home/deploy/myapp

# Create systemd service
cat > /etc/systemd/system/myapp.service << EOF
[Unit]
Description=My ASP.NET Core App
After=network.target

[Service]
WorkingDirectory=/home/deploy/myapp
ExecStart=/usr/bin/dotnet /home/deploy/myapp/MyApi.dll
Restart=always
Environment=ASPNETCORE_ENVIRONMENT=Production
Environment=ASPNETCORE_URLS=http://localhost:5000

[Install]
WantedBy=multi-user.target
EOF

systemctl enable myapp && systemctl start myapp
```

Then Nginx proxies from port 80/443 to `localhost:5000`.

---

## 4. Environment Configuration in ASP.NET Core

ASP.NET Core reads `appsettings.json` and environment variables:

```json
// appsettings.json (committed to git — no secrets)
{
  "Logging": {
    "LogLevel": { "Default": "Information" }
  },
  "AllowedHosts": "*"
}

// appsettings.Production.json (committed — overrides for prod, no secrets)
{
  "Logging": {
    "LogLevel": { "Default": "Warning" }
  }
}
```

Secrets via environment variables:
```bash
# On the server / in the platform dashboard
export ConnectionStrings__DefaultConnection="Server=...;Database=...;Password=..."
export JwtSettings__Secret="your-real-secret"
```

ASP.NET Core maps `__` (double underscore) to nested JSON keys.

---

## 5. Auto-Update

For desktop apps, use [Squirrel](https://github.com/Squirrel/Squirrel.Windows) or [Velopack](https://velopack.io):

```bash
# Velopack
dotnet tool install -g vpk
vpk pack --packId MyApp --packVersion 1.0.0 --packDir publish/ --mainExe MyApp.exe
```

The app checks for updates on startup and installs them silently (like Discord does).

---

## Key Takeaways

- `dotnet publish -r win-x64 --self-contained true -p:PublishSingleFile=true` makes a single portable .exe
- For web APIs, the standard stack is: Nginx → ASP.NET Core → PostgreSQL (same as Python, just C#)
- Use Docker for consistent deployments — the official `mcr.microsoft.com/dotnet` images are well-maintained
- ASP.NET Core reads config from `appsettings.json` + environment variables — secrets always go in env vars
- For auto-updating desktop apps, Velopack handles the update loop (download → verify → apply)
