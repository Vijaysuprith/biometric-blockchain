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
# Read the signing key from the environment so it is never committed to source control.
# A development fallback keeps the demo runnable, but warns loudly.
_DEV_SECRET = 'dev-only-insecure-key-change-me'
app.config['SECRET_KEY'] = os.environ.get('BIOCHAIN_SECRET_KEY', _DEV_SECRET)
if app.config['SECRET_KEY'] == _DEV_SECRET:
    print("WARNING: BIOCHAIN_SECRET_KEY is not set - using an insecure development key.")
app.config['SESSION_COOKIE_HTTPONLY'] = True
app.config['SESSION_COOKIE_SAMESITE'] = 'Lax'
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

ALLOWED_IMAGE_DIRS = ("fingerprints", "test_data", "output")

def is_safe_image_path(path):
    """Allow only image files inside the project's image folders.

    Prevents path-traversal requests such as '../../etc/passwd' or absolute
    paths from making the server read arbitrary files.
    """
    if not path or not isinstance(path, str):
        return False
    if not path.lower().endswith(('.png', '.jpg', '.jpeg', '.bmp')):
        return False
    resolved = os.path.realpath(path)
    for folder in ALLOWED_IMAGE_DIRS:
        base = os.path.realpath(folder)
        if os.path.commonpath([resolved, base]) == base:
            return True
    return False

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
        return redirect(url_for('profile_page'))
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
            return redirect(url_for('profile_page'))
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

    # Check if the user has any encoded data across their fingerprints
    has_encoded = (
        db.session.query(EncodedData.id)
        .join(FingerprintRecord, EncodedData.fingerprint_id == FingerprintRecord.fingerprint_id)
        .filter(FingerprintRecord.user_id == user.id)
        .first()
    )
    if not has_encoded:
        flash('There is nothing to decode yet. Please encode data first.', 'info')
        return redirect(url_for('profile_page'))

    fingerprints = FingerprintRecord.query.filter_by(user_id=user.id).all()
    return render_template('decode.html', user=user, fingerprints=fingerprints)

@app.route('/profile')
def profile_page():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    user = User.query.get(session['user_id'])

    if user is None:
        session.pop('user_id',None)
        return redirect(url_for('login'))
        
    fingerprints = FingerprintRecord.query.filter_by(user_id=user.id).all()
    # Explicit join on fingerprint_id and filter to this user's fingerprints
    encoded_data = (
        EncodedData.query
        .join(FingerprintRecord, EncodedData.fingerprint_id == FingerprintRecord.fingerprint_id)
        .filter(FingerprintRecord.user_id == user.id)
        .all()
    )
    
    # Calculate statistics
    total_fingerprints = len(fingerprints)
    total_encoded_data = len(encoded_data)
    fingerprints_with_data = len([fp for fp in fingerprints if fp.has_embedded_data])
    
    data_utilization = (fingerprints_with_data / total_fingerprints * 100) if total_fingerprints > 0 else 0
    
    # Calculate recent activity (last 7 days)
    from datetime import datetime, timedelta
    week_ago = datetime.utcnow() - timedelta(days=7)
    recent_activity = len([fp for fp in fingerprints if fp.last_accessed and fp.last_accessed >= week_ago])
    
    # Calculate security level based on usage patterns
    if total_fingerprints >= 5 and data_utilization >= 80:
        security_level = "High"
    elif total_fingerprints >= 3 and data_utilization >= 50:
        security_level = "Medium"
    else:
        security_level = "Low"
    
    stats = {
        'total_fingerprints': total_fingerprints,
        'total_encoded_data': total_encoded_data,
        'fingerprints_with_data': fingerprints_with_data,
        'data_utilization': data_utilization,
        'recent_activity': recent_activity,
        'security_level': security_level
    }
    
    return render_template('profile.html', user=user, fingerprints=fingerprints, 
                         encoded_data=encoded_data, stats=stats)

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
    
    if not is_safe_image_path(image_path) or not os.path.exists(image_path):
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
    if not is_safe_image_path(image_path):
        return jsonify({'error': 'Invalid image path'}), 400
    # Only allow encoding into a fingerprint owned by the logged-in user
    if not FingerprintRecord.query.filter_by(fingerprint_id=fingerprint_id, user_id=session['user_id']).first():
        return jsonify({'error': 'Fingerprint not found'}), 404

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
            # Never store the plaintext secret server-side - it lives only (encrypted)
            # inside the fingerprint image. Keep just non-sensitive metadata here.
            encoded_data=json.dumps({'length': len(secret_data), 'timestamp': datetime.utcnow().isoformat()})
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

        # Constant-time comparison avoids leaking the key through response timing
        if not provided_secret_key or not hmac.compare_digest(str(provided_secret_key), expected_secret_key):
            return jsonify({'error': 'Invalid or missing secret key.'}), 403

        # Resolve paths if not provided
        resolved_embedded_path = embedded_image_path or f"output/embedded_data_{fingerprint_id}.png"
        # Fallback to generic path if id-specific file not found
        if not os.path.exists(resolved_embedded_path):
            generic_path = "output/embedded_data.png"
            if os.path.exists(generic_path):
                resolved_embedded_path = generic_path
        resolved_verify_path = verify_image_path or fingerprint_record.image_path
        if not is_safe_image_path(resolved_embedded_path) or not is_safe_image_path(resolved_verify_path):
            return jsonify({'error': 'Invalid image path'}), 400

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
    if not is_safe_image_path(image_path):
        return jsonify({'error': 'Invalid image path'}), 400
    
    try:
        is_verified, metadata = biometric_system.verify_fingerprint(image_path, fingerprint_id)
        
        return jsonify({
            'success': True,
            'verified': is_verified,
            'has_embedded_data': metadata.get('has_embedded_data', False) if metadata else False
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/find_fingerprint_by_similarity', methods=['POST'])
def api_find_fingerprint_by_similarity():
    """API endpoint to find fingerprint by similarity (for real-time sensor use)"""
    if 'user_id' not in session:
        return jsonify({'error': 'Not authenticated'}), 401
    
    data = request.get_json()
    image_path = data.get('image_path')
    similarity_threshold = data.get('similarity_threshold', 0.7)
    
    if not image_path:
        return jsonify({'error': 'Missing image_path'}), 400
    if not is_safe_image_path(image_path):
        return jsonify({'error': 'Invalid image path'}), 400
    
    try:
        # Process the image to extract minutiae
        image = cv2.imread(image_path)
        if image is None:
            return jsonify({'error': 'Could not load image'}), 400
        
        minutiae = biometric_system.fingerprint_processor.detect_minutiae_points(image)
        feature_vector = biometric_system.create_feature_vector(minutiae)
        
        # Find matching fingerprint by similarity
        match, similarity = biometric_system.blockchain.find_fingerprint_by_similarity(
            feature_vector, similarity_threshold
        )
        
        if match:
            return jsonify({
                'success': True,
                'found': True,
                'fingerprint_id': match['fingerprint_id'],
                'similarity': similarity,
                'has_embedded_data': match.get('encrypted_data') is not None
            })
        else:
            return jsonify({
                'success': True,
                'found': False,
                'message': 'No matching fingerprint found'
            })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/delete_encoded', methods=['POST'])
def api_delete_encoded():
    """Delete an encoded data record (only if it belongs to the logged-in user)."""
    if 'user_id' not in session:
        return jsonify({'error': 'Not authenticated'}), 401
    data = request.get_json() or {}
    encoded_id = data.get('id')
    if not encoded_id:
        return jsonify({'error': 'Missing id'}), 400

    # Ensure the encoded record belongs to the current user via join
    record = (
        EncodedData.query
        .join(FingerprintRecord, EncodedData.fingerprint_id == FingerprintRecord.fingerprint_id)
        .filter(EncodedData.id == encoded_id, FingerprintRecord.user_id == session['user_id'])
        .first()
    )
    if not record:
        return jsonify({'error': 'Record not found'}), 404

    db.session.delete(record)
    db.session.commit()
    return jsonify({'success': True})

@app.route('/api/delete_fingerprint', methods=['POST'])
def api_delete_fingerprint():
    """Delete a fingerprint record and its encoded data (only if it belongs to the logged-in user)."""
    if 'user_id' not in session:
        return jsonify({'error': 'Not authenticated'}), 401
    data = request.get_json() or {}
    fingerprint_id = data.get('fingerprint_id')
    if not fingerprint_id:
        return jsonify({'error': 'Missing fingerprint_id'}), 400

    fp = FingerprintRecord.query.filter_by(fingerprint_id=fingerprint_id, user_id=session['user_id']).first()
    if not fp:
        return jsonify({'error': 'Fingerprint not found'}), 404

    # Delete all encoded data tied to this fingerprint
    EncodedData.query.filter_by(fingerprint_id=fingerprint_id).delete()
    # Delete the fingerprint record
    db.session.delete(fp)
    db.session.commit()
    return jsonify({'success': True})

if __name__ == '__main__':
    # Debug mode exposes an interactive console - only enable it explicitly, and bind
    # to localhost unless told otherwise.
    debug = os.environ.get('FLASK_DEBUG', '0') == '1'
    host = os.environ.get('BIOCHAIN_HOST', '127.0.0.1')
    app.run(debug=debug, host=host, port=int(os.environ.get('PORT', 5000)))
