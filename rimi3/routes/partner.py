import os
from flask import Blueprint, render_template, request, redirect, url_for, flash, session, jsonify, send_from_directory, current_app
from utils.db import get_db_connection
from utils.helpers import get_base_url
from services.qr_service import generate_printer_qr
from services.order_service import update_order_status

# إنشاء الـ Blueprint باسم 'partner'
partner_bp = Blueprint('partner', __name__, url_prefix='/partner')

def partner_required(f):
    def decorated_function(*args, **kwargs):
        if session.get('role') not in ['partner', 'admin']:
            flash('غير مصرح لك بالوصول لصفحة الشركاء.', 'danger')
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    decorated_function.__name__ = f.__name__
    return decorated_function

@partner_bp.route('/dashboard')
@partner_required
def dashboard():
    conn = get_db_connection()
    user_id = session.get('user_id')
    
    printers = conn.execute('SELECT * FROM printers WHERE partner_id = ?', (user_id,)).fetchall()
    printer_ids = [p['id'] for p in printers]
    
    orders = []
    if printer_ids:
        placeholders = ','.join('?' for _ in printer_ids)
        orders = conn.execute(f'''
            SELECT orders.*, printers.name as printer_name 
            FROM orders 
            JOIN printers ON orders.printer_id = printers.id 
            WHERE orders.printer_id IN ({placeholders}) 
            ORDER BY orders.created_at DESC
        ''', printer_ids).fetchall()
        
    return render_template('partner/dashboard.html', printers=printers, orders=orders)

@partner_bp.route('/add-printer', methods=['POST'])
@partner_required
def add_printer():
    name = request.form.get('name')
    price_bw = request.form.get('price_bw', 10.0)
    price_color = request.form.get('price_color', 30.0)
    user_id = session['user_id']
    
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        'INSERT INTO printers (partner_id, name, price_bw, price_color) VALUES (?, ?, ?, ?)',
        (user_id, name, float(price_bw), float(price_color))
    )
    printer_id = cursor.lastrowid
    conn.commit()
    
    base_url = get_base_url()
    generate_printer_qr(printer_id, base_url)
    
    flash('تم إضافة الطابعة وتوليد رمز QR بنجاح!', 'success')
    return redirect(url_for('partner.dashboard'))

@partner_bp.route('/orders-api')
@partner_required
def orders_api():
    conn = get_db_connection()
    user_id = session.get('user_id')
    
    printers = conn.execute('SELECT id FROM printers WHERE partner_id = ?', (user_id,)).fetchall()
    printer_ids = [p['id'] for p in printers]
    
    if not printer_ids:
        return jsonify([])
        
    placeholders = ','.join('?' for _ in printer_ids)
    orders = conn.execute(f'''
        SELECT orders.id, orders.original_filename, orders.page_count, orders.print_type, 
               orders.total_price, orders.status, orders.created_at, printers.name as printer_name 
        FROM orders 
        JOIN printers ON orders.printer_id = printers.id 
        WHERE orders.printer_id IN ({placeholders}) 
        ORDER BY orders.created_at DESC
    ''', printer_ids).fetchall()
    
    return jsonify([dict(row) for row in orders])

@partner_bp.route('/process-order/<int:order_id>/<action>')
@partner_required
def process_order(order_id, action):
    conn = get_db_connection()
    order = conn.execute('SELECT * FROM orders WHERE id = ?', (order_id,)).fetchone()
    
    if not order:
        flash('الطلب غير موجود.', 'danger')
        return redirect(url_for('partner.dashboard'))
        
    if action == 'complete':
        update_order_status(order_id, 'completed')
        flash('تمت العملية وسداد المبلغ بنجاح.', 'success')
        return redirect(url_for('partner.download_file', filename=order['filename']))
    elif action == 'cancel':
        update_order_status(order_id, 'cancelled')
        flash('تم إلغاء الطلب.', 'info')
        
    return redirect(url_for('partner.dashboard'))

@partner_bp.route('/file/<filename>')
@partner_required
def download_file(filename):
    processed_path = os.path.join(current_app.config['PROCESSED_DIR'], filename)
    folder = current_app.config['PROCESSED_DIR'] if os.path.exists(processed_path) else current_app.config['PENDING_DIR']
    return send_from_directory(folder, filename)