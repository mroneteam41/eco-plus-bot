from dotenv import load_dotenv
load_dotenv()
import logging
import sqlite3
import os
from datetime import datetime
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup, WebAppInfo
from telegram.ext import (
    Application,
    CommandHandler,
    CallbackQueryHandler,
    ContextTypes,
    MessageHandler,
    filters,
)

# ---------------------------------------------------------
# 1. LOGGING SETUP
# ---------------------------------------------------------
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# ---------------------------------------------------------
# 2. CONFIGURATION & DATABASE
# ---------------------------------------------------------
# BOT TOKEN & ADMIN ID
BOT_TOKEN = os.getenv("BOT_TOKEN", "YOUR_BOT_TOKEN_HERE")
ADMIN_ID = int(os.getenv("ADMIN_ID", "123456789"))  # Aapka Telegram ID

DB_FILE = "bot_data.db"

def init_db():
    """Database tables create karne ke liye function"""
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY,
            username TEXT,
            first_name TEXT,
            joined_at TEXT
        )
    """)
    conn.commit()
    conn.close()

def add_user(user_id: int, username: str, first_name: str):
    """Naye user ko database me register karna"""
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    joined_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    cursor.execute("""
        INSERT OR IGNORE INTO users (user_id, username, first_name, joined_at)
        VALUES (?, ?, ?, ?)
    """, (user_id, username, first_name, joined_at))
    conn.commit()
    conn.close()

def get_stats():
    """Total users count lene ke liye"""
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM users")
    count = cursor.fetchone()[0]
    conn.close()
    return count

def get_all_users():
    """Broadcast ke liye sare user IDs retrieve karna"""
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("SELECT user_id FROM users")
    users = cursor.fetchall()
    conn.close()
    return [u[0] for u in users]

# ---------------------------------------------------------
# 3. UI MENUS (MOBILE APP STYLE NAVIGATION)
# ---------------------------------------------------------
def get_main_menu():
    msg = (
        "✨ **Welcome to eCo+** ✨\n"
        "> *Your Centralized Gateway to Essential Web Services*\n\n"
        "⚡ `Fast`  •  🎯 `Simple`  •  🛡️ `Secure`"
    )
    keyboard = [
        [
            InlineKeyboardButton("📱 Social", callback_data="cat_social"),
            InlineKeyboardButton("💬 Messaging", callback_data="cat_messaging"),
        ],
        [
            InlineKeyboardButton("🌐 Google", callback_data="cat_google"),
            InlineKeyboardButton("🤖 AI Tools", callback_data="cat_ai"),
        ],
        [
            InlineKeyboardButton("🔐 Security", callback_data="cat_security"),
        ],
    ]
    return msg, InlineKeyboardMarkup(keyboard)

def get_social_menu():
    msg = "📱 **Social Platforms**\nSelect a service to launch:"
    keyboard = [
        [
            InlineKeyboardButton("Facebook", web_app=WebAppInfo(url="https://m.facebook.com/")),
            InlineKeyboardButton("Instagram", web_app=WebAppInfo(url="https://www.instagram.com/")),
        ],
        [
            InlineKeyboardButton("TikTok", web_app=WebAppInfo(url="https://www.tiktok.com/")),
            InlineKeyboardButton("YouTube", web_app=WebAppInfo(url="https://m.youtube.com/")),
        ],
        [InlineKeyboardButton("Pinterest", web_app=WebAppInfo(url="https://www.pinterest.com/"))],
        [InlineKeyboardButton("⬅️ Back to Home", callback_data="menu_home")],
    ]
    return msg, InlineKeyboardMarkup(keyboard)

def get_messaging_menu():
    msg = "💬 **Messaging Services**\nSelect a service to launch:"
    keyboard = [
        [
            InlineKeyboardButton("Telegram Web", web_app=WebAppInfo(url="https://web.telegram.org/k/")),
            InlineKeyboardButton("WhatsApp Web", web_app=WebAppInfo(url="https://web.whatsapp.com/")),
        ],
        [InlineKeyboardButton("⬅️ Back to Home", callback_data="menu_home")],
    ]
    return msg, InlineKeyboardMarkup(keyboard)

def get_google_menu():
    msg = "🌐 **Google Services**\nSelect a service to launch:"
    keyboard = [
        [
            InlineKeyboardButton("Google Images", web_app=WebAppInfo(url="https://images.google.com/")),
            InlineKeyboardButton("Gmail", web_app=WebAppInfo(url="https://mail.google.com/")),
        ],
        [
            InlineKeyboardButton("Google Docs", web_app=WebAppInfo(url="https://docs.google.com/")),
            InlineKeyboardButton("Translate", web_app=WebAppInfo(url="https://translate.google.com/")),
        ],
        [InlineKeyboardButton("⬅️ Back to Home", callback_data="menu_home")],
    ]
    return msg, InlineKeyboardMarkup(keyboard)

def get_ai_menu():
    msg = "🤖 **AI Tools**\nSelect a service to launch:"
    keyboard = [
        [
            InlineKeyboardButton("ChatGPT", web_app=WebAppInfo(url="https://chatgpt.com/")),
            InlineKeyboardButton("Grok", web_app=WebAppInfo(url="https://grok.com/")),
        ],
        [InlineKeyboardButton("DeepSeek", web_app=WebAppInfo(url="https://chat.deepseek.com/"))],
        [InlineKeyboardButton("⬅️ Back to Home", callback_data="menu_home")],
    ]
    return msg, InlineKeyboardMarkup(keyboard)

def get_security_menu():
    msg = "🔐 **Security Tools**\nSelect a service to launch:"
    keyboard = [
        [
            InlineKeyboardButton("🔑 2FA Secret", web_app=WebAppInfo(url="https://2fa-auth.com/")),
            InlineKeyboardButton("🛡️ MTProto Proxy", web_app=WebAppInfo(url="https://mtpro.xyz/mtproto")),
        ],
        [
            InlineKeyboardButton("🎲 Password Gen", web_app=WebAppInfo(url="https://passwordsgenerator.net/")),
            InlineKeyboardButton("🕵️ HaveIBeenPwned", web_app=WebAppInfo(url="https://haveibeenpwned.com/")),
        ],
        [InlineKeyboardButton("⬅️ Back to Home", callback_data="menu_home")],
    ]
    return msg, InlineKeyboardMarkup(keyboard)

# ---------------------------------------------------------
# 4. COMMAND HANDLERS
# ---------------------------------------------------------
async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    add_user(user.id, user.username or "", user.first_name or "")
    
    msg, reply_markup = get_main_menu()
    await update.message.reply_text(msg, parse_mode="Markdown", reply_markup=reply_markup)

async def admin_stats(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Admin commands to view stats"""
    user_id = update.effective_user.id
    if user_id != ADMIN_ID:
        return
    
    total = get_stats()
    await update.message.reply_text(f"📊 **Bot Statistics**\n\nTotal Registered Users: `{total}`", parse_mode="Markdown")

async def admin_broadcast(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Admin command to broadcast message: /broadcast Hello Users"""
    user_id = update.effective_user.id
    if user_id != ADMIN_ID:
        return

    if not context.args:
        await update.message.reply_text("❌ Usage: `/broadcast <your message>`", parse_mode="Markdown")
        return

    message_text = " ".join(context.args)
    users = get_all_users()
    sent_count = 0
    fail_count = 0

    await update.message.reply_text(f"⏳ Broadcasting message to {len(users)} users...")

    for uid in users:
        try:
            await context.bot.send_message(chat_id=uid, text=message_text, parse_mode="Markdown")
            sent_count += 1
        except Exception:
            fail_count += 1

    await update.message.reply_text(
        f"✅ **Broadcast Completed!**\n\nSuccessful: `{sent_count}`\nFailed: `{fail_count}`",
        parse_mode="Markdown"
    )

# ---------------------------------------------------------
# 5. INLINE BUTTON ROUTER (SAME MESSAGE EDIT)
# ---------------------------------------------------------
async def menu_callback_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    data = query.data

    if data == "menu_home":
        msg, reply_markup = get_main_menu()
    elif data == "cat_social":
        msg, reply_markup = get_social_menu()
    elif data == "cat_messaging":
        msg, reply_markup = get_messaging_menu()
    elif data == "cat_google":
        msg, reply_markup = get_google_menu()
    elif data == "cat_ai":
        msg, reply_markup = get_ai_menu()
    elif data == "cat_security":
        msg, reply_markup = get_security_menu()
    else:
        return

    # Update current message content and keyboard
    try:
        await query.edit_message_text(text=msg, parse_mode="Markdown", reply_markup=reply_markup)
    except Exception as e:
        logger.error(f"Error editing message: {e}")

# ---------------------------------------------------------
# 6. APPLICATION INITIALIZATION
# ---------------------------------------------------------
def main():
    # Database initialize karein
    init_db()

    # Application build
    app = Application.builder().token(BOT_TOKEN).build()

    # Handlers register karein
    app.add_handler(CommandHandler("start", start_command))
    app.add_handler(CommandHandler("stats", admin_stats))
    app.add_handler(CommandHandler("broadcast", admin_broadcast))
    app.add_handler(CallbackQueryHandler(menu_callback_handler))

    logger.info("Bot is starting...")
    app.run_polling()

if __name__ == "__main__":
    main()