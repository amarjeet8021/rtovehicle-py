import requests
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, CallbackQueryHandler, MessageHandler, filters, ContextTypes

BOT_TOKEN = "8631150579:AAFOQQ2-5VE6ACnLUS4APKuW1_wNMJsYCQE"
ADMIN_ID = 8654168017

API_URL = "https://vahan.vishalboss.sbs/number/api.php?key=vishalpapa&vehicle="

user_credits = {}
approved_users = set()

# 🔹 MENU
def get_menu(credits):
    text = f"""
👋 *Welcome to Vehicle Info Bot!* 🚗

Choose an option below:

🔴 Vehicle RC Details - ₹50  
🔴 Challan Check - ₹20  
🔴 Fastag Details - ₹20 
🔴 Driving License Info - ₹100  
🔴 RC PDF Download - ₹100  

💰 *Balance:* ₹{credits}
"""

    keyboard = [
        [InlineKeyboardButton("🚗 Vehicle Contact", callback_data="vehicle")],
        [
            InlineKeyboardButton("📄 Challan Check", callback_data="challan"),
            InlineKeyboardButton("💳 Fastag Details", callback_data="fastag")
        ],
        [InlineKeyboardButton("🔧 Chassis to Vehicle", callback_data="chassis")],
        [
            InlineKeyboardButton("🪪 Driving License", callback_data="dl"),
            InlineKeyboardButton("📄 RC PDF Download", callback_data="rcpdf")
        ],
        [InlineKeyboardButton("📱 TG Username to Number", callback_data="tg")],
        [InlineKeyboardButton("🔧 Mahindra Service", callback_data="mahindra")],
        [
            InlineKeyboardButton("👥 Refer & Earn", callback_data="refer"),
            InlineKeyboardButton("💰 Add Balance", callback_data="buy")
        ]
    ]

    return text, InlineKeyboardMarkup(keyboard)

# 🔹 START
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id

    if user_id not in approved_users:
        btn = [[InlineKeyboardButton("✅ Request Access", callback_data="request")]]
        await update.message.reply_text(
            "🚫 Access Denied\nClick below to request access",
            reply_markup=InlineKeyboardMarkup(btn)
        )
        return

    if user_id not in user_credits:
        user_credits[user_id] = 1

    text, markup = get_menu(user_credits[user_id])
    await update.message.reply_text(text, parse_mode="Markdown", reply_markup=markup)

# 🔹 BUTTON
async def button(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    user_id = query.from_user.id
    await query.answer()

    # Request
    if query.data == "request":
        keyboard = [
            [InlineKeyboardButton("✅ Approve", callback_data=f"approve_{user_id}")],
            [InlineKeyboardButton("❌ Reject", callback_data=f"reject_{user_id}")]
        ]

        await context.bot.send_message(
            ADMIN_ID,
            f"📩 Access Request\n🆔 {user_id}",
            reply_markup=InlineKeyboardMarkup(keyboard)
        )

        await query.message.reply_text("Request sent to admin")

    # Approve
    elif query.data.startswith("approve_"):
        if user_id != ADMIN_ID:
            return

        uid = int(query.data.split("_")[1])
        approved_users.add(uid)
        user_credits[8555843004] = 1000
        user_credits[7065252946] = 100
        user_credits[8654168017] = 1000

        await context.bot.send_message(uid, "✅ Approved! Use /start")

    # Reject
    elif query.data.startswith("reject_"):
        if user_id != ADMIN_ID:
            return

        uid = int(query.data.split("_")[1])
        await context.bot.send_message(uid, "❌ Rejected")

    elif user_id not in approved_users:
        return

    elif query.data == "vehicle":
        await query.message.reply_text("🚗 Send vehicle number")

    elif query.data == "buy":
        await query.message.reply_text("💳 Contact admin to add balance")

# 🔹 SEARCH
async def search(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    text = update.message.text.upper()

    if user_id not in approved_users:
        return

    if user_credits.get(user_id, 0) <= 0:
        await update.message.reply_text("❌ No balance! Use /id")
        return

    try:
        res = requests.get(API_URL + text)
        user_credits[user_id] -= 1

        await update.message.reply_text(
            f"✅ Result:\n{res.text}\n\n💰 Balance: {user_credits[user_id]}"
        )
    except:
        await update.message.reply_text("Error")

# 🔹 ADMIN ADD CREDIT + USER NOTIFY
async def add(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_ID:
        await update.message.reply_text("❌ Not admin")
        return

    try:
        uid = int(context.args[0])
        amt = int(context.args[1])

        user_credits[uid] = user_credits.get(uid, 0) + amt

        await update.message.reply_text(f"✅ {amt} credits added to {uid}")

        # 🔥 USER MESSAGE
        try:
            await context.bot.send_message(
                chat_id=uid,
                text=f"🎉 Credit Added Successfully!\n\n💰 +{amt} Credits added"
            )
        except:
            await update.message.reply_text("User ko message nahi gaya")

    except:
        await update.message.reply_text("Use: /add user_id amount")

# 🔹 USER ID
async def myid(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(f"🆔 Your ID: {update.effective_user.id}")

# 🔹 MAIN
def main():
    app = ApplicationBuilder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("add", add))
    app.add_handler(CommandHandler("id", myid))

    app.add_handler(CallbackQueryHandler(button))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, search))

    print("Bot running...")
    app.run_polling()

if __name__ == "__main__":
    main()