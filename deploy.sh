#!/bin/bash
# deploy.sh - Automated DigitalOcean VPS Setup

# Update system
sudo apt update && sudo apt upgrade -y

# Install essential packages
sudo apt install -y \
    python3-pip \
    python3-dev \
    build-essential \
    git \
    curl \
    wget \
    unzip \
    docker.io \
    docker-compose \
    nginx

# Install Chrome for browser automation
wget -q -O - https://dl.google.com/linux/linux_signing_key.pub | sudo apt-key add -
sudo sh -c 'echo "deb [arch=amd64] http://dl.google.com/linux/chrome/deb/ stable main" >> /etc/apt/sources.list.d/google-chrome.list'
sudo apt update
sudo apt install -y google-chrome-stable

# Setup Python virtual environment
python3 -m venv /opt/bot-env
source /opt/bot-env/bin/activate
pip install --upgrade pip

# Install Playwright
pip install playwright
playwright install chromium
playwright install-deps

# Setup firewall
sudo ufw allow 22/tcp
sudo ufw allow 80/tcp
sudo ufw allow 443/tcp
sudo ufw --force enable

# Setup monitoring
echo "0 * * * * /usr/bin/python3 /opt/bot/health_check.py" | crontab -
