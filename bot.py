# --- প্রয়োজনীয় লাইব্রেরি ---
from flask import Flask
from threading import Thread
import logging

from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, MessageHandler, filters, ContextTypes

# --- লগিং সেটআপ ---
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)

# --- আপনার দেওয়া তথ্য ---
BOT_TOKEN = "8465301969:AAEbRo0YQmjyiuqWNtdbq7tWgtoj-WSRAqc"
CHANNEL_1_ID = -1002997475093
CHANNEL_1_LINK = "https://t.me/bot4564894854"
CHANNEL_2_ID = -1003012501049
CHANNEL_2_LINK = "https://t.me/jdjsjsjsjsjsjkkjk"
ADMIN_CHANNEL_ID = -1002323042564

# --- ডাটাবেস ---
approved_users = {}

# --- ওয়েব সার্ভার (বটকে জাগিয়ে রাখার জন্য) ---
app = Flask('')

@app.route('/')
def home():
    return "Bot is alive and running!"

def run_web_server():
    app.run(host='0.0.0.0', port=8080)

def start_web_server_thread():
    server_thread = Thread(target=run_web_server)
    server_thread.start()

# --- বটের মূল ফাংশনসমূহ ---

# /start কমান্ড
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    if user_id in approved_users and approved_users[user_id] == "approved":
        await update.message.reply_text("🎉 অভিনন্দন! আপনার অ্যাকাউন্ট অনুমোদিত। আপনি এখন মিনি অ্যাপ ব্যবহার করতে পারবেন।")
        return

    keyboard = [
        [InlineKeyboardButton("🔗 Channel 1", url=CHANNEL_1_LINK)],
        [InlineKeyboardButton("🔗 Channel 2", url=CHANNEL_2_LINK)],
        [InlineKeyboardButton("✅ আমি জয়েন করেছি (Check)", callback_data="check_join")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    await update.message.reply_text(
        "👋 স্বাগতম! আমাদের মিনি অ্যাপ ব্যবহার করতে নিচের চ্যানেলগুলোতে জয়েন করুন এবং 'আমি জয়েন করেছি' বাটনে ক্লিক করুন।",
        reply_markup=reply_markup
    )

# চ্যানেল জয়েন চেক করার বাটন
async def check_join_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    user_id = query.from_user.id
    try:
        member1 = await context.bot.get_chat_member(chat_id=CHANNEL_1_ID, user_id=user_id)
        member2 = await context.bot.get_chat_member(chat_id=CHANNEL_2_ID, user_id=user_id)
        if member1.status in ['member', 'administrator', 'creator'] and member2.status in ['member', 'administrator', 'creator']:
            await query.edit_message_text(text="ধন্যবাদ! ✅\n\nএখন আপনার ইউজার আইডি (UID) পাঠান। দয়া করে শুধুমাত্র সংখ্যা ব্যবহার করুন।")
        else:
            await query.edit_message_text(text="❌ দুঃখিত, আপনাকে অবশ্যই দুটি চ্যানেলেই জয়েন করতে হবে। জয়েন করে আবার চেষ্টা করুন।")
    except Exception as e:
        logging.error(f"Error checking channel membership: {e}")
        await query.edit_message_text(text="কিছু একটা সমস্যা হয়েছে। অনুগ্রহ করে আবার চেষ্টা করুন।")

# UID গ্রহণ করার ফাংশন
async def receive_uid(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    uid_text = update.message.text

    if not uid_text.isdigit():
        await update.message.reply_text("❌ ভুল ইনপুট। দয়া করে শুধুমাত্র সংখ্যা ব্যবহার করে আপনার UID পাঠান।")
        return

    keyboard = [
        [
            InlineKeyboardButton("✅ Confirm", callback_data=f"confirm_{user.id}"),
            InlineKeyboardButton("❌ Reset", callback_data=f"reset_{user.id}")
        ]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    admin_message = (
        f"🔥 নতুন অনুমোদনের আবেদন!\n\n"
        f"👤 ব্যবহারকারী: {user.full_name}\n"
        f"🆔 টেলিগ্রাম আইডি: `{user.id}`\n"
        f"📝 পাঠানো UID: `{uid_text}`"
    )
    try:
        await context.bot.send_message(
            chat_id=ADMIN_CHANNEL_ID, 
            text=admin_message, 
            parse_mode='Markdown',
            reply_markup=reply_markup
        )
        await update.message.reply_text("✅ আপনার আবেদনটি অ্যাডমিনের কাছে পাঠানো হয়েছে। অনুমোদনের জন্য অপেক্ষা করুন।")
    except Exception as e:
        logging.error(f"Failed to send message to admin channel: {e}")
        await update.message.reply_text("দুঃখিত, অ্যাডমিনের কাছে আপনার আবেদন পাঠানো সম্ভব হয়নি।")

# অ্যাডমিন চ্যানেলের বাটন হ্যান্ডেল করার ফাংশন
async def admin_button_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    
    action, user_id_str = query.data.split('_')
    user_id = int(user_id_str)

    original_message_text = query.message.text
    
    if action == "confirm":
        approved_users[user_id] = "approved"
        await query.edit_message_text(
            text=f"{original_message_text}\n\n--- [✅ অনুমোদিত] ---",
            parse_mode='Markdown'
        )
        await context.bot.send_message(
            chat_id=user_id, 
            text="হ্যাঁ আপনি পারমিশন পেয়েছেন আপনি এবার এটি ব্যবহার করতে পারবেন"
        )
    elif action == "reset":
        if user_id in approved_users:
            del approved_users[user_id]
        await query.edit_message_text(
            text=f"{original_message_text}\n\n--- [❌ বাতিল করা হয়েছে] ---",
            parse_mode='Markdown'
        )
        await context.bot.send_message(
            chat_id=user_id,
            text="দুঃখিত, আপনার আবেদনটি বাতিল করা হয়েছে।"
        )


# --- মূল ফাংশন ---
if __name__ == '__main__':
    start_web_server_thread()
    
    application = Application.builder().token(BOT_TOKEN).build()
    
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CallbackQueryHandler(check_join_callback, pattern="^check_join$"))
    application.add_handler(CallbackQueryHandler(admin_button_callback, pattern="^(confirm_|reset_)"))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, receive_uid))
    
    print("Bot is running...")
    application.run_polling()