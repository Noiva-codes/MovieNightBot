from movienightbot import bot
import logging
import asyncio

#Load all the cogs into the bot

async def load_cogs():
    await bot.load_extension("cogs.general")
    await bot.load_extension("cogs.movie_commands")
    await bot.load_extension("cogs.user_commands")

if __name__ == "__main__":
    asyncio.run(load_cogs())

bot.run(bot.token, log_handler=bot.handler, log_level=logging.DEBUG)

