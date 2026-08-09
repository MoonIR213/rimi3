import sqlite3
from werkzeug.security import generate_password_hash

# الاتصال بقاعدة البيانات مباشرة
conn = sqlite3.connect('mprimi.db')
cursor = conn.cursor()

# 1. إنشاء جدول المستخدمين إذا لم يكن موجوداً
cursor.execute('''
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT NOT NULL,
    email TEXT UNIQUE NOT NULL,
    password TEXT NOT NULL,
    role TEXT NOT NULL DEFAULT 'customer',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)
''')

# 2. بيانات حساب الإدارة
admin_email = "admin@mprimi.com"
admin_password = generate_password_hash("admin123")
admin_username = "admin"

# 3. إدراج أو تحديث حساب الأدمن
try:
    cursor.execute(
        "INSERT INTO users (username, email, password, role) VALUES (?, ?, ?, 'admin')",
        (admin_username, admin_email, admin_password)
    )
    conn.commit()
    print("✅ تم إنشاء جدول المستخدمين وحساب الإدارة بنجاح!")
except sqlite3.IntegrityError:
    cursor.execute("UPDATE users SET role = 'admin', password = ? WHERE email = ?", (admin_password, admin_email))
    conn.commit()
    print(f"✅ تم تحديث حساب الإدارة ({admin_email}) وتعيين الصلاحيات بنجاح!")

conn.close()
