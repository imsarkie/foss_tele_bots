# FOSS Welcome Bot

A simple Telegram bot that automatically welcomes new members to your Telegram group or forum.

## How It Works

The bot uses two detection methods to catch all new member events:

**Service Message Handler** - Detects system messages when admins add users
**Chat Member Handler** - Detects membership status changes and rejoining members

Both handlers ensure maximum reliability across different group types and permission levels.

## Setup

Install dependencies:
```bash
pip install python-telegram-bot python-dotenv
```

Create a `.env` file:
```env
WELCOME_BOT_TOKEN=your_bot_token_here
WELCOME_TOPIC_ID=18
```

Make your bot an administrator in the group with these permissions:
- Delete messages
- Add users  
- Manage chat

In BotFather settings, disable "Group Privacy" to let the bot see member updates.

## Usage

Run the bot:
```bash
python foss_welcome_peeps.py
```

The bot will monitor for new members and send "Welcome @username!" to the specified topic.

## Configuration

- `WELCOME_BOT_TOKEN`: Your bot token from BotFather
- `WELCOME_TOPIC_ID`: Target topic ID (use 0 for main chat)

To customize the welcome message, edit the `text` parameter in the handler functions.

## Troubleshooting

If the bot is not detecting members, ensure it has administrator permissions and Group Privacy is disabled in BotFather. For forum groups, verify the topic ID is correct.