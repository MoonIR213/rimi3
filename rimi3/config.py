import os

BASE_DIR = os.path.abspath(os.path.dirname(__file__))

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'mprimi-dz-secret-key-2026-v2'
    
    # Domain & Environment Settings
    # يمكن تحديد الدومين يدوياً في متغيرات البيئة (مثلاً: https://mprimi.dz أو https://staging.mprimi.com)
    # وفي حال عدم تحديده، سيتم استخراجه ديناميكياً من الطلب
    APP_DOMAIN = os.environ.get('APP_DOMAIN', None)
    
    # Paths
    DATA_DIR = os.path.join(BASE_DIR, 'data')
    LOGS_DIR = os.path.join(BASE_DIR, 'logs')
    UPLOADS_DIR = os.path.join(BASE_DIR, 'uploads')
    PENDING_DIR = os.path.join(UPLOADS_DIR, 'pending')
    PROCESSED_DIR = os.path.join(UPLOADS_DIR, 'processed')
    STATIC_DIR = os.path.join(BASE_DIR, 'static')
    QRCODES_DIR = os.path.join(STATIC_DIR, 'qrcodes')
    
    DATABASE = os.environ.get('DATABASE_URL') or os.path.join(DATA_DIR, 'mprimi.db')
    LOG_FILE = os.path.join(LOGS_DIR, 'mprimi.log')
    
    # File Uploads
    MAX_CONTENT_LENGTH = 50 * 1024 * 1024  # 50 MB
    ALLOWED_EXTENSIONS = {'pdf'}

    @classmethod
    def init_app(cls, app):
        # Create required directories automatically
        for path in [cls.DATA_DIR, cls.LOGS_DIR, cls.PENDING_DIR, cls.PROCESSED_DIR, cls.QRCODES_DIR]:
            os.makedirs(path, exist_ok=True)