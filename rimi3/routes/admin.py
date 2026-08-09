from flask import Blueprint, render_template, redirect, url_for, flash, session
from utils.db import get_db_connection

admin_bp = Blueprint('admin', __name__, url_prefix='/admin')

def admin_required(f):
    def decorated_function(*args, **kwargs):
        if session.get('role') != 'admin':
            flash('صفحة خاصة بالإدارة فقط.', 'danger')
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    decorated_function.__name__ = f.__name__
    return decorated_function

@admin_bp.route('/dashboard')
@admin_required
def dashboard():
    conn = get_db_connection()
    users_count = conn.execute('SELECT COUNT(*) FROM users').fetchone()[0]
    printers_count = conn.execute('SELECT COUNT(*) FROM printers').fetchone()[0]
    orders_count = conn.execute('SELECT COUNT(*) FROM orders').fetchone()[0]
    total_revenue = conn.execute("SELECT SUM(total_price) FROM orders WHERE status = 'completed'").fetchone()[0] or 0.0
    
    users = conn.execute('SELECT id, username, email, role, created_at FROM users ORDER BY created_at DESC LIMIT 10').fetchall()
    
    return render_template('admin/dashboard.html', 
                           users_count=users_count, 
                           printers_count=printers_count, 
                           orders_count=orders_count, 
                           total_revenue=total_revenue,
                           users=users)