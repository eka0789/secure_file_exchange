from flask import Flask, render_template, request, redirect, url_for, flash, send_file, jsonify
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from werkzeug.utils import secure_filename
from config import Config
from models import db, User, EncryptedFile, EncryptedContent
from utils.encryption import encrypt_aes, encrypt_des, encrypt_rc4, decrypt_aes, decrypt_des, decrypt_rc4
from utils.excel_parser import extract_excel_data, encrypt_excel_content
import os
from io import BytesIO

app = Flask(__name__)
app.config.from_object(Config)
db.init_app(app)

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# Pastikan folder upload ada
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# === ROUTES ===

@app.route('/')
def index():
    return redirect(url_for('login'))

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        if User.query.filter_by(username=username).first():
            flash('Username sudah digunakan')
            return redirect(url_for('register'))
        user = User(username=username)
        user.set_password(password)
        db.session.add(user)
        db.session.commit()
        flash('Registrasi berhasil! Silakan login.')
        return redirect(url_for('login'))
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        user = User.query.filter_by(username=username).first()
        if user and user.check_password(password):
            login_user(user)
            return redirect(url_for('dashboard'))
        flash('Login gagal. Periksa username dan password.')
    return render_template('login.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('login'))

@app.route('/dashboard')
@login_required
def dashboard():
    files = EncryptedFile.query.filter_by(user_id=current_user.id).all()
    return render_template('dashboard.html', files=files)

@app.route('/upload', methods=['POST'])
@login_required
def upload():
    if 'file' not in request.files:
        return jsonify({'error': 'No file uploaded'}), 400
    file = request.files['file']
    algorithm = request.form.get('algorithm', 'AES')
    if file.filename == '':
        return jsonify({'error': 'No selected file'}), 400

    if algorithm not in ['AES', 'DES', 'RC4']:
        return jsonify({'error': 'Invalid algorithm'}), 400

    filename = secure_filename(file.filename)
    file_stream = BytesIO(file.read())
    file_bytes = file_stream.getvalue()
    file_type = 'excel' if filename.endswith(('.xlsx', '.xls')) else 'image'

    # Enkripsi file
    if algorithm == 'AES':
        result = encrypt_aes(file_bytes)
    elif algorithm == 'DES':
        result = encrypt_des(file_bytes)
    else:
        result = encrypt_rc4(file_bytes)

    # Simpan file terenkripsi
    encrypted_path = os.path.join(app.config['UPLOAD_FOLDER'], f"{current_user.id}_{filename}. in result['size']}.enc")
    with open(encrypted_path, 'wb') as f:
        f.write(result['ciphertext'])

    # Simpan metadata
    enc_file = EncryptedFile(
        filename=encrypted_path,
        original_name=filename,
        file_type=file_type,
        algorithm=algorithm,
        encrypt_time=result['time'],
        ciphertext_size=result['size'],
        user_id=current_user.id
    )
    db.session.add(enc_file)
    db.session.flush()

    # Jika Excel, enkripsi konten
    if file_type == 'excel':
        file_stream.seek(0)
        excel_data = extract_excel_data(file_stream)
        content_result = encrypt_excel_content(excel_data, algorithm)
        enc_content = EncryptedContent(
            file_id=enc_file.id,
            encrypted_data=content_result['ciphertext'],
            algorithm=algorithm
        )
        db.session.add(enc_content)

    db.session.commit()
    return jsonify({'success': True})

@app.route('/performance')
@login_required
def performance():
    files = EncryptedFile.query.filter_by(user_id=current_user.id).all()
    stats = {
        'AES': {'encrypt': [], 'decrypt': [], 'size': []},
        'DES': {'encrypt': [], 'decrypt': [], 'size': []},
        'RC4': {'encrypt': [], 'decrypt': [], 'size': []}
    }

    for f in files:
        algo = f.algorithm
        stats[algo]['encrypt'].append(f.encrypt_time * 1000)  # ms
        stats[algo]['size'].append(f.ciphertext_size / 1024)  # KB

        # Dekripsi untuk ukur waktu
        with open(f.filename, 'rb') as ef:
            ct = ef.read()
        key = get_random_bytes(32 if algo == 'AES' else 8 if algo == 'DES' else 16)
        if algo == 'AES':
            dec = decrypt_aes(ct, key)
        elif algo == 'DES':
            dec = decrypt_des(ct, key)
        else:
            dec = decrypt_rc4(ct, key)
        stats[algo]['decrypt'].append(dec['time'] * 1000)

    return render_template('performance.html', stats=stats, files=files)
    

# === INISIALISASI DB ===
with app.app_context():
    db.create_all()

if __name__ == '__main__':
    app.run(debug=True)