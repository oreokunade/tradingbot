# IQ Option Trading Bot - Full Implementation Architecture

This document serves as the complete technical blueprint and record of all components that have been fully implemented, tested, and committed to the repository for the IQ Option Trading Bot.

## Overview
The bot is a fully autonomous, anti-detection web scraper and trading engine. It listens to a specific Telegram channel for trading signals, parses the emoji-based signal format, calculates Martingale recovery levels if necessary, and executes the trades directly on the IQ Option web platform using a highly stealthy, human-like browser session routed through Static ISP Proxies.

---

## What Has Been Implemented & Committed

### 1. Core Entry & Strategy
* **`main.py`**
  * The central application loop. 
  * Initializes the IPRoyal proxies, creates the Playwright browser session, automatically logs into IQ Option (saving session cookies), and launches the asynchronous Telegram listener.
* **`core/strategy_manager.py`**
  * **Martingale Logic**: Enforces a 2x multiplier on lost trades, automatically escalating the investment amount for up to 3 recovery levels (as specified by the signal format). Resets to the base amount upon a win or after the 3rd loss.

### 2. Signal Processing
* **`core/telegram_listener.py`**
  * **Telethon Integration**: Connects to the Telegram API as a normal user account (not a bot) to bypass channel reading restrictions. Listens to the designated channel in real-time.
* **`core/signal_parser.py`**
  * **Regex Engine**: Strips emojis and parses the exact raw text format (e.g., `🎫 Trade: 🇦🇺 AUD/USD 🇺🇸 (OTC)`) to extract the Asset, Direction (CALL/PUT), Duration, and Time.

### 3. Execution & Stealth (Anti-Detection)
* **`core/human_browser.py`**
  * **Playwright Stealth**: Strips the "WebDriver" flag, overrides Canvas API to spoof fingerprints, and spoofs standard browser plugins.
  * **Human Behavior**: Simulates real mouse movements using Bezier curves, performs random idle scrolling, and randomly takes "human breaks" (5-15 minutes of inactivity) to fool IQ Option's bot detection systems.
* **`core/iq_option_ui.py`**
  * **DOM Interaction**: The physical "hands" of the bot. Uses Playwright to locate the login fields, the asset search bar, the investment amount input, and the Call/Put buttons, and clicks them using the human-simulated mouse.
* **`core/trading_executor.py`**
  * **Rate Limiting**: Enforces max daily trades, max hourly trades, and max consecutive loss limits before rejecting a signal.
  * **Pre/Post Trade Delays**: Simulates the few seconds it takes a human to look at a chart before clicking the button, and simulates frustration/joy delays after a trade finishes.

### 4. Network & Proxies
* **`core/proxy_manager.py`**
  * Connects directly to the Static Residential (ISP) proxies from IPRoyal (e.g., UK or South Africa location) to mask the bot's DigitalOcean datacenter IP. 
* **`core/proxy_health_monitor.py`**
  * Continually pings the proxy to ensure low latency and high uptime.

### 5. Infrastructure & Deployment
* **`core/redis_session_manager.py`**
  * Connects to a local Redis instance to persist the Martingale level state, trade counters, and browser session data across bot restarts.
* **`core/do_server_manager.py`**
  * Monitors the DigitalOcean VPS CPU and Memory, and injects optimal `sysctl` TCP settings to prevent the Playwright browser from crashing under heavy load.
* **`deploy.sh`**
  * A one-click bash script that installs Python, Docker, Chrome, and Playwright dependencies on a fresh Ubuntu server.
* **`docker-compose.yml`**
  * Orchestrates the primary `trading-bot` container alongside the `redis-cache` and `health-monitor` containers on an isolated bridge network.

---

## Usage Instructions
1. Clone the repository.
2. Fill out the `.env` file with your `TELEGRAM_API_ID`, `TELEGRAM_PHONE`, `IQ_EMAIL`, and `IPROYAL_HOST`/`PORT`.
3. Run `python main.py` locally for the first time to authenticate Telegram and generate the `./sessions` folder.
4. Deploy to DigitalOcean using `bash deploy.sh` and `docker-compose up -d`.
