# VS Code Setup for Biometric Blockchain Web Application

## 🚀 Quick Start in VS Code

### Method 1: Using the Run Script (Recommended)
1. Open VS Code in the project directory
2. Open the terminal (Ctrl+`)
3. Run: `python run_in_vscode.py`
4. Open browser: `http://localhost:5000`

### Method 2: Using VS Code Tasks
1. Press `Ctrl+Shift+P`
2. Type "Tasks: Run Task"
3. Select "Run Web Application"

### Method 3: Using Debug Configuration
1. Go to Run and Debug (Ctrl+Shift+D)
2. Select "Run Biometric Blockchain Web App"
3. Click the play button

## 📁 VS Code Configuration Files

The following files have been created for VS Code:

### `.vscode/launch.json`
- Debug configurations for running the web app
- Demo script runner
- Test script runner

### `.vscode/settings.json`
- Python interpreter settings
- Linting configuration
- File exclusions

### `.vscode/tasks.json`
- Build tasks for common operations
- Run web application
- Install dependencies
- Setup fingerprints
- Test application

## 🔧 Available Tasks

Press `Ctrl+Shift+P` and type "Tasks: Run Task" to see:

1. **Run Web Application** - Starts the Flask web server
2. **Install Dependencies** - Installs required packages
3. **Setup Fingerprints** - Sets up fingerprint database
4. **Test Application** - Runs the test suite

## 🎯 How to Use

### Step 1: Open Project
```bash
# Open VS Code in the project directory
code .
```

### Step 2: Install Python Extension
- Install the Python extension for VS Code
- Select Python interpreter (Ctrl+Shift+P → "Python: Select Interpreter")

### Step 3: Run the Application
```bash
# In VS Code terminal
python run_in_vscode.py
```

### Step 4: Access the Web App
- Open browser: `http://localhost:5000`
- Register a new account
- Start using the biometric blockchain system

## 🐛 Troubleshooting

### Python Not Found
1. Install Python 3.7+ from https://python.org
2. Make sure to check "Add Python to PATH"
3. Restart VS Code
4. Select Python interpreter: Ctrl+Shift+P → "Python: Select Interpreter"

### Dependencies Not Installed
1. Run task: "Install Dependencies"
2. Or manually: `pip install -r requirements.txt`

### No Fingerprint Images
1. Run task: "Setup Fingerprints"
2. Or manually: `python setup_fingerprints.py`

### Port Already in Use
1. Change port in `src/app.py` (line with `app.run(port=5000)`)
2. Or kill process using port 5000

## 📋 VS Code Features Used

- **Integrated Terminal**: Run commands directly in VS Code
- **Debug Configuration**: Step through code and set breakpoints
- **Tasks**: Automate common development tasks
- **Python Extension**: IntelliSense, linting, formatting
- **Git Integration**: Version control support

## 🎨 Recommended Extensions

Install these VS Code extensions for better development experience:

1. **Python** - Microsoft Python extension
2. **Python Docstring Generator** - Auto-generate docstrings
3. **Python Indent** - Better Python indentation
4. **autoDocstring** - Generate docstrings
5. **GitLens** - Enhanced Git capabilities
6. **Bracket Pair Colorizer** - Color matching brackets
7. **Indent Rainbow** - Colorize indentation

## 🔄 Development Workflow

1. **Make Changes**: Edit code in VS Code
2. **Run Tests**: Use "Test Application" task
3. **Start Server**: Use "Run Web Application" task
4. **Debug Issues**: Use debug configuration
5. **Commit Changes**: Use Git integration

## 📱 Web Application Features

Once running, the web application provides:

- **Homepage**: Feature overview and getting started
- **User Registration**: Create new accounts
- **User Login**: Secure authentication
- **Dashboard**: Main application interface
- **Fingerprint Selection**: Dropdown to choose fingerprints
- **Data Encoding**: Encrypt and embed secret data
- **Data Decoding**: Extract secret data using fingerprint verification
- **Real-time Processing**: AJAX-based operations

## 🚨 Common Issues

### "Module not found" errors
- Run "Install Dependencies" task
- Check Python interpreter selection

### "Port already in use"
- Change port in `src/app.py`
- Or kill existing process

### "No fingerprint images"
- Run "Setup Fingerprints" task
- Add images to `fingerprints/` directory

### "Database error"
- Delete `biometric_blockchain.db` to reset
- Restart the application

## 🎉 Success!

When everything works, you should see:
- Terminal output showing Flask server starting
- Browser opening to `http://localhost:5000`
- Web application interface loading
- Ability to register, login, and use the system

The application is now ready for development and testing in VS Code!
