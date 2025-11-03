import discord
import utils.sql_helper
from discord.ext import commands
from cogs import getSQLConnection
from utils.sql_helper import is_user_subscribed

bot_maintainer= "MovieNightBotMaintainer"
class UserCommands(commands.Cog):
    def __init__(self, bot):
        print("UserCommands Cog initialized")
        self.bot = bot

# Events

# Commands
    @commands.command()
    async def subscribe(self, ctx: commands.Context):

        if utils.sql_helper.user_exists(ctx.author.id):
            if utils.sql_helper.is_user_subscribed(ctx.author.id):
                await ctx.send(f"You are already subscribed to the MovieNightBot.")
            elif not utils.sql_helper.is_user_subscribed(ctx.author.id):
                utils.sql_helper.set_user_subscribed(ctx.author.id)
                await ctx.send(f"You have been re-subscribed to the MovieNightBot.")
        else:
            utils.sql_helper.add_user(ctx.author.display_name, ctx.author.id, 1, ctx.guild.id)
            await ctx.send(f"You have subscribed to the MovieNightBot.")

    @commands.command()
    async def unsubscribe(self, ctx: commands.Context):
        if not utils.sql_helper.user_exists(ctx.author.id):
            await ctx.send("You are not in our database. Use `!subscribe` to join MovieNightBot.")
        elif not utils.sql_helper.is_user_subscribed(ctx.author.id):
            await ctx.send("You're already unsubscribed from MovieNightBot.")
        else:
            utils.sql_helper.set_user_subscribed(ctx.author.id, False)
            await ctx.send("You've unsubscribed from the MovieNightBot.")

    @commands.command()
    #Test database connection command
    async def dbtest(self, ctx: commands.Context):
        role = discord.utils.get(ctx.guild.roles, name=bot_maintainer)

        if role not in ctx.author.roles:
            await ctx.send(f"You do not have permissions to test the Database connection")
            return

        conn = getSQLConnection()
        cursor= conn.cursor()
        cursor.execute("SELECT GETDATE()")
        result = cursor.fetchone()
        await ctx.send(f"The current SQL server time is: {result[0]}")

async def setup(bot):
    await bot.add_cog(UserCommands(bot))