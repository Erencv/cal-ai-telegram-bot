# Quick Start Guide

Get your bot running in 5 minutes! ⚡

## Prerequisites

1. **Get Bot Token from @BotFather:**
   - Open Telegram → Search `@BotFather`
   - Send: `/newbot`
   - Follow prompts
   - **Save the token!**

2. **Backend API Running:**
   ```bash
   curl http://localhost:8000/health
   # Should return: {"status": "healthy"}
   ```

## Setup (Choose One)

### Option A: Automated Setup (Recommended)

```bash
./setup.sh
nano .env  # Add your credentials
source venv/bin/activate
python bot.py
```

### Option B: Manual Setup

```bash
# 1. Create virtual environment
python3 -m venv venv
source venv/bin/activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Configure
cp .env.example .env
nano .env  # Edit with your values

# 4. Run
python bot.py
```

## Configuration

Edit `.env`:

```bash
TELEGRAM_BOT_TOKEN=123456:ABC-DEF1234ghIkl-zyx57W2v1u123ew11
BACKEND_URL=http://localhost:8000
BACKEND_API_KEY=your_backend_api_key
```

## Test It

1. Find your bot in Telegram
2. Send `/start`
3. Send a meal photo
4. Get nutritional analysis!

## Deploy to Production

See `DEPLOYMENT.md` for full guide.

**Quick production setup:**

```bash
# 1. Edit service file
nano meal-bot.service
# Update User and paths

# 2. Install service
sudo cp meal-bot.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable meal-bot
sudo systemctl start meal-bot

# 3. Check status
sudo systemctl status meal-bot
```

## Commands Reference

| Command | Description |
|---------|-------------|
| `/start` | Start bot |
| `/help` | Show help |
| `/language` | Switch EN/TR |
| `/cancel` | Cancel operation |

## Troubleshooting

**Bot not responding?**
```bash
# Check logs
sudo journalctl -u meal-bot -f
```

**Backend error?**
```bash
# Test backend
curl http://localhost:8000/health

# Check backend logs
```

**Token invalid?**
- Verify `TELEGRAM_BOT_TOKEN` in `.env`
- Get new token from @BotFather if needed

## File Structure

```
cal_ai_telegram/
├── bot.py              ← Main bot code
├── requirements.txt    ← Dependencies
├── .env               ← Your config (create this!)
├── setup.sh           ← Quick setup script
├── meal-bot.service   ← Systemd service
├── README.md          ← Full documentation
├── DEPLOYMENT.md      ← Production guide
└── QUICKSTART.md      ← This file
```

## What's Next?

- Read `README.md` for full features
- Check `DEPLOYMENT.md` for production tips
- Monitor with `journalctl -u meal-bot -f`

## Support

- Backend API: See `docs/backend.md`
- Telegram API: https://core.telegram.org/bots

