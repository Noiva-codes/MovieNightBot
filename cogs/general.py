import discord
from discord.ext import commands
from utils.sql_helper import dbtest, add_bot_maintainer, remove_bot_maintainer, is_bot_maintainer, list_bot_maintainer
from utils.helpers import maintainer_only

#This Cog file is for general commands. Please only add commands that do not fit in the other buckets.
#We want this file to possibly just have upkeep function that we can reference.

#Decorating a command vs an event...
#Command must have @commands.command() as the decorator. This recognizes the command in the Cog.
#Events must have @commands.Cog.listener() as the decorator. This recognized the event in the Cog.

#**Creating new Cogs**
#There must always be a "class" definition and the name of the Cog class should be the same as the file name.
#Cogs must have a setup function at the very end. Reference this Cog file for an example.
#This setup function will be used by the main.py class to ensure the Cog gets added to the Bot on startup.
class General(commands.Cog):
    def __init__(self, bot):
        print("General Cog initialized")
        self.bot = bot

    #for referencing the "bot" itself, no we're using it as a cog and passing the bot itself in
    #the function
    @commands.Cog.listener()
    async def on_ready(self):
        print(f"{self.bot.user} is online")

    # noinspection PyMethodMayBeStatic
    # @commands.Cog.listener()
    # async def on_member_join(self, member: discord.Member):
    #     await member.send(f"Welcome to the server {member.name}")

    #This function is only for reference, just to get an idea of how to filter text
    #@commands.Cog.listener()
    #async def on_message(self, message):
    #    if message.author == self.bot.user:
    #        return
    #       if "shit" in message.content.lower():
    #       await message.delete()
    #        await message.channel.send(f"{message.author.mention} - don't use that word!")
    #   await self.bot.process_commands(message)


    @commands.command()
    async def hello(self, ctx):
    #This is the way to "tag" a function with some description explaining it's usage.
        """
          This is just a test command to verify the bot is online.
        """
        await ctx.send(f"Hello {ctx.author.mention}!")

    # Example of adding a role to a user.
    # Note that the name of the function "assign" will be the same name as the command
    # you would call the bot with in Discord, try it out! Command name: !assign
    # Then when you are ready, change the name of this function to something else and
    # commit your code and see that the bot will have a different command name for executing
    # the same actions
    #@commands.command()
    # async def assign(self, ctx: commands.Context):
    #     role = discord.utils.get(ctx.guild.roles, name=bot_maintainer)
    #     if role:
    #         if role in ctx.author.roles:
    #             await ctx.send(f"{ctx.author.mention}, you already have this role!")
    #         else:
    #             await ctx.author.add_roles(role)
    #             await ctx.send(f"{bot_maintainer} is now assigned to {ctx.author.mention}")
    #     else:
    #         await ctx.send("Role doesn't exist")
    #
    # # Example of removing a role from a user
    # @commands.command()
    # async def remove(self, ctx: commands.Context):
    #     role = discord.utils.get(ctx.guild.roles, name=bot_maintainer)
    #     if role:
    #         if role in ctx.author.roles:
    #             await ctx.author.remove_roles(role)
    #             await ctx.send(f"{ctx.author.mention}'s {bot_maintainer} role has been removed.")
    #         else:
    #             await ctx.send(f"{ctx.author.mention}, you don't have the role to remove!")
    #     else:
    #         await ctx.send("Role doesn't exist")

    #Simple !help command. When command is used, list of commands is returned.
    #should only show a list of commands, not explanations of command use
    # @commands.command()
    # async def assist(self, ctx: commands.Context):
    #     command_list = """
    #     Commands you can use for the Bot
    # General commands:
    # !help
    # !hello
    # !assign
    # !remove
    #
    # User commands:
    # !dbtest
    # !profile
    # !subscribe
    # !unsubscribe
    # !udate_profile
    # Misc commands:
    #     """
    #
    #     await ctx.send(command_list)

    @commands.command(name="addmaintainer")
    @maintainer_only()  # allows guild owner automatically
    async def add_maintainer(self, ctx, member: discord.Member):
        """
        This command adds a maintainer to the bot.
        """
        add_bot_maintainer(member.id, ctx.guild.id, ctx.author.id)
        await ctx.send(f"✅ {member.display_name} is now a maintainer for **{ctx.guild.name}**.")

    @commands.command(name="removemaintainer")
    @maintainer_only()
    async def remove_maintainer(self, ctx, member: discord.Member):
        remove_bot_maintainer(member.id, ctx.guild.id)
        await ctx.send(f"❌ {member.display_name} removed as maintainer for **{ctx.guild.name}**.")

    @commands.command(name="listmaintainers")
    @maintainer_only()
    async def list_maintainers(self, ctx):

        rows = list_bot_maintainer(ctx.guild.id)

        if not rows:
            await ctx.send("No maintainers registered for this server.")
            return

        lines = []
        for row in rows:
            member = ctx.guild.get_member(int(row[0]))
            if member:
                lines.append(f"• **{member.display_name}**")
            else:
                lines.append(f"• Unknown User (ID: {row[0]})")

        embed = discord.Embed(
            title=f"🧰 Maintainers for {ctx.guild.name}",
            description="\n".join(lines),
            color=discord.Color.blue()
        )
        embed.set_footer(text="These users can manage bot configuration for this server.")
        await ctx.send(embed=embed)

    @commands.command()
    @maintainer_only()
    async def dbtest(self, ctx):
        role = discord.utils.get(ctx.guild.roles)

        if role not in ctx.author.roles:
            await ctx.send(f"You do not have permissions to test the Database connection")
            return

        result = dbtest()
        await ctx.send(f"The current SQL server time is: {result[0]}")


async def setup(bot):
    await bot.add_cog(General(bot))

