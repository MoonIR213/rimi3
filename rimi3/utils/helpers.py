import os
import uuid
from flask import request, current_app
from werkzeug.utils import secure_filename
from config import Config

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in Config.ALLOWED_EXTENSIONS

def generate_safe_filename(original_filename):
    ext = original_filename.rsplit('.', 1)[1].lower() if '.' in original_filename else 'pdf'
    safe_name = secure_filename(original_filename.rsplit('.', 1)[0])
    unique_id = uuid.uuid4().hex[:8]
    return f"{unique_id}_{safe_name}.{ext}"

def get_base_url():
    """
    جلب النطاق الأساسي للتطبيق ديناميكياً لجميع البيئات:
    - إذا كان APP_DOMAIN معرفاً في البيئة يتم استخدامه.
    - خلاف ذلك يقرأ النطاق من الهيدر الأصلي للطلب (يدعم HTTP و HTTPS و Ngrok و Nginx).
    """
    configured_domain = current_app.config.get('APP_DOMAIN')
    if configured_domain:
        return configured_domain.rstrip('/')
    
    # اكتشاف البروتوكول الصحيح (http / https)
    scheme = request.headers.get('X-Forwarded-Proto', request.scheme)
    # اكتشاف المضيف الصحيح (يدعم الدومينات الرسمية والـ IP المحلي)
    host = request.headers.get('X-Forwarded-Host', request.host)
    
    return f"{scheme}://{host}"