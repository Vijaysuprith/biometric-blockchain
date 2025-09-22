from flask import Flask, render_template, request, jsonify, session, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from main import BiometricBlockchainSystem
import os
import uuid
import json
from datetime import datetime
import cv2
import numpy as np
import hmac
import hashlib
from typing import List

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key-change-this'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///biometric_blockchain.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# Initialize the biometric blockchain system
biometric_system = BiometricBlockchainSystem()
# Secret key derivation (deterministic, short 8 char with constraints)
SYMBOLS: List[str] = list("@#$%!?&*")
UPPERS: List[str] = [chr(c) for c in range(ord('A'), ord('Z')+1)]
LOWERS: List[str] = [chr(c) for c in range(ord('a'), ord('z')+1)]

def _derive_short_secret(block_hash: str) -> str:
    base = hmac.new(app.config['SECRET_KEY'].encode('utf-8'), block_hash.encode('utf-8'), hashlib.sha256).digest()
    # Ensure at least one of each required class
    u = UPPERS[base[0] % len(UPPERS)]
    l = LOWERS[base[1] % len(LOWERS)]
    s = SYMBOLS[base[2] % len(SYMBOLS)]
    # Fill remaining with letters (mixed case) for readability
    mixed_letters = UPPERS + LOWERS
    rest = [mixed_letters[base[3+i] % len(mixed_letters)] for i in range(5)]
    chars = [u, l, s] + rest
    # Deterministic shuffle using subsequent bytes
    for i in range(len(chars)-1, 0, -1):
        j = base[10 + i] % (i + 1)
        chars[i], chars[j] = chars[j], chars[i]
    return ''.join(chars[:8])

# Database Models
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(120), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationship to fingerprint records
    fingerprints = db.relationship('FingerprintRecord', backref='user', lazy=True)

class FingerprintRecord(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    fingerprint_id = db.Column(db.String(120), unique=True, nullable=False)
    image_path = db.Column(db.String(200), nullable=False)
    description = db.Column(db.String(200))
    has_embedded_data = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    last_accessed = db.Column(db.DateTime)

class EncodedData(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    fingerprint_id = db.Column(db.String(120), nullable=False)
    data_title = db.Column(db.String(200), nullable=False)
    encoded_data = db.Column(db.Text, nullable=False)  # JSON string of encrypted data
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    last_accessed = db.Column(db.DateTime)

# Initialize database
with app.app_context():
    db.create_all()

# Helper functions
def get_available_fingerprints():
    """Get list of available fingerprint images"""
    fingerprint_dir = "fingerprints"
    if not os.path.exists(fingerprint_dir):
        return []
    
    fingerprint_files = []
    for file in os.listdir(fingerprint_dir):
        if file.lower().endswith(('.png', '.jpg', '.jpeg', '.bmp')):
            fingerprint_files.append({
                'filename': file,
                'path': os.path.join(fingerprint_dir, file),
                'display_name': file.replace('_', ' ').replace('.png', '').replace('.jpg', '').replace('.jpeg', '').replace('.bmp', '')
            })
    
    return sorted(fingerprint_files, key=lambda x: x['display_name'])

def authenticate_user(username, password):
    """Authenticate user login"""
    user = User.query.filter_by(username=username).first()
    if user and check_password_hash(user.password_hash, password):
        return user
    return None

# Routes
@app.route('/')
def index():
    if 'user_id' in session:
        return redirect(url_for('encode_page'))
    return render_template('index.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        user = authenticate_user(username, password)
        if user:
            session['user_id'] = user.id
            session['username'] = user.username
            flash('Login successful!', 'success')
            return redirect(url_for('encode_page'))
        else:
            flash('Invalid username or password', 'error')
    
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        email = request.form['email']
        password = request.form['password']
        
        # Check if user already exists
        if User.query.filter_by(username=username).first():
            flash('Username already exists', 'error')
            return render_template('register.html')
        
        if User.query.filter_by(email=email).first():
            flash('Email already exists', 'error')
            return render_template('register.html')
        
        # Create new user
        user = User(
            username=username,
            email=email,
            password_hash=generate_password_hash(password)
        )
        db.session.add(user)
        db.session.commit()
        
        flash('Registration successful! Please login.', 'success')
        return redirect(url_for('login'))
    
    return render_template('register.html')

@app.route('/logout')
def logout():
    session.clear()
    flash('You have been logged out', 'info')
    return redirect(url_for('index'))


@app.route('/encode')
def encode_page():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    user = User.query.get(session['user_id'])
    fingerprints = FingerprintRecord.query.filter_by(user_id=user.id).all()
    return render_template('encode.html', user=user, fingerprints=fingerprints)

@app.route('/decode')
def decode_page():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    user = User.query.get(session['user_id'])
    fingerprints = FingerprintRecord.query.filter_by(user_id=user.id).all()
    return render_template('decode.html', user=user, fingerprints=fingerprints)

@app.route('/api/fingerprints')
def api_fingerprints():
    """API endpoint to get available fingerprints"""
    if 'user_id' not in session:
        return jsonify({'error': 'Not authenticated'}), 401
    
    fingerprints = get_available_fingerprints()
    return jsonify(fingerprints)

@app.route('/api/process_fingerprint', methods=['POST'])
def api_process_fingerprint():
    """API endpoint to process a fingerprint"""
    if 'user_id' not in session:
        return jsonify({'error': 'Not authenticated'}), 401
    
    data = request.get_json()
    image_path = data.get('image_path')
    description = data.get('description', '')
    fast = bool(data.get('fast', False))
    
    if not image_path or not os.path.exists(image_path):
        return jsonify({'error': 'Invalid image path'}), 400
    
    try:
        # Process fingerprint and add to blockchain
        fingerprint_id = str(uuid.uuid4())
        _, block_hash = biometric_system.process_fingerprint(image_path, fingerprint_id, fast=fast)
        
        # Save to database
        fingerprint_record = FingerprintRecord(
            user_id=session['user_id'],
            fingerprint_id=fingerprint_id,
            image_path=image_path,
            description=description
        )
        db.session.add(fingerprint_record)
        db.session.commit()
        
        # Derive a short secret key unique to this block hash (not stored server-side)
        secret_key = _derive_short_secret(block_hash)

        return jsonify({
            'success': True,
            'fingerprint_id': fingerprint_id,
            'block_hash': block_hash,
            'secret_key': secret_key
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/encode_data', methods=['POST'])
def api_encode_data():
    """API endpoint to encode data in fingerprint"""
    if 'user_id' not in session:
        return jsonify({'error': 'Not authenticated'}), 401
    
    data = request.get_json()
    fingerprint_id = data.get('fingerprint_id')
    image_path = data.get('image_path')
    data_title = data.get('data_title')
    secret_data = data.get('secret_data')
    fast = bool(data.get('fast', False))
    
    if not all([fingerprint_id, image_path, data_title, secret_data]):
        return jsonify({'error': 'Missing required fields'}), 400
    
    try:
        # Embed secret message
        output_path = f"output/embedded_data_{fingerprint_id}.png"
        biometric_system.embed_secret_message(image_path, secret_data, fingerprint_id, fast=fast)
        
        # Update fingerprint record
        fingerprint_record = FingerprintRecord.query.filter_by(fingerprint_id=fingerprint_id).first()
        if fingerprint_record:
            fingerprint_record.has_embedded_data = True
            fingerprint_record.last_accessed = datetime.utcnow()
        
        # Save encoded data record
        encoded_record = EncodedData(
            fingerprint_id=fingerprint_id,
            data_title=data_title,
            encoded_data=json.dumps({'data': secret_data, 'timestamp': datetime.utcnow().isoformat()})
        )
        db.session.add(encoded_record)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Data encoded successfully',
            'output_path': output_path
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/decode_data', methods=['POST'])
def api_decode_data():
    """API endpoint to decode data from fingerprint"""
    if 'user_id' not in session:
        return jsonify({'error': 'Not authenticated'}), 401
    
    data = request.get_json()
    fingerprint_id = data.get('fingerprint_id')
    embedded_image_path = data.get('embedded_image_path')
    verify_image_path = data.get('verify_image_path')
    provided_secret_key = data.get('secret_key')
    
    if not fingerprint_id:
        return jsonify({'error': 'Missing required fields'}), 400
    
    try:
        # Load fingerprint record and ensure it belongs to the user
        fingerprint_record = FingerprintRecord.query.filter_by(fingerprint_id=fingerprint_id, user_id=session['user_id']).first()
        if not fingerprint_record:
            return jsonify({'error': 'Fingerprint not found'}), 404
        
        # Only allow decoding if data has been embedded
        if not fingerprint_record.has_embedded_data:
            return jsonify({'success': False, 'message': 'No encoded text found for this fingerprint.'}), 200
        
        # Compute expected secret from the original block hash
        block_hash = biometric_system.get_block_hash_for_fingerprint(fingerprint_id)
        if not block_hash:
            return jsonify({'error': 'Blockchain record not found for this fingerprint.'}), 400
        expected_secret_key = _derive_short_secret(block_hash)

        if not provided_secret_key or provided_secret_key != expected_secret_key:
            return jsonify({'error': 'Invalid or missing secret key.'}), 403

        # Resolve paths if not provided
        resolved_embedded_path = embedded_image_path or f"output/embedded_data_{fingerprint_id}.png"
        # Fallback to generic path if id-specific file not found
        if not os.path.exists(resolved_embedded_path):
            generic_path = "output/embedded_data.png"
            if os.path.exists(generic_path):
                resolved_embedded_path = generic_path
        resolved_verify_path = verify_image_path or fingerprint_record.image_path

        # Enforce that the verification image must match the original processed image
        if verify_image_path and os.path.normpath(verify_image_path) != os.path.normpath(fingerprint_record.image_path):
            return jsonify({'error': 'Selected fingerprint image does not match the original processed image.'}), 400
        
        if not os.path.exists(resolved_embedded_path):
            return jsonify({'error': f'Embedded image not found at {resolved_embedded_path}'}), 400
        if not os.path.exists(resolved_verify_path):
            return jsonify({'error': f'Verification image not found at {resolved_verify_path}'}), 400
        
        # Verify fingerprint and extract data
        decoded_message = biometric_system.extract_secret_message(
            resolved_embedded_path,
            resolved_verify_path,
            fingerprint_id
        )
        
        # Update access time
        fingerprint_record.last_accessed = datetime.utcnow()
        db.session.commit()
        
        return jsonify({
            'success': True,
            'decoded_data': decoded_message
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/verify_fingerprint', methods=['POST'])
def api_verify_fingerprint():
    """API endpoint to verify fingerprint"""
    if 'user_id' not in session:
        return jsonify({'error': 'Not authenticated'}), 401
    
    data = request.get_json()
    fingerprint_id = data.get('fingerprint_id')
    image_path = data.get('image_path')
    
    if not all([fingerprint_id, image_path]):
        return jsonify({'error': 'Missing required fields'}), 400
    
    try:
        is_verified, metadata = biometric_system.verify_fingerprint(image_path, fingerprint_id)
        
        return jsonify({
            'success': True,
            'verified': is_verified,
            'has_embedded_data': metadata.get('has_embedded_data', False) if metadata else False
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
