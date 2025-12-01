import os
from dotenv import load_dotenv
from telegram import Update
from telegram.ext import ApplicationBuilder, ContextTypes, ChatMemberHandler, CommandHandler, MessageHandler, filters

# Load environment variables from .env file
load_dotenv()

WELCOME_BOT_TOKEN = os.getenv("WELCOME_BOT_TOKEN")
if not WELCOME_BOT_TOKEN:
    raise ValueError("WELCOME_BOT_TOKEN not found in environment variables!")

async def welcome_new_member(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle chat member updates"""
    new = update.chat_member.new_chat_member
    old = update.chat_member.old_chat_member
    
    # Debug info
    print(f" Chat member update detected!")
    print(f"   Status change: {old.status} -> {new.status}")
    print(f"   User: {new.user.first_name} (@{new.user.username})")
    
    # Check for new members joining
    was_member = old.status in ['member', 'administrator', 'creator']
    is_member = new.status in ['member', 'administrator', 'creator']
    
    if not was_member and is_member:
        user = new.user
        chat = update.effective_chat
        
        print(f"🎉 Welcoming new member: {user.first_name}")
        
        await context.bot.send_message(
            chat_id=chat.id,
            text=f"Welcome {user.mention_html()} to {chat.title}! 🎉",
            parse_mode='HTML'
        )

async def handle_service_messages(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle service messages like 'user joined' via system messages"""
    message = update.message
    
    if message.new_chat_members:
        print(f" Service message: New members detected via message handler!")
        for user in message.new_chat_members:
            if not user.is_bot or user.username != context.bot.username:  # Don't welcome the bot itself
                print(f"   Welcoming: {user.first_name}")
                await message.reply_text(
                    f"Welcome {user.mention_html()} to {message.chat.title}! 🎉",
                    parse_mode='HTML'
                )

async def test_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Test command to verify bot is working"""
    await update.message.reply_text("Bot is working! 🤖")

async def debug_chat(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Debug command to check chat info"""
    chat = update.effective_chat
    user = update.effective_user
    
    try:
        bot_member = await context.bot.get_chat_member(chat.id, context.bot.id)
        bot_status = bot_member.status
        
        # Check specific permissions needed for chat member updates
        permissions_info = []
        if hasattr(bot_member, 'can_restrict_members'):
            permissions_info.append(f"Can restrict: {bot_member.can_restrict_members}")
        if hasattr(bot_member, 'can_invite_users'):
            permissions_info.append(f"Can invite: {bot_member.can_invite_users}")
        if hasattr(bot_member, 'can_manage_chat'):
            permissions_info.append(f"Can manage chat: {bot_member.can_manage_chat}")
            
        permissions_str = ", ".join(permissions_info) if permissions_info else "Limited permissions"
        
    except Exception as e:
        bot_status = f"Error: {e}"
        permissions_str = "Error getting permissions"
    
    info = f"""🔍 Debug Info:
Chat ID: {chat.id}
Chat Title: {chat.title}
Chat Type: {chat.type}
User: {user.first_name} (@{user.username})
Bot Status: {bot_status}
Bot Permissions: {permissions_str}
"""
    
    print("🔍 Debug command executed")
    print(info)
    await update.message.reply_text(info)

async def any_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Log any message for debugging"""
    if update.message:
        print(f"💬 Message received: {update.message.text[:50] if update.message.text else 'Non-text message'}")

async def error_handler(update: object, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle errors gracefully"""
    print(f"❌ Error occurred: {context.error}")

app = ApplicationBuilder().token(WELCOME_BOT_TOKEN).build()

# Add error handler
app.add_error_handler(error_handler)

# Add handlers in order of priority
app.add_handler(ChatMemberHandler(welcome_new_member, ChatMemberHandler.CHAT_MEMBER))
app.add_handler(MessageHandler(filters.StatusUpdate.NEW_CHAT_MEMBERS, handle_service_messages))
app.add_handler(CommandHandler("test", test_command))
app.add_handler(CommandHandler("debug", debug_chat))
app.add_handler(MessageHandler(filters.ALL, any_message))

app.run_polling()