# Deployment Guide

Complete guide for deploying the Meal Analyzer Telegram Bot on your VM.

## Prerequisites

- Ubuntu/Debian VM with root access
- Python 3.8 or higher
- Backend API already deployed on same VM
- Telegram Bot Token from @BotFather

## Step-by-Step Deployment

### 1. System Preparation

```bash
# Update system
sudo apt update && sudo apt upgrade -y

# Install Python and dependencies
sudo apt install -y python3 python3-pip python3-venv git

# Install build essentials (for some Python packages)
sudo apt install -y build-essential
```

### 2. Clone/Upload Project

```bash
# Create project directory
mkdir -p /opt/meal-bot
cd /opt/meal-bot

# If using git
git clone <your-repo-url> .

# Or upload files via scp
# scp -r ./cal_ai_telegram user@your-vm:/opt/meal-bot/
```

### 3. Setup Python Environment

```bash
# Create virtual environment
python3 -m venv venv

# Activate it
source venv/bin/activate

# Upgrade pip
pip install --upgrade pip

# Install dependencies
pip install -r requirements.txt
```

### 4. Configure Environment

```bash
# Create .env file
cp .env.example .env
nano .env
```

Set these values:
```bash
TELEGRAM_BOT_TOKEN=123456:ABC-DEF1234ghIkl-zyx57W2v1u123ew11
BACKEND_URL=http://localhost:8000
BACKEND_API_KEY=your_actual_backend_api_key
```

**Important:** Make sure the backend API key matches what's configured in your backend!

### 5. Test Bot Manually

```bash
# Test run
python bot.py

# You should see:
# INFO - Starting bot...
```

Test in Telegram:
1. Find your bot by username
2. Send `/start`
3. Send a meal photo
4. Verify it works

Press `Ctrl+C` to stop.

### 6. Setup Systemd Service

```bash
# Edit service file with correct paths
nano meal-bot.service
```

Update these lines:
```ini
User=your_actual_username
WorkingDirectory=/opt/meal-bot
Environment="PATH=/opt/meal-bot/venv/bin"
ExecStart=/opt/meal-bot/venv/bin/python bot.py
```

```bash
# Copy to systemd
sudo cp meal-bot.service /etc/systemd/system/

# Set permissions
sudo chmod 644 /etc/systemd/system/meal-bot.service

# Reload systemd
sudo systemctl daemon-reload

# Enable service (start on boot)
sudo systemctl enable meal-bot

# Start service
sudo systemctl start meal-bot

# Check status
sudo systemctl status meal-bot
```

You should see:
```
● meal-bot.service - Meal Analyzer Telegram Bot
   Loaded: loaded
   Active: active (running)
```

### 7. Verify Deployment

```bash
# Check logs
sudo journalctl -u meal-bot -f

# Should show:
# INFO - Starting bot...
```

Test in Telegram again to confirm it works.

## Service Management

### Common Commands

```bash
# Start bot
sudo systemctl start meal-bot

# Stop bot
sudo systemctl stop meal-bot

# Restart bot
sudo systemctl restart meal-bot

# Check status
sudo systemctl status meal-bot

# View live logs
sudo journalctl -u meal-bot -f

# View last 100 lines
sudo journalctl -u meal-bot -n 100

# View logs from today
sudo journalctl -u meal-bot --since today
```

### Update Bot Code

```bash
# Stop service
sudo systemctl stop meal-bot

# Update code (if using git)
cd /opt/meal-bot
git pull

# Or upload new files via scp

# Activate venv and update dependencies if needed
source venv/bin/activate
pip install -r requirements.txt

# Restart service
sudo systemctl start meal-bot

# Check it started successfully
sudo systemctl status meal-bot
```

## Firewall Configuration

The bot only needs outbound connections:
- Telegram API (polling)
- Backend API (localhost)

No inbound ports needed for polling mode!

```bash
# If using UFW
sudo ufw status

# No special rules needed for bot
```

## Monitoring

### Check Bot Health

```bash
# Is it running?
sudo systemctl is-active meal-bot

# Recent logs
sudo journalctl -u meal-bot --since "10 minutes ago"

# Check memory usage
ps aux | grep bot.py
```

### Setup Log Rotation

Create `/etc/logrotate.d/meal-bot`:

```bash
sudo nano /etc/logrotate.d/meal-bot
```

Add:
```
/var/log/meal-bot/*.log {
    daily
    rotate 7
    compress
    delaycompress
    missingok
    notifempty
}
```

## Troubleshooting

### Bot won't start

```bash
# Check service status
sudo systemctl status meal-bot

# Check logs for errors
sudo journalctl -u meal-bot -n 50

# Common issues:
# 1. Wrong Python path in service file
# 2. Missing .env file
# 3. Wrong file permissions
# 4. Backend not running
```

### "Connection refused" errors

```bash
# Check if backend is running
curl http://localhost:8000/health

# Should return:
# {"status": "healthy", "version": "0.1.0"}

# If backend is down, start it first
```

### Bot stops randomly

```bash
# Check system resources
free -h
df -h

# Check for OOM kills
sudo journalctl -k | grep -i "killed process"

# The bot is lightweight (~50MB RAM)
# If being killed, check other services
```

### Rate limiting errors

If you see rate limit errors in logs:
- Telegram has rate limits
- Backend may have rate limits
- Usually recovers automatically

### Python package errors

```bash
# Reinstall dependencies
cd /opt/meal-bot
source venv/bin/activate
pip install --upgrade -r requirements.txt
```

## Security Checklist

- [ ] `.env` file has restricted permissions: `chmod 600 .env`
- [ ] Bot runs as non-root user
- [ ] Secrets not committed to git
- [ ] System kept updated: `sudo apt update && sudo apt upgrade`
- [ ] Backend API uses authentication
- [ ] SSH key-based authentication enabled
- [ ] Unnecessary ports closed in firewall

## Production Best Practices

### 1. Use Dedicated User

```bash
# Create bot user
sudo useradd -r -s /bin/bash -d /opt/meal-bot meal-bot-user

# Set ownership
sudo chown -R meal-bot-user:meal-bot-user /opt/meal-bot

# Update service file
User=meal-bot-user
Group=meal-bot-user
```

### 2. Environment File Security

```bash
# Restrict .env permissions
chmod 600 /opt/meal-bot/.env
```

### 3. Automated Backups

```bash
# Backup script
#!/bin/bash
tar -czf /backups/meal-bot-$(date +%Y%m%d).tar.gz \
  /opt/meal-bot/.env \
  /opt/meal-bot/bot.py

# Add to crontab
0 2 * * * /path/to/backup-script.sh
```

### 4. Monitoring Alerts

Consider setting up:
- Service restart alerts
- Error rate monitoring
- Uptime monitoring (e.g., UptimeRobot)

## Performance Tuning

The bot is already optimized with:
- Async I/O for concurrent users
- Connection pooling
- Minimal memory footprint

For high load (1000+ users):
- Consider webhook mode instead of polling
- Deploy multiple bot instances with load balancer
- Use Redis for session management

## Webhook Mode (Advanced)

For production with high traffic:

```python
# Add to bot.py
def main():
    application = Application.builder().token(TELEGRAM_BOT_TOKEN).build()
    
    # ... handlers ...
    
    # Use webhook instead of polling
    application.run_webhook(
        listen="127.0.0.1",
        port=8443,
        url_path="telegram-webhook",
        webhook_url=f"https://yourdomain.com/telegram-webhook"
    )
```

Requires:
- Domain with SSL certificate
- Nginx reverse proxy
- Port forwarding

## Support Contacts

- Bot issues: [Your contact]
- Backend issues: [Your contact]
- Telegram API: https://core.telegram.org/bots

---

**Deployment Date:** _____________  
**Deployed By:** _____________  
**VM IP:** _____________  
**Bot Username:** _____________

