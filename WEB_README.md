# Biometric Blockchain Web Application

A secure web-based system that combines fingerprint authentication with blockchain technology for data storage and retrieval.

## 🌟 Features

### Frontend Features
- **Modern Web Interface**: Responsive Bootstrap-based UI with intuitive navigation
- **User Authentication**: Secure login/registration system with session management
- **Fingerprint Selection**: Dropdown interface to select from available fingerprint images
- **Real-time Processing**: AJAX-based operations with loading indicators
- **Data Management**: Easy-to-use forms for encoding and decoding secret data
- **Dashboard**: Comprehensive overview of user's fingerprints and encoded data

### Backend Features
- **Flask REST API**: RESTful endpoints for all operations
- **SQLite Database**: User management and fingerprint record storage
- **Blockchain Integration**: Secure storage using the existing blockchain system
- **Session Security**: Secure session management with authentication
- **Error Handling**: Comprehensive error handling and user feedback

## 🚀 Quick Start

### 1. Setup Fingerprint Database
```bash
python setup_fingerprints.py
```

### 2. Start the Web Application
```bash
python start_web.py
```

### 3. Access the Application
Open your browser and go to: `http://localhost:5000`

## 📋 Usage Guide

### Step 1: Register/Login
1. Click "Register" to create a new account
2. Fill in username, email, and password
3. Click "Create Account"
4. Login with your credentials

### Step 2: Process a Fingerprint
1. Go to the Dashboard
2. In the "Process New Fingerprint" section:
   - Select a fingerprint image from the dropdown
   - Add an optional description
   - Click "Process Fingerprint"
3. The system will extract minutiae points and store the fingerprint in the blockchain

### Step 3: Encode Secret Data
1. In the "Encode Secret Data" section:
   - Select a processed fingerprint
   - Enter a title for your data
   - Type your secret message
   - Click "Encode Data"
2. The system will encrypt and embed your data in the fingerprint minutiae points

### Step 4: Decode Secret Data
1. In the "Decode Secret Data" section:
   - Select the same fingerprint used for encoding
   - Enter the path to the embedded image
   - Click "Decode Data"
2. The system will verify the fingerprint and extract your secret message

## 🔧 Technical Architecture

### Backend (Flask)
- **app.py**: Main Flask application with all routes and API endpoints
- **Database Models**: User, FingerprintRecord, EncodedData
- **API Endpoints**:
  - `/api/fingerprints` - Get available fingerprint images
  - `/api/process_fingerprint` - Process and store fingerprint
  - `/api/encode_data` - Encode secret data in fingerprint
  - `/api/decode_data` - Decode secret data from fingerprint
  - `/api/verify_fingerprint` - Verify fingerprint against stored template

### Frontend (HTML/CSS/JavaScript)
- **Templates**: Jinja2 templates with Bootstrap styling
- **Responsive Design**: Mobile-friendly interface
- **AJAX Operations**: Real-time data processing without page reloads
- **User Experience**: Loading indicators, error handling, success feedback

### Database Schema
```sql
User:
- id (Primary Key)
- username (Unique)
- email (Unique)
- password_hash
- created_at

FingerprintRecord:
- id (Primary Key)
- user_id (Foreign Key)
- fingerprint_id (Unique)
- image_path
- description
- has_embedded_data
- created_at
- last_accessed

EncodedData:
- id (Primary Key)
- fingerprint_id
- data_title
- encoded_data (JSON)
- created_at
- last_accessed
```

## 🔐 Security Features

1. **Password Hashing**: Uses Werkzeug's secure password hashing
2. **Session Management**: Secure session handling with Flask sessions
3. **Authentication**: Required for all API endpoints
4. **Blockchain Verification**: Fingerprint verification through blockchain
5. **Triple AES Encryption**: Data encrypted with 3 layers of AES-256
6. **Data Integrity**: CRC32 checksums for data verification

## 📁 File Structure

```
biometric-blockchain/
├── src/
│   ├── app.py                 # Flask web application
│   ├── main.py               # Original CLI application
│   ├── biometric/            # Fingerprint processing modules
│   ├── blockchain/           # Blockchain implementation
│   └── templates/            # HTML templates
│       ├── base.html         # Base template
│       ├── index.html        # Home page
│       ├── login.html        # Login page
│       ├── register.html     # Registration page
│       └── dashboard.html    # Main dashboard
├── fingerprints/             # Fingerprint image database
├── output/                   # Generated images and data
├── start_web.py             # Web application startup script
├── setup_fingerprints.py    # Fingerprint database setup
└── requirements.txt         # Python dependencies
```

## 🛠️ Development

### Adding New Features
1. **Backend**: Add new routes in `src/app.py`
2. **Frontend**: Create new templates in `src/templates/`
3. **Database**: Add new models in `src/app.py`

### Testing
1. Start the application: `python start_web.py`
2. Open browser: `http://localhost:5000`
3. Test all operations through the web interface

### Debugging
- Flask runs in debug mode by default
- Check console output for errors
- Use browser developer tools for frontend debugging

## 🔄 API Reference

### Authentication Required
All API endpoints require user authentication via session.

### GET /api/fingerprints
Returns list of available fingerprint images.

**Response:**
```json
[
  {
    "filename": "fingerprint_0001.png",
    "path": "fingerprints/fingerprint_0001.png",
    "display_name": "fingerprint 0001"
  }
]
```

### POST /api/process_fingerprint
Process a fingerprint image and add to blockchain.

**Request:**
```json
{
  "image_path": "fingerprints/fingerprint_0001.png",
  "description": "Right thumb"
}
```

**Response:**
```json
{
  "success": true,
  "fingerprint_id": "uuid-string",
  "block_hash": "blockchain-hash",
  "message": "Fingerprint processed successfully"
}
```

### POST /api/encode_data
Encode secret data in a processed fingerprint.

**Request:**
```json
{
  "fingerprint_id": "uuid-string",
  "image_path": "fingerprints/fingerprint_0001.png",
  "data_title": "Personal Notes",
  "secret_data": "My secret message"
}
```

### POST /api/decode_data
Decode secret data from an embedded fingerprint.

**Request:**
```json
{
  "fingerprint_id": "uuid-string",
  "embedded_image_path": "output/embedded_data.png",
  "verify_image_path": "fingerprints/fingerprint_0001.png"
}
```

## 🚨 Troubleshooting

### Common Issues

1. **No fingerprint images found**
   - Run `python setup_fingerprints.py`
   - Add images to `fingerprints/` directory

2. **Database errors**
   - Delete `biometric_blockchain.db` to reset
   - Restart the application

3. **Port already in use**
   - Change port in `start_web.py`
   - Kill existing processes on port 5000

4. **Dependencies missing**
   - Run `pip install -r requirements.txt`
   - Check Python version (3.7+ required)

## 🔮 Future Enhancements

1. **Real Fingerprint Scanner**: Integration with actual fingerprint sensors
2. **Multi-user Support**: Enhanced user management and permissions
3. **Data Sharing**: Secure data sharing between users
4. **Mobile App**: React Native or Flutter mobile application
5. **Cloud Storage**: Integration with cloud storage providers
6. **Advanced Analytics**: Usage statistics and performance metrics

## 📄 License

This project is part of the Biometric Blockchain System. See the main README for license information.

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## 📞 Support

For issues and questions:
1. Check the troubleshooting section
2. Review the API documentation
3. Check the console output for errors
4. Create an issue in the repository
