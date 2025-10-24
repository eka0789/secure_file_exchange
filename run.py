# run.py
import os
from app import create_app, db
from models import User, EncryptedFile, EncryptedContent

# Buat aplikasi Flask
app = create_app()

# Pastikan folder upload ada
UPLOAD_FOLDER = app.config['UPLOAD_FOLDER']
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

@app.cli.command("init-db")
def init_db():
    """Inisialisasi database dan buat tabel."""
    with app.app_context():
        db.create_all()
        print("Database berhasil dibuat!")

        # Buat user admin default (opsional)
        if not User.query.filter_by(username='admin').first():
            admin = User(username='admin')
            admin.set_password('admin123')
            db.session.add(admin)
            db.session.commit()
            print("User admin dibuat: username=admin, password=admin123")
        else:
            print("User admin sudah ada.")

@app.cli.command("reset-db")
def reset_db():
    """Hapus dan buat ulang database (untuk development)."""
    with app.app_context():
        db.drop_all()
        db.create_all()
        print("Database direset dan dibuat ulang!")

if __name__ == '__main__':
    # Jalankan server Flask
    print("Secure File Exchange System")
    print("URL: http://127.0.0.1:5000")
    print("Gunakan perintah berikut:")
    print("   flask init-db   → buat database")
    print("   flask reset-db  → reset database")
    print("   python run.py   → jalankan server")
    print("-" * 50)

    # Jalankan dengan debug mode
    app.run(
        host='127.0.0.1',
        port=5000,
        debug=True,
        use_reloader=True
    )