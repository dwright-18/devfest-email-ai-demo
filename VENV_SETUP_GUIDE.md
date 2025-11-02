# Virtual Environment Setup Guide

## What is a Virtual Environment?

A virtual environment is an isolated Python environment that allows you to:
- Install packages without affecting your system Python installation
- Manage different dependencies for different projects
- Avoid conflicts between package versions
- Keep your project dependencies organized and reproducible

## Your Virtual Environment is Now Set Up! ✅

### Current Status:
- ✅ Virtual environment created: `venv/`
- ✅ Virtual environment activated (notice the `(venv)` prefix in your terminal)
- ✅ Core packages installed: Flask, pandas, numpy, requests, slack-sdk, python-dotenv, pytest

### How to Use Your Virtual Environment:

#### 1. **Activate the Virtual Environment** (when you start working):
```powershell
.\venv\Scripts\Activate.ps1
```
You'll see `(venv)` at the beginning of your command prompt when it's active.

#### 2. **Deactivate the Virtual Environment** (when you're done):
```powershell
deactivate
```

#### 3. **Install New Packages** (while virtual environment is active):
```powershell
pip install package_name
```

#### 4. **Install from requirements.txt**:
```powershell
pip install -r requirements.txt
```

#### 5. **Save Current Packages to requirements.txt**:
```powershell
pip freeze > requirements.txt
```

### Important Notes:

1. **Always activate your virtual environment** before working on your project
2. **The `venv` folder** contains your virtual environment - don't delete it
3. **Add `venv/` to your `.gitignore`** file so it doesn't get committed to version control
4. **Google Cloud packages** had compatibility issues with Python 3.12 - you may need to install them separately or use different versions

### Troubleshooting:

- If you get execution policy errors on Windows, run: `Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser`
- If packages fail to install, try: `pip install --upgrade pip` first
- For Google Cloud packages, you might need to install them individually or use different versions

### Next Steps:

1. Your virtual environment is ready to use!
2. You can now run your Python scripts with the installed packages
3. If you need Google Cloud functionality, we can work on installing those packages separately
