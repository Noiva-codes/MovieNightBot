import discord
from discord.ext import commands

class MovieCommands(commands.Cog):
    def __init__(self, bot):
        print("MovieCommands Cog initialized")
        self.bot = bot

# Events

# Commands

async def setup(bot):
    await bot.add_cog(MovieCommands(bot))