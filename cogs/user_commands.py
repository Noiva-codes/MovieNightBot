import discord
import utils.sql_helper
from discord.ext import commands
from cogs import getSQLConnection

bot_maintainer= "MovieNightBotMaintainer"
class UserCommands(commands.Cog):
    def __init__(self, bot):
        print("UserCommands Cog initialized")
        self.bot = bot
        self.conn = getSQLConnection()

# Events

# Commands

    #This will add a user to the database if they have not already been added
    #TODO: Add logic to handle users that want to re-subscribe.
    @commands.command()
    async def subscribe(self, ctx: commands.Context):

        if utils.sql_helper.user_exists(self.conn, ctx.author.id):
            await ctx.send(f"You are already subscribed to the MovieNightBot.")
        else:
            utils.sql_helper.add_user(self.conn, ctx.author.display_name, ctx.author.id, 1, ctx.guild.id)
            await ctx.send(f"You have subscribed to the MovieNightBot.")


    #This will unsubscribe a user.
    #TODO: Add functionality & make sure this only removes SUBSCRIBED users.
    @commands.command()
    async def unsubscribe(self, ctx: commands.Context):
        await ctx.send(f"You have unsubscribed from the MovieNightBot.")

    #This will view the users profile. We want a really good function
    #that can show up all the user information
    #TODO: Add functionality & make sure this only displays to SUBSCRIBED users.
    #TODO: Create a function that displays a nice embed message with the users information
    @commands.command()
    async def profile(self, ctx: commands.Context):
        await ctx.send(f"This is your user profile.")

    #This will update the user's profile. This is important because what if someone
    #changes their display name?
    #TODO: This function needs to be reviewed because I do not think my assumptions were as good as I once thought.
    @commands.command()
    async def update_profile(self, ctx: commands.Context):
        await ctx.send(f"You updated your user profile.")

    @commands.command()
    #Test database connection command
    async def dbtest(self, ctx: commands.Context):
        role = discord.utils.get(ctx.guild.roles, name=bot_maintainer)

        if role not in ctx.author.roles:
            await ctx.send(f"You do not have permissions to test the Database connection")
            return

        cursor= self.conn.cursor()
        cursor.execute("SELECT GETDATE()")
        result = cursor.fetchone()
        await ctx.send(f"The current SQL server time is: {result[0]}")

async def setup(bot):
    await bot.add_cog(UserCommands(bot))