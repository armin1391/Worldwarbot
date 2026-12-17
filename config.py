# ==============================
# World War Bot - Configuration
# ==============================

import os

# توکن ربات بله را فقط در نسخه گوشی خودت در این قسمت قرار بده.
# توکن واقعی را در GitHub منتشر نکن.
BOT_TOKEN = "PASTE_YOUR_BALE_BOT_TOKEN_HERE"

# آیدی عددی ادمین‌ها
ADMINS = [
    595450272,
]

# آدرس API بله
API_URL = f"https://tapi.bale.ai/bot{BOT_TOKEN}"

# تنظیمات عمومی
BOT_NAME = "World War"

# ==============================
# تنظیمات دیتابیس
# ==============================
# مسیر پیش‌فرض دیتابیس کنار فایل‌های پروژه است.
# در صورت نیاز می‌توان با DATABASE_PATH مسیر دیگری تعیین کرد.
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATABASE_NAME = os.path.abspath(
    os.environ.get(
        "DATABASE_PATH",
        os.path.join(BASE_DIR, "world_war.db")
    )
)

# ==============================
# تنظیمات صدور بیانیه
# ==============================

# یوزرنیم کانال انتشار بیانیه
STATEMENT_CHANNEL_ID = "@jang_jahani_b"

# یوزرنیم گروه انتشار بیانیه
STATEMENT_GROUP_ID = "@jang_jahani_bb"

# تایید خودکار بیانیه‌ها
# True  = مستقیم منتشر شود
# False = برای تایید ادمین ارسال شود
AUTO_APPROVE_STATEMENTS = True

# ==============================
# تنظیمات جوین اجباری
# ==============================

REQUIRED_CHANNEL = "@jang_jahani_b"
REQUIRED_GROUP = "@jang_jahani_bb"
