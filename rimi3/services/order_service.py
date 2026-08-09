import os
import shutil
from config import Config
from utils.db import get_db_connection

def calculate_total_price(page_count, price_per_page):
    return round(float(page_count) * float(price_per_page), 2)

def create_order(customer_id, printer_id, temp_file_path, filename, original_filename, page_count, print_type, total_price):
    target_path = os.path.join(Config.PENDING_DIR, filename)
    shutil.move(temp_file_path, target_path)
    
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO orders (customer_id, printer_id, filename, original_filename, page_count, print_type, total_price, status)
        VALUES (?, ?, ?, ?, ?, ?, ?, 'pending_cash')
    ''', (customer_id, printer_id, filename, original_filename, page_count, print_type, total_price))
    conn.commit()
    return cursor.lastrowid

def update_order_status(order_id, new_status):
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute("SELECT filename, status FROM orders WHERE id = ?", (order_id,))
    order = cursor.fetchone()
    if not order:
        return False
        
    filename = order['filename']
    pending_path = os.path.join(Config.PENDING_DIR, filename)
    processed_path = os.path.join(Config.PROCESSED_DIR, filename)
    
    if new_status in ['completed', 'cancelled', 'paid']:
        if os.path.exists(pending_path):
            shutil.move(pending_path, processed_path)
            
    cursor.execute("UPDATE orders SET status = ? WHERE id = ?", (new_status, order_id))
    conn.commit()
    return True