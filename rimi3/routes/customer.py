import os
from flask import Blueprint, render_template, request, redirect, url_for, flash, session, current_app
from utils.db import get_db_connection
from utils.helpers import allowed_file, generate_safe_filename
from services.pdf_service import count_pdf_pages
from services.order_service import calculate_total_price, create_order

customer_bp = Blueprint('customer', __name__)

@customer_bp.route('/')
def index():
    return redirect(url_for('customer.print_flow'))

@customer_bp.route('/scan/<int:printer_id>')
def scan(printer_id):
    conn = get_db_connection()
    printer = conn.execute('SELECT * FROM printers WHERE id = ?', (printer_id,)).fetchone()
    if not printer:
        flash('الطابعة غير موجودة أو معطلة.', 'danger')
        return redirect(url_for('customer.print_flow'))
        
    session['selected_printer_id'] = printer_id
    flash(f"تم ربطك بالطابعة: {printer['name']}", 'success')
    return redirect(url_for('customer.print_flow'))

@customer_bp.route('/print-flow', methods=['GET', 'POST'])
def print_flow():
    printer_id = session.get('selected_printer_id')
    conn = get_db_connection()
    
    printers = conn.execute('SELECT * FROM printers WHERE status = "active"').fetchall()
    selected_printer = None
    if printer_id:
        selected_printer = conn.execute('SELECT * FROM printers WHERE id = ?', (printer_id,)).fetchone()
        
    if request.method == 'POST':
        p_id = request.form.get('printer_id') or printer_id
        print_type = request.form.get('print_type', 'bw')
        file = request.files.get('pdf_file')
        
        if not p_id:
            flash('يرجى اختيار الطابعة أو مسح كود QR.', 'warning')
            return redirect(url_for('customer.print_flow'))
            
        printer = conn.execute('SELECT * FROM printers WHERE id = ?', (p_id,)).fetchone()
        if not printer:
            flash('الطابعة غير صالحة.', 'danger')
            return redirect(url_for('customer.print_flow'))

        if not file or file.filename == '':
            flash('يرجى اختيار ملف PDF للرفع.', 'danger')
            return redirect(url_for('customer.print_flow'))
            
        if not allowed_file(file.filename):
            flash('عذراً، يسمح فقط برفع ملفات PDF.', 'danger')
            return redirect(url_for('customer.print_flow'))

        # Save temporarily
        safe_filename = generate_safe_filename(file.filename)
        temp_path = os.path.join(current_app.config['PENDING_DIR'], f"temp_{safe_filename}")
        file.save(temp_path)

        # Process PDF
        page_count = count_pdf_pages(temp_path)
        if page_count == 0:
            os.remove(temp_path)
            flash('الملف تالف أو غير قابل للقراءة.', 'danger')
            return redirect(url_for('customer.print_flow'))

        price_per_page = printer['price_color'] if print_type == 'color' else printer['price_bw']
        total_price = calculate_total_price(page_count, price_per_page)
        
        user_id = session.get('user_id')
        order_id = create_order(
            customer_id=user_id,
            printer_id=printer['id'],
            temp_file_path=temp_path,
            filename=safe_filename,
            original_filename=file.filename,
            page_count=page_count,
            print_type=print_type,
            total_price=total_price
        )
        
        return render_template('customer/order_success.html', order_id=order_id, total_price=total_price, page_count=page_count)

    return render_template('customer/print_flow.html', printers=printers, selected_printer=selected_printer)