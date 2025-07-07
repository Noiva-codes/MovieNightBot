import discord
from discord.ext import commands
import logging
from dotenv import load_dotenv
import os

load_dotenv()
token = os.getenv('DISCORD_TOKEN')

handler = logging.FileHandler(filename='discord.log', encoding='utf-8', mode='w')
intents = discord.Intents.default()
intents.message_content = True
intents.members = True

bot: commands.Bot = commands.Bot(command_prefix='!', intents=intents)

bot_maintainer="MovieNightBotMaintainer"

@bot.event
async def on_ready():
    print(f"{bot.user.name} is online")


@bot.event
async def on_member_join(member):
    await member.send(f"Welcome to the server {member.name}")


@bot.event
async def on_message(message):
    if message.author == bot.user:
        return

    if "shit" in message.content.lower():
        await message.delete()
        await message.channel.send(f"{message.author.mention} - don't use that word!")

    await bot.process_commands(message)


@bot.command()
async def hello(ctx):
    await ctx.send(f"Hello {ctx.author.mention}!")

#Example of adding a role to a user.
#Note that the name of the function "assign" will be the same name as the command
#you would call the bot with in Discord, try it out! Command name: !assign
#Then when you are ready, change the name of this function to something else and
#commit your code and see that the bot will have a different command name for executing
#the same actions
@bot.command()
async def promote(ctx: commands.Context):
    role = discord.utils.get(ctx.guild.roles, name=bot_maintainer)
    if role:
        if role in ctx.author.roles:
            await ctx.send(f"{ctx.author.mention}, you already have this role!")
        else:
            await ctx.author.add_roles(role)
            await ctx.send(f"{bot_maintainer} is now assigned to {ctx.author.mention}")
    else:
        await ctx.send("Role doesn't exist")


#Example of removing a role from a user
@bot.command()
async def remove(ctx: commands.Context):
    role = discord.utils.get(ctx.guild.roles, name=bot_maintainer)
    if role:
        if role in ctx.author.roles:
            await ctx.author.remove_roles(role)
            await ctx.send(f"{ctx.author.mention}'s {bot_maintainer} role has been removed.")
        else:
            await ctx.send(f"{ctx.author.mention}, you don't have the role to remove!")
    else:
        await ctx.send("Role doesn't exist")


bot.run(token, log_handler=handler, log_level=logging.DEBUG)