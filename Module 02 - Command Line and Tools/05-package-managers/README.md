# Package Managers

## What You'll Learn

- What a package manager is and why it's essential for development
- How to use `pip` for Python packages and `npm` for JavaScript packages
- How to use system-level package managers (Homebrew, apt, winget)
- What virtual environments are and why Python requires them
- How dependency files (`requirements.txt`, `package.json`) work

---

## Explanation

As a developer, you rarely write everything from scratch. You build on top of **packages** — libraries of code written and maintained by other developers. A package might give you the ability to make HTTP requests, parse JSON, connect to a database, generate PDF files, or send emails, all in a few lines. **Package managers** are tools that automate the process of finding, downloading, installing, updating, and removing these packages.

Think of a package manager like an app store for code. Instead of manually downloading a library from a website, unzipping it, and figuring out where to put the files, you just type `pip install requests` and the package manager handles everything — including installing any other packages that `requests` depends on (its **dependencies**). This dependency resolution is crucial: modern software projects can depend on dozens or hundreds of packages, each with their own dependencies, and tracking them by hand would be a nightmare.

Every major language has its own package manager: Python uses **pip**, JavaScript/Node.js uses **npm** (or **yarn** or **pnpm**), Rust uses **cargo**, Go uses **go get**, and Ruby uses **gem**. At the operating system level, there are also system package managers: **Homebrew** on macOS, **apt** on Ubuntu/Debian Linux, **dnf** on Fedora, and **winget** or **Chocolatey** on Windows. These install not just code libraries but full applications like databases, runtimes, and developer tools.

A critical concept for Python is the **virtual environment**. If you install Python packages globally, different projects on your machine might need different — even incompatible — versions of the same package. A virtual environment creates an isolated, project-specific Python installation so each project gets exactly the packages it needs, at the versions it needs, without affecting other projects. This isolation is so important that it's considered bad practice to install Python packages globally.

---

## Key Concepts

### pip — Python Package Manager

```bash
# Install a package
pip install requests

# Install a specific version
pip install requests==2.31.0

# Install from requirements.txt
pip install -r requirements.txt

# Upgrade a package
pip install --upgrade requests

# Uninstall a package
pip uninstall requests

# List installed packages
pip list

# Show info about a specific package
pip show requests

# Search for packages (or use https://pypi.org)
pip search requests      # deprecated; use PyPI website instead

# Freeze current environment to requirements.txt
pip freeze > requirements.txt
```

### Python Virtual Environments

```bash
# Create a virtual environment (Python 3.3+)
python3 -m venv .venv

# Activate the virtual environment
source .venv/bin/activate          # Linux/macOS
.\.venv\Scripts\activate           # Windows PowerShell
.\.venv\Scripts\activate.bat       # Windows cmd

# Your prompt changes to show the venv is active:
(.venv) alice@laptop:~/myproject$

# Now install packages INTO the venv (not globally)
pip install flask pandas requests

# Deactivate when done
deactivate

# Always add .venv to your .gitignore — don't commit it!
echo ".venv" >> .gitignore
```

### requirements.txt

```
# requirements.txt — lists all dependencies for a project

requests==2.31.0
flask==3.0.0
pandas>=2.0.0,<3.0.0
pytest
black

# Install all at once:
pip install -r requirements.txt

# Create from your current environment:
pip freeze > requirements.txt
```

### npm — JavaScript/Node.js Package Manager

```bash
# Initialize a new project (creates package.json)
npm init
npm init -y      # accept all defaults

# Install a package
npm install express

# Install a dev-only dependency (not needed in production)
npm install --save-dev jest

# Install globally (for CLI tools)
npm install -g typescript
npm install -g nodemon

# Install all packages listed in package.json
npm install

# Remove a package
npm uninstall express

# Update packages
npm update

# List installed packages
npm list
npm list --depth=0     # top-level only

# Run a script defined in package.json
npm run start
npm run test
npm run build

# Check for security vulnerabilities
npm audit
npm audit fix
```

### package.json Explained

```json
{
  "name": "my-project",
  "version": "1.0.0",
  "description": "A sample Node.js project",
  "main": "index.js",
  "scripts": {
    "start": "node index.js",
    "dev": "nodemon index.js",
    "test": "jest"
  },
  "dependencies": {
    "express": "^4.18.2",
    "axios": "^1.6.0"
  },
  "devDependencies": {
    "jest": "^29.0.0",
    "nodemon": "^3.0.0"
  }
}
```

```
Version prefixes:
  ^4.18.2  → Compatible with 4.x.x (minor and patch updates OK)
  ~4.18.2  → Same minor version (patch updates only)
  4.18.2   → Exact version only (no updates)
  >=4.0.0  → Any version 4.0.0 or higher
  *        → Any version
```

### node_modules and .gitignore

```bash
# node_modules contains all installed packages
# It can be HUGE (thousands of files, hundreds of MB)
# NEVER commit it to Git!

# .gitignore should always include:
node_modules/
.venv/
__pycache__/
*.pyc
.env

# Anyone cloning your project reinstalls packages with:
npm install          # JavaScript
pip install -r requirements.txt   # Python
```

### System Package Managers

**macOS — Homebrew:**
```bash
# Install Homebrew (if not already installed)
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"

brew install git             # Install git
brew install python          # Install Python
brew install node            # Install Node.js
brew update                  # Update Homebrew itself
brew upgrade                 # Upgrade all installed packages
brew list                    # List installed packages
brew uninstall git           # Remove a package
brew search postgres         # Search for packages
```

**Ubuntu/Debian Linux — apt:**
```bash
sudo apt update              # Refresh package list
sudo apt install git         # Install git
sudo apt install python3     # Install Python 3
sudo apt install nodejs npm  # Install Node.js
sudo apt upgrade             # Upgrade all packages
sudo apt remove git          # Remove a package
apt search postgres          # Search for packages
```

**Windows — winget:**
```powershell
winget search git                    # Search
winget install Git.Git               # Install Git
winget install Python.Python.3.12    # Install Python
winget install OpenJS.NodeJS         # Install Node.js
winget upgrade --all                 # Upgrade all
winget list                          # List installed
```

---

## Try It

### Exercise 1 — Python Virtual Environment Workflow

Practice the correct, professional Python workflow:

```bash
# Create a new project
mkdir ~/my-python-project
cd ~/my-python-project

# Create a virtual environment
python3 -m venv .venv

# Activate it
source .venv/bin/activate       # Linux/macOS
# .\.venv\Scripts\activate      # Windows

# Confirm you're using the venv's Python
which python3                    # Should show path inside .venv
python3 --version

# Install packages into the venv
pip install requests
pip install rich                 # A pretty terminal output library

# Create a requirements file
pip freeze > requirements.txt
cat requirements.txt             # See what was recorded

# Write a tiny test script
cat > test_packages.py << 'EOF'
import requests
from rich.console import Console

console = Console()
console.print("[bold green]Packages are working![/bold green]")
response = requests.get("https://httpbin.org/get")
console.print(f"Status code: {response.status_code}")
EOF

python3 test_packages.py

# Deactivate when done
deactivate
```

---

### Exercise 2 — Node.js Project Setup

```bash
# Create a project directory
mkdir ~/my-node-project
cd ~/my-node-project

# Initialize package.json
npm init -y
cat package.json

# Install a package
npm install axios

# Look at what was installed
ls node_modules/ | head -20
cat package.json   # Notice dependencies section updated

# Install a dev dependency
npm install --save-dev nodemon

# Add scripts to package.json manually, or with sed:
# (Or just open it in VSCode and edit the scripts section)

# Create a test script
cat > index.js << 'EOF'
const axios = require('axios');

async function main() {
  const response = await axios.get('https://httpbin.org/get');
  console.log('Status:', response.status);
  console.log('URL:', response.data.url);
}

main();
EOF

node index.js
```

---

### Exercise 3 — Simulate a Fresh Install

This exercise shows why `requirements.txt` / `package.json` matter:

```bash
# Simulate sharing your Python project with someone new

# 1. Make sure you have your requirements.txt from Exercise 1
ls ~/my-python-project/requirements.txt

# 2. Simulate a "new machine" by creating a fresh project directory
mkdir ~/project-fresh-install
cd ~/project-fresh-install

# 3. Copy just the requirements file (not the venv!)
cp ~/my-python-project/requirements.txt .
cp ~/my-python-project/test_packages.py .

# 4. Set up a new venv and install from requirements
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# 5. Verify it works
python3 test_packages.py

# This is how every developer on a team gets the same
# dependencies without committing node_modules or .venv
deactivate
```

---

## Summary

Package managers are fundamental to modern software development — they automate the installation and management of the libraries your code depends on. Python uses `pip` with virtual environments to keep projects isolated; JavaScript uses `npm` with `package.json` to track and share dependencies. Always use a virtual environment for Python projects, always add `node_modules/` and `.venv/` to `.gitignore`, and always commit your dependency files (`requirements.txt` or `package.json`) so collaborators and deployment servers can reproduce your exact environment.
