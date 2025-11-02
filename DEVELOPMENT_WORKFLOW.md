# Development Workflow - When to Restart Services

## Overview

Different parts of your application have different reload behaviors. Here's what you need to know:

## 🔄 Dashboard (Flask Web Server)

**Status**: ✅ **Auto-reloads** (with some limitations)

The dashboard runs with `debug=True`, which enables Flask's auto-reloader.

### What Auto-Reloads:
- ✅ **Python code changes** (`*.py` files)
  - Changes to `src/dashboard/app.py`
  - Changes to `src/processor.py`
  - Changes to `src/services/*.py`
  - Changes to `src/classifiers/*.py`
  - Changes to `src/analytics.py`
  - Changes to `src/config.py`
  
- ⚠️ **HTML templates** - Usually reloads, but may need browser refresh
  - Changes to `src/dashboard/templates/dashboard.html`

### What Requires Manual Restart:
- ❌ **JavaScript/CSS in templates** - Browser cache may need clearing
- ❌ **Configuration file changes** - If cached in memory
- ❌ **Environment variable changes** - Requires restart
- ❌ **Import path changes** - May require restart

### How to Know It Reloaded:
When you save a Python file, you'll see in the terminal:
```
 * Detected change in 'path/to/file.py', reloading
 * Restarting with stat
```

### When to Manually Restart:
1. After adding new Python modules/packages
2. After changing environment variables
3. After modifying `start_dashboard.py` itself
4. If auto-reload seems stuck
5. After changing static file paths

**To restart**: Press `Ctrl+C` in the terminal, then run `python start_dashboard.py` again

---

## 🎯 Demo Script (`run_demo.py`)

**Status**: ⚠️ **Doesn't keep running** - Runs once and exits

The demo script is **not a server** - it runs, processes emails, shows results, and exits.

### Behavior:
- Runs once per execution
- Processes emails and displays results
- Then exits automatically
- No restart needed - just run again when you want

### When to Re-run:
- When you want to process more emails
- After making code changes that affect email processing
- When you need fresh data

**To run**: `python run_demo.py` (run it whenever you need it)

---

## 📝 Best Practices for Development

### 1. Python Code Changes
```bash
# Most Python changes auto-reload in dashboard
# Just save the file and wait for Flask to reload
# Check terminal for reload confirmation
```

### 2. HTML/JavaScript Changes
```bash
# After changing dashboard.html:
# 1. Save the file
# 2. Wait a moment for Flask to reload (if it does)
# 3. Hard refresh browser: Ctrl+Shift+R (or Cmd+Shift+R on Mac)
# 4. Or clear browser cache if changes don't appear
```

### 3. Testing Changes
```bash
# After making changes:
# 1. Check terminal for reload confirmation
# 2. Refresh browser
# 3. Test the functionality
# 4. If it doesn't work, restart dashboard manually
```

### 4. Multiple Changes
```bash
# If you make multiple files changes quickly:
# Wait for Flask to finish reloading before making next change
# Or restart manually to avoid conflicts
```

---

## 🛠️ Quick Reference

| Component | Auto-Reload? | Keep Running? | Restart Command |
|-----------|--------------|---------------|----------------|
| **Dashboard** | ✅ Yes (Python) | ✅ Yes | `Ctrl+C` then `python start_dashboard.py` |
| **Demo Script** | N/A | ❌ No | `python run_demo.py` (runs once) |

---

## 🔍 Troubleshooting Auto-Reload

### Problem: Changes not appearing after saving

**Solution 1: Check Terminal**
```bash
# Look for reload messages in terminal
# If you see errors, restart manually
```

**Solution 2: Browser Cache**
```bash
# Hard refresh: Ctrl+Shift+R (Windows/Linux) or Cmd+Shift+R (Mac)
# Or open in incognito/private mode
```

**Solution 3: Manual Restart**
```bash
# If auto-reload isn't working:
# 1. Press Ctrl+C to stop dashboard
# 2. Run: python start_dashboard.py
```

### Problem: Auto-reload causing errors

**Solution**: Restart manually. Sometimes Flask's reloader gets confused with complex changes.

### Problem: Static files (JS/CSS) not updating

**Solution**: 
1. Hard refresh browser (Ctrl+Shift+R)
2. Clear browser cache
3. Check browser DevTools Network tab to see if files are being cached

---

## 💡 Pro Tips

1. **Keep Terminal Visible**: Watch for Flask reload messages
2. **Use Browser DevTools**: Check Console for JavaScript errors
3. **Test Incrementally**: Make small changes and test frequently
4. **Restart When Unsure**: If something doesn't work, restart - it's quick
5. **Check Logs**: Terminal logs show what's happening during reload

---

## 🚀 Typical Development Flow

```bash
# Terminal 1: Keep dashboard running
python start_dashboard.py

# Terminal 2: Make code changes
# (Edit files in your editor)

# When you save:
# 1. Flask detects change
# 2. Automatically reloads
# 3. Check terminal for confirmation
# 4. Refresh browser to see changes

# For major changes or if stuck:
# Press Ctrl+C in Terminal 1
# Run: python start_dashboard.py
```

---

## ⚠️ Important Notes

1. **First Time Setup**: Always run `python start_dashboard.py` initially
2. **Dependencies**: If you install new packages, restart dashboard
3. **Config Changes**: Environment/config changes need restart
4. **Import Errors**: New imports may need restart to be recognized
5. **Browser**: Always refresh browser after HTML/JS changes

---

## 📚 Summary

- **Dashboard**: Auto-reloads Python code ✅ | Browser refresh needed for HTML/JS ⚠️
- **Demo**: Run whenever you need it - doesn't keep running
- **Best Practice**: Watch terminal for reload messages, refresh browser as needed

