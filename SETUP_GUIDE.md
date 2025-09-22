# Biometric Blockchain Web Application - Setup Guide

## 🚀 Quick Setup (Windows)

### Option 1: Using Batch File (Recommended)
1. Double-click `start_web.bat`
2. The script will automatically:
   - Check for Python installation
   - Install required dependencies
   - Setup fingerprint database
   - Start the web application
3. Open your browser and go to `http://localhost:5000`

### Option 2: Manual Setup

#### Step 1: Install Python
1. Download Python 3.7+ from https://www.python.org/downloads/
2. During installation, check "Add Python to PATH"
3. Verify installation: Open Command Prompt and run `python --version`

#### Step 2: Install Dependencies
```cmd
pip install -r requirements.txt
```

#### Step 3: Setup Fingerprint Database
```cmd
python setup_fingerprints.py
```

#### Step 4: Start Web Application
```cmd
python start_web.py
```

## 🐧 Linux/macOS Setup

### Step 1: Install Python
```bash
# Ubuntu/Debian
sudo apt update
sudo apt install python3 python3-pip

# macOS (with Homebrew)
brew install python3
```

### Step 2: Install Dependencies
```bash
pip3 install -r requirements.txt
```

### Step 3: Setup Fingerprint Database
```bash
python3 setup_fingerprints.py
```

### Step 4: Start Web Application
```bash
python3 start_web.py
```

## 🔧 Troubleshooting

### Python Not Found
- **Windows**: Reinstall Python and check "Add Python to PATH"
- **Linux/macOS**: Use `python3` instead of `python`

### Permission Denied (PowerShell)
- Run PowerShell as Administrator
- Or use Command Prompt instead

### Dependencies Installation Failed
```cmd
# Upgrade pip first
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### Port Already in Use
- Change port in `start_web.py` (line with `app.run(port=5000)`)
- Or kill the process using port 5000

### No Fingerprint Images
- Add images to `fingerprints/` directory
- Supported formats: .png, .jpg, .jpeg, .bmp
- Run `python setup_fingerprints.py` to copy test images

## 📱 Using the Web Application

### 1. First Time Setup
1. Open browser: `http://localhost:5000`
2. Click "Register" to create account
3. Fill in username, email, password
4. Click "Create Account"
5. Login with your credentials

### 2. Process Fingerprint
1. Go to Dashboard
2. Select fingerprint image from dropdown
3. Add description (optional)
4. Click "Process Fingerprint"
5. Wait for processing to complete

### 3. Encode Secret Data
1. Select processed fingerprint
2. Enter data title
3. Type secret message
4. Click "Encode Data"
5. Data will be encrypted and embedded

### 4. Decode Secret Data
1. Select same fingerprint used for encoding
2. Enter embedded image path
3. Click "Decode Data"
4. Your secret message will be displayed

## 🔐 Security Notes

- **Passwords**: Use strong, unique passwords
- **Data**: Only encode non-sensitive test data initially
- **Network**: Application runs on localhost only by default
- **Database**: SQLite database is created locally

## 📁 File Structure After Setup

```
biometric-blockchain/
├── src/
│   ├── app.py                    # Web application
│   ├── templates/                # HTML templates
│   └── biometric/               # Core modules
├── fingerprints/                 # Fingerprint images
├── output/                      # Generated files
├── biometric_blockchain.db      # SQLite database
├── blockchain.json              # Blockchain data
├── start_web.py                 # Startup script
├── start_web.bat               # Windows batch file
└── requirements.txt             # Dependencies
```

## 🆘 Getting Help

### Check Logs
- Look at console output for error messages
- Check browser developer tools (F12) for frontend errors

### Common Error Messages

**"Python not found"**
- Install Python and add to PATH

**"Module not found"**
- Run `pip install -r requirements.txt`

**"Port already in use"**
- Change port or kill existing process

**"No fingerprint images"**
- Add images to `fingerprints/` directory

**"Database error"**
- Delete `biometric_blockchain.db` to reset

### Reset Everything
1. Delete `biometric_blockchain.db`
2. Delete `blockchain.json`
3. Restart the application

## 🎯 Next Steps

1. **Test Basic Functionality**: Process a fingerprint and encode/decode data
2. **Add More Images**: Add your own fingerprint images
3. **Explore Features**: Try different data types and sizes
4. **Customize**: Modify the interface or add new features

## 📞 Support

If you encounter issues:
1. Check this setup guide
2. Review error messages in console
3. Check browser developer tools
4. Verify all dependencies are installed
5. Try resetting the database

The application is designed to be user-friendly and should work out of the box with proper Python installation.
