import os
from dotenv import load_dotenv
from telegram import Update
from telegram.ext import ApplicationBuilder, ContextTypes, MessageHandler, filters, CommandHandler

# Load environment variables from .env file
load_dotenv()

WELCOME_BOT_TOKEN = os.getenv("WELCOME_BOT_TOKEN")
WELCOME_TOPIC_ID = int(os.getenv("WELCOME_TOPIC_ID", 0))

if not WELCOME_BOT_TOKEN:
    raise ValueError("WELCOME_BOT_TOKEN not found in environment variables!")

async def welcome_new_member(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle chat member updates"""
    new = update.chat_member.new_chat_member
    old = update.chat_member.old_chat_member
    chat = update.effective_chat
    
    # Welcome new members
    was_member = old.status in ['member', 'administrator', 'creator']
    is_member = new.status in ['member', 'administrator', 'creator']
    
    if not was_member and is_member:
        user = new.user
        await context.bot.send_message(
            chat_id=chat.id,
            message_thread_id=WELCOME_TOPIC_ID if WELCOME_TOPIC_ID > 0 else None,
            text=f"Hi {user.mention_html()}! 👋\nA warm welcome to {chat.title}! We're happy to have you here ✨\n\nBot Commands:\n/about - Learn more about this bot",
            parse_mode='HTML'
        )


async def about_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    about_text = """
FOSS Welcome Bot

This bot automatically welcomes new members to the group.

Features:
- Welcomes new members when they join
- Sends messages to specific topic threads
- Ignores bots to prevent spam

This is an open source project created for communities to make newcomers feel welcome.

Source Code: https://github.com/imsarkie/foss_tele_bots

Feel free to contribute, report issues, or fork the project!
    """

    await update.message.reply_text(about_text)

async def handle_service_messages(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle service messages like 'user joined' via system messages"""
    message = update.message
    
    if message.new_chat_members:
        for user in message.new_chat_members:
            if not user.is_bot:  # Don't welcome bots
                await context.bot.send_message(
                    chat_id=message.chat.id,
                    message_thread_id=WELCOME_TOPIC_ID if WELCOME_TOPIC_ID > 0 else None,
                    text=f"Hi {user.mention_html()}! 👋\nA warm welcome to {message.chat.title}! We're happy to have you here ✨\n\nBot Commands:\n/about - Learn more about this bot",
                    parse_mode='HTML'
                )

from telegram.ext import ChatMemberHandler

app = ApplicationBuilder().token(WELCOME_BOT_TOKEN).build()

# Add handlers
app.add_handler(CommandHandler("about", about_command))
app.add_handler(MessageHandler(filters.StatusUpdate.NEW_CHAT_MEMBERS, handle_service_messages))
app.add_handler(ChatMemberHandler(welcome_new_member, ChatMemberHandler.CHAT_MEMBER))

app.run_polling()