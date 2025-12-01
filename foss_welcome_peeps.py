import os
from dotenv import load_dotenv
from telegram import Update
from telegram.ext import ApplicationBuilder, ContextTypes, ChatMemberHandler, MessageHandler, filters

# Load environment variables from .env file
load_dotenv()

WELCOME_BOT_TOKEN = os.getenv("WELCOME_BOT_TOKEN")
if not WELCOME_BOT_TOKEN:
    raise ValueError("WELCOME_BOT_TOKEN not found in environment variables!")

async def welcome_new_member(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle chat member updates"""
    new = update.chat_member.new_chat_member
    old = update.chat_member.old_chat_member

    # Debug: print status changes
    print(f"Chat member update: {old.status} -> {new.status}")
    print(f"User: {new.user.first_name} (@{new.user.username})")
    
    # Welcome new members (covers more cases)
    was_member = old.status in ['member', 'administrator', 'creator']
    is_member = new.status in ['member', 'administrator', 'creator']
    
    if not was_member and is_member:
        user = new.user
        chat = update.effective_chat

        print(f" Welcoming new member: {user.first_name}")
        
        await context.bot.send_message(
            chat_id=chat.id,
            text=f"Welcome {user.mention_html()} to {chat.title}! 🎉",
            parse_mode='HTML'
        )

async def handle_service_messages(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle service messages like 'user joined' via system messages"""
    message = update.message
    
    if message.new_chat_members:
        print(f" Service message: New members detected!")
        for user in message.new_chat_members:
            if not user.is_bot or user.username != context.bot.username:  # Don't welcome the bot itself
                print(f"   Welcoming: {user.first_name}")
                await message.reply_text(
                    f"Welcome {user.mention_html()} to {message.chat.title}! 🎉",
                    parse_mode='HTML'
                )

async def error_handler(update: object, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle errors gracefully"""
    print(f"❌ Error occurred: {context.error}")

app = ApplicationBuilder().token(WELCOME_BOT_TOKEN).build()

# Add error handler
app.add_error_handler(error_handler)

# Add handlers - service message handler is more reliable for member detection
app.add_handler(MessageHandler(filters.StatusUpdate.NEW_CHAT_MEMBERS, handle_service_messages))
app.add_handler(ChatMemberHandler(welcome_new_member, ChatMemberHandler.CHAT_MEMBER))

print("Welcome bot is starting...")
app.run_polling()