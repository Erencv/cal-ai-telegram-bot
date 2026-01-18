# Meal Analyzer Telegram Bot

A Telegram bot that analyzes meal photos and provides nutritional information using AI.

## Features

- 📸 Analyze meal photos for nutritional content
- 🌐 Multi-language support (English & Turkish)
- ❓ Interactive clarification for better accuracy
- 📊 Detailed macronutrient breakdown
- 💬 Optional meal context support

## Prerequisites

- Python 3.8+
- Running backend API (see `docs/backend.md`)
- Telegram Bot Token from [@BotFather](https://t.me/botfather)

## Quick Setup

### 1. Get Your Bot Token

1. Open Telegram and search for `@BotFather`
2. Send `/newbot` command
3. Follow the prompts to create your bot
4. Save the bot token you receive

### 2. Install Dependencies

```bash
# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install packages
pip install -r requirements.txt
```

### 3. Configure Environment

```bash
# Copy example env file
cp .env.example .env

# Edit .env with your values
nano .env
```

Required variables:
```bash
TELEGRAM_BOT_TOKEN=your_bot_token_from_botfather
BACKEND_URL=http://localhost:8000
BACKEND_API_KEY=your_backend_api_key
```

### 4. Run the Bot

```bash
python bot.py
```

## Usage

1. Start a chat with your bot on Telegram
2. Send `/start` to begin
3. Send a photo of your meal
4. Optionally add context (e.g., "homemade lunch")
5. Answer clarification questions if needed
6. Receive detailed nutritional analysis!

### Bot Commands

- `/start` - Start the bot
- `/help` - Show help message
- `/language` - Change language (EN/TR)
- `/cancel` - Cancel current operation

## Deployment on VM

### Option 1: Using systemd (Recommended for Production)

1. **Copy service file:**
```bash
sudo cp meal-bot.service /etc/systemd/system/
```

2. **Edit service file with your paths:**
```bash
sudo nano /etc/systemd/system/meal-bot.service
```

Update:
- `WorkingDirectory` - Your project path
- `User` - Your username
- `Environment` - Path to your .env file

3. **Enable and start service:**
```bash
sudo systemctl daemon-reload
sudo systemctl enable meal-bot
sudo systemctl start meal-bot
```

4. **Check status:**
```bash
sudo systemctl status meal-bot
```

5. **View logs:**
```bash
sudo journalctl -u meal-bot -f
```

### Option 2: Using screen/tmux (Simple)

```bash
# Using screen
screen -S meal-bot
source venv/bin/activate
python bot.py
# Press Ctrl+A then D to detach

# Reattach later
screen -r meal-bot
```

### Option 3: Using nohup

```bash
nohup python bot.py > bot.log 2>&1 &
```

## Architecture

The bot follows this flow:

1. **User sends photo** → Bot stores image temporarily
2. **Optional context** → User can add meal description
3. **Backend analysis** → Image + context sent to API
4. **Response handling:**
   - **High confidence** → Display results immediately
   - **Low confidence** → Ask clarification questions
5. **Clarification loop** → Submit answers → Get final results

## Error Handling

The bot handles:
- Backend connection failures
- Invalid API responses
- Missing configuration
- User cancellations
- Network timeouts

## Development

### Project Structure

```
cal_ai_telegram/
├── bot.py              # Main bot code
├── requirements.txt    # Python dependencies
├── .env               # Configuration (not in git)
├── .env.example       # Example configuration
├── meal-bot.service   # Systemd service file
├── README.md          # This file
└── docs/
    └── backend.md     # Backend API documentation
```

### Testing Locally

1. Ensure backend is running:
```bash
# In backend directory
uvicorn main:app --reload
```

2. Run bot in development mode:
```bash
python bot.py
```

3. Test with your Telegram account

## Troubleshooting

### Bot not responding
- Check if bot is running: `sudo systemctl status meal-bot`
- Check logs: `sudo journalctl -u meal-bot -f`
- Verify `TELEGRAM_BOT_TOKEN` is correct

### "Backend service error"
- Ensure backend API is running on configured URL
- Check `BACKEND_URL` and `BACKEND_API_KEY` in `.env`
- Test backend manually: `curl http://localhost:8000/health`

### "Invalid or missing API key"
- Verify `BACKEND_API_KEY` matches backend configuration
- Check backend logs for authentication errors

### Bot crashes on startup
- Check Python version: `python --version` (need 3.8+)
- Verify all dependencies installed: `pip install -r requirements.txt`
- Check for missing environment variables

## Security Notes

- Never commit `.env` file to git
- Keep your bot token secret
- Use strong API keys
- Consider using webhook mode for production (more secure than polling)
- Run bot with limited user permissions

## Performance

- Bot uses async operations for fast response times
- Handles multiple users concurrently
- Image processing is offloaded to backend API
- Minimal memory footprint (~50MB)

## Future Enhancements

- [ ] Add meal history tracking
- [ ] Support for meal planning
- [ ] Export nutrition data
- [ ] Group chat support
- [ ] Webhook mode for production
- [ ] Database integration for user preferences

## License

[Your License Here]

## Support

For issues with:
- **Bot**: Check this README and bot logs
- **Backend API**: See `docs/backend.md`
- **Telegram API**: Visit [Telegram Bot API docs](https://core.telegram.org/bots/api)

