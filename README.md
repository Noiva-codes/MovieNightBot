# 🎬 MovieNightBot

A Discord bot that manages movie watchlists, scheduling, and community movie nights — complete with subscriber and maintainer systems, timezone-aware scheduling, and SQL Server persistence.

---

## 🚀 Features

- 🔍 Search movies via [TMDB](https://www.themoviedb.org/documentation/api)
- 🕒 Schedule and reschedule movie nights
- 🎞 View watchlists and history with localized timestamps
- 💬 Friendly command help and U.S./ISO date support
- 🧩 Per-guild subscribers and maintainers
- 🗄 SQL Server backend with easy setup
- 🧠 Written in **Python 3.11+** using **Discord.py 2.5.2**

---

## ⚙️ Setup Guide

### 1️⃣ Prerequisites

You’ll need:

- [Python 3.11+](https://www.python.org/downloads/)
- [Microsoft SQL Server](https://www.microsoft.com/en-us/sql-server/sql-server-downloads) (Express edition is fine)
- A **Discord Bot Token** (from the [Discord Developer Portal](https://discord.com/developers/applications))
- A **TMDB API Key** (get one [here](https://www.themoviedb.org/documentation/api))
- The appropriate [SQL connection string](https://www.connectionstrings.com/sql-server/) for your environment

---

### 2️⃣ Installation

```bash
git clone https://github.com/Noiva-codes/MovieNightBot.git
cd MovieNightBot
pip install -r requirements.txt
```
---
### 3️⃣ Configure Environment Variables

In the root folder, you’ll find a file named .env.example.
Rename it to .env and fill in the required values:

```bash
DISCORD_TOKEN=your_discord_bot_token_here
SQL_CONNECTION_STRING=Driver={ODBC Driver 17 for SQL Server};Server=localhost;Database=MovieNightBot;Trusted_Connection=yes;
TMDB_API_KEY=your_tmdb_api_key_here
```

Helpful links:

🧩 Discord Developer Portal → [Create Application](https://discord.com/developers/applications)

🎥 [TMDB API Documentation](https://www.themoviedb.org/documentation/api)

🗄 [SQL Server Connection Strings](https://www.connectionstrings.com/sql-server)

---

### 4️⃣ Set Up the Database
```commandline
sqlcmd -S localhost -i database/MovieNightBot.sql
```
This creates all required tables:
- Users 
- Watchlist 
- Movies 
- BotMaintainers 
- Subscribers
---

### 5️⃣ Run the Bot

```bash 
python main.py
```
If everything is configured correctly, you’ll see:

```commandline
MovieCommands Cog initialized
UserCommands Cog initialized
General Cog initialized
Bot is online!
```
