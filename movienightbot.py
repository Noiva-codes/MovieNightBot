import discord
from discord.ext import commands
import logging
import os
from dotenv import load_dotenv

load_dotenv()

#Configuration information
logger = logging.getLogger("discord")
logger.setLevel(logging.DEBUG)
handler = logging.FileHandler(filename='discord.log', encoding='utf-8', mode='w')

#Intents we are using for the bot
intents = discord.Intents.default()
intents.message_content = True
intents.members = True

#Define bot instance
bot = commands.Bot(command_prefix='!', intents=intents)

# Setup Token and Logging Handler for the bot
bot.handler = handler
bot.token = os.getenv('DISCORD_TOKEN')

# Error if env not found
if not bot.token:
    raise EnvironmentError("DISCORD_TOKEN not found in .env file")

# Additional useful attributes go here