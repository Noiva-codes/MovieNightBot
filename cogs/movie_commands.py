import discord
from discord.ext import commands
from cogs import getTMDBAPIKey
import tmdbsimple as tmdb
from utils.sql_helper import (insert_movie_if_not_exists, get_movies_paginated, insert_into_watchlist,
                              get_upcoming_watchlist, delete_from_watchlist, reschedule_watchlist_entry,
                              delete_from_watchlist_by_id, get_watchlist_entries_by_title, reschedule_watchlist_by_id,
                              get_watchlist_history)
from datetime import datetime, timezone
from typing import List, Dict, Optional
from utils.helpers import parse_datetime_input, discord_time_format
import re

# Class Definitions and Variables

#Session store technique for in-memory caching per-user.
# Definition {(guild_id, user_id): [search results]}
user_search_results = {}

#In-memory caching per-user for scheduling movies
# Definition {(user_id): [search results]}
last_catalog_results = {}

#In-memory caching per-user for watchlist results
# Definition {(guild_id): [watchlist results]}
last_watchlist_results = {}

# Constant value that changes how many movies per !catalog
# query will be shown. Recommended to stay at 10.
MOVIES_PER_PAGE = 10

# Constant value that changes how many movies per !watchlist
# query will be shown. Recommended to stay at 10.
WATCHLIST_PER_PAGE = 10

class MovieCommands(commands.Cog):
    def __init__(self, bot):
        print("MovieCommands Cog initialized")
        self.bot = bot
        self.tmdbapikey = getTMDBAPIKey()

    # Events

    #Commands
    async def cog_check(self, ctx: commands.Context):
        """Runs before any command in this Cog to ensure subscription."""
        from utils.sql_helper import is_user_subscribed

        # Commands that anyone can use without subscribing
        public = {"welcome", "help"}

        # Skip subscriber check for public commands
        if ctx.command.name in public:
            return True

        # Detect when this check is being called by the Help command (introspection)
        if isinstance(ctx.command, commands.HelpCommand) or ctx.command.qualified_name == "help":
            # Let help introspection pass silently
            return True

        # If ctx.interaction or ctx.me isn't ready, skip safely
        if not ctx.guild:
            return True

        # Verify subscription status
        discord_id = str(ctx.author.id)
        if is_user_subscribed(discord_id):
            return True

        # --- Don't send message here if invoked by HelpCommand probing ---
        if ctx.invoked_with != "help":
            bot_name = self.bot.user.name if self.bot.user else "this bot"
            embed = discord.Embed(
                title=f"🔒 Subscriber Access Required ({bot_name})",
                description=(
                    f"Hey there! 🎬 This command is only available to **{bot_name} subscribers**.\n\n"
                    "To unlock all movie-night features (watchlists, scheduling, history, and more), "
                    "simply type:\n\n"
                    "👉 **`!subscribe`**\n\n"
                    "If you ever change your mind, you can unsubscribe anytime with **`!unsubscribe`**."
                ),
                color=discord.Color.red(),
            )
            embed.set_footer(text=f"{bot_name} • Enjoy your movie nights together 🍿")
            await ctx.send(embed=embed)

        return False

    # Simple !list command to show list of movies that have been watched.
    @commands.command()
    async def list(self, ctx: commands.Context):
        command_list = """
        List of Movies watched:
        
Iron Man (May 2008)
The Incredible Hulk (June 2008)
Iron Man 2 (April 2010)
Thor (April 2011)
Captain America: The First Avenger (July 2011)
The Avengers (April 2012)
Iron Man 3 (April 2013)
Thor: The Dark World (November 2013)
Captain America: The Winter Soldier (March 2014)
Guardians of the Galaxy (July 2014)
Avengers: Age of Ultron (April 2015)
Ant-Man (July 2015)
Captain America: Civil War (April 2016)
Doctor Strange (October 2016)
Guardians of the Galaxy Vol 2 (April 2017)
Spider-Man: Homecoming (July 2017)
Thor: Ragnarok (October 2017)
Black Panther (February 2018)
Avengers: Infinity War (April 2018)
Ant-Man and the Wasp (July 2018)
Captain Marvel (March 2019)
Avengers: Endgame (April 2019)
Spider-Man: Far From Home (July 2019)
WandaVision (January 2021 – March 2021)
Loki (June 2021 – July 2021)
Black Widow (July 2021)
Shang-Chi and the Legend of the Ten Rings (September 2021)
Eternals (November 2021)
Spider-Man: No Way Home (December 2021)
Doctor Strange in the Multiverse of Madness (May 2022)
Thor: Love and Thunder (July 2022)
Black Panther: Wakanda Forever (November 2022)
Ant-Man and The Wasp: Quantumania (February 2023)

        """

        await ctx.send(command_list)

    #This command is for searching for a movie to add to the bot's database.
    @commands.command(name="searchmovie")
    async def search_movie(self, ctx: commands.Context, *, title: str):
        """
            Search for movies by title using TheMovieDB and return matches.
            Usage: !searchmovie movie title here
        """
        if not title:
            await ctx.send("You must provide a movie title to search.")
            return

        search = tmdb.Search()
        response= search.movie(query=title)
        results = response.get("results", [])
        total_pages = response.get("total_pages", 1)

        if not results:
            await ctx.send(f"No movies found for **{title}**")
            return

        # Build the embed
        page = 1
        embed = self.build_search_embed(title, results, page, total_pages)
        message = await ctx.send(embed=embed)

        user_search_results[(ctx.guild.id, ctx.author.id)] = results[:10]

        #Reactions for pagination
        left_arrow = "⬅️"
        right_arrow = "➡️"
        await message.add_reaction(left_arrow)
        await message.add_reaction(right_arrow)

        def check(reaction, user):
            return (
                    user == ctx.author
                    and reaction.message.id == message.id
                    and str(reaction.emoji) in (left_arrow, right_arrow)
            )

        while True:
            try:
                reaction, user = await self.bot.wait_for("reaction_add", check=check, timeout=60.0)
            except Exception:
                break

            if str(reaction.emoji) == right_arrow and page < total_pages:
                page += 1
            elif str(reaction.emoji) == left_arrow and page > 1:
                page -= 1
            else:
                # Invalid navigation, clean up their reaction
                try:
                    await message.remove_reaction(reaction.emoji, user)
                except discord.Forbidden:
                    pass
                continue

            # Fetch new page of results
            response = search.movie(query=title, page=page)
            results = response.get("results", [])
            total_pages = response.get("total_pages", total_pages)

            user_search_results[(ctx.guild.id, ctx.author.id)] = results[:10]

            new_embed = self.build_search_embed(title, results, page, total_pages)
            await message.edit(embed=new_embed)

            try:
                await message.remove_reaction(reaction.emoji, user)
            except discord.Forbidden:
                pass


    @commands.command(name="pick")
    async def pick_movie(self, ctx: commands.Context, choice: int):
        """
        Pick a movie from the last search results and store it in the DB.
        Usage: !pick 2
        """
        results = user_search_results.get((ctx.guild.id, ctx.author.id))
        if not results:
            await ctx.send("You haven't searched for any movies yet. Use `!searchmovie` first.")
            return

        if choice < 1 or choice > len(results):
            await ctx.send("Invalid choice number.")
            return

        movie = results[choice - 1]
        movie_id = movie.get("id")
        title = movie.get("title", "Unknown Title")
        release_date = movie.get("release_date", None)

        success, message = insert_movie_if_not_exists(movie_id, title, ctx.author.id, release_date)
        await ctx.send(message)

    def build_search_embed(self, query, results, page, total_pages):
        embed = discord.Embed(
            title=f"🎬 Search results for: {query} (Page {page}/{total_pages})",
            color=discord.Color.blue()
        )

        # --- Add clear user instructions at the TOP ---
        instruction_text = (
            "**🎯 How to continue:**\n"
            "👉 Use **`!pick <number>`** below to save a movie to your collection.\n"
            "🍿 After picking, view your saved list with **`!catalog`** to schedule it!\n"
            "───────────────────────────────"
        )
        embed.add_field(name="\u200B", value=instruction_text, inline=False)

        # --- Movie listings ---
        for idx, movie in enumerate(results[:10], start=1):
            movie_title = movie.get("title", "Unknown Title")
            release_date = movie.get("release_date", "N/A")
            overview = movie.get("overview", "No description available.")
            overview_short = (overview[:200] + "...") if len(overview) > 200 else overview

            embed.add_field(
                name=f"{idx}. {movie_title} ({release_date})",
                value=overview_short,
                inline=False
            )

        # --- Footer (kept minimal for API credit) ---
        embed.set_footer(text="Results provided by TMDB API.")

        return embed

    #This command is for listing all the movies that have been added to the movie watchlist
    @commands.command(name="watchlist")
    async def watchlist(self, ctx: commands.Context, page: int = 1):
        guild_id = str(ctx.guild.id)

        rows =  get_upcoming_watchlist(guild_id)

        if not rows:
            await ctx.send("🎥 The server's watchlist is empty. Use `!schedule` to add a movie.")
            return

        total_pages = (len(rows) - 1) // WATCHLIST_PER_PAGE + 1
        if page < 1 or page > total_pages:
            await ctx.send(f"⚠️ Page {page} does not exist. There are {total_pages} pages.")
            return

        start_idx = (page - 1) * WATCHLIST_PER_PAGE
        end_idx = start_idx + WATCHLIST_PER_PAGE
        page_rows = rows[start_idx:end_idx]

        msg_lines = [f"**📅 {ctx.guild.name}'s Scheduled Movies — Page {page}/{total_pages}:**"]
        results = []

        for idx, (watchlist_id, title, scheduled_time, scheduled_by) in enumerate(page_rows, start=start_idx + 1):
            time_str = scheduled_time.strftime("%Y-%m-%d %H:%M")
            user = ctx.guild.get_member(int(scheduled_by))
            name = user.display_name if user else "Unknown User"
            #Old msg_lines code: msg_lines.append(f"{idx}. **{title}** — {time_str} (added by {name})")
            msg_lines.append(f"{idx}. **{title}** — {discord_time_format(scheduled_time)} (added by {name})")
            results.append({
                "id": watchlist_id,
                "title": title,
                "scheduled_time": scheduled_time,
                "scheduled_by": scheduled_by
            })

        last_watchlist_results[ctx.guild.id] = results

        msg_lines.append(
            "\nUse `!delete <title>` or `!reschedule <title> <date and time>`.\n"
            "💡 Examples:\n"
            "`!reschedule \"Inception\" 1/1/2026 7:00 PM`\n"
            "`!reschedule \"Inception\" 2026-01-01 19:00`"
        )
        await ctx.send("\n".join(msg_lines))

    @commands.command(name="reschedule")
    async def reschedule(self, ctx: commands.Context, movie_title: str, *, new_time_str: str):
        guild_id = str(ctx.guild.id)

        # Flexible parsing that preserves the variable name new_time
        new_time = parse_datetime_input(new_time_str)
        if not new_time:
            await ctx.send(
                "⚠️ Invalid date format or title spacing. Try examples like:\n"
                "`!reschedule \"Around a Cabin\" 1/1/2026 7:00 PM`\n"
                "or\n"
                "`!reschedule Inception 2026-01-01 19:00`.\n\n"
                "💡 Tip: If your movie title has spaces, wrap it in quotes!"
            )
            return

        # Fetch all matching titles (we assume this already filters to upcoming entries)
        matches = get_watchlist_entries_by_title(guild_id, movie_title)

        # Case 1: no matches
        if not matches:
            await ctx.send(f"⚠️ No movie titled **{movie_title}** was found in this server’s watchlist.")
            return

        # Case 2: one match → reschedule directly
        if len(matches) == 1:
            watchlist_id, title, old_time, scheduled_by = matches[0]
            reschedule_watchlist_by_id(watchlist_id, new_time)
            await ctx.send(
                #Old Time display: f"🕒 Rescheduled **{title}** from `{old_time.strftime('%Y-%m-%d %H:%M')}` "
                #Old Time display: f"to `{new_time.strftime('%Y-%m-%d %H:%M')}`."
                f"🕒 Rescheduled **{title}** from {discord_time_format(old_time)} "
                f"to {discord_time_format(new_time)}."
            )
            await ctx.invoke(self.bot.get_command("watchlist"))
            return

        # Case 3: multiple matches → ask user which to reschedule
        msg_lines = [f"⚠️ Multiple entries found for **{movie_title}**:"]
        for idx, (watchlist_id, title, scheduled_time, scheduled_by) in enumerate(matches, start=1):
            user = ctx.guild.get_member(int(scheduled_by))
            name = user.display_name if user else "Unknown User"
            msg_lines.append(f"{idx}. {scheduled_time.strftime('%Y-%m-%d %H:%M')} (added by {name})")

        msg_lines.append("\nPlease reply with the number of the entry to reschedule (or type `cancel`).")
        await ctx.send("\n".join(msg_lines))

        def check(m):
            return m.author == ctx.author and m.channel == ctx.channel

        try:
            response = await self.bot.wait_for("message", check=check, timeout=30.0)
        except Exception:
            await ctx.send("⏰ Timed out. No changes made.")
            return

        if response.content.lower() == "cancel":
            await ctx.send("❎ Reschedule canceled.")
            return

        try:
            choice = int(response.content)
        except ValueError:
            await ctx.send("⚠️ Invalid input. Please enter a number next time.")
            return

        if 1 <= choice <= len(matches):
            watchlist_id, title, old_time, scheduled_by = matches[choice - 1]
            reschedule_watchlist_by_id(watchlist_id, new_time)
            await ctx.send(
                f"🕒 Rescheduled **{title}** (entry #{choice}) from `{old_time.strftime('%Y-%m-%d %H:%M')}` "
                f"to `{new_time.strftime('%Y-%m-%d %H:%M')}`."
            )
            await ctx.invoke(self.bot.get_command("watchlist"))
        else:
            await ctx.send("⚠️ Invalid choice number.")

    @commands.command(name="delete")
    async def delete(self, ctx: commands.Context, *, movie_title: str):
        guild_id = str(ctx.guild.id)
        matches = get_watchlist_entries_by_title(guild_id, movie_title)

        # Case 1: no matches
        if not matches:
            await ctx.send(
                f"⚠️ No movie titled **{movie_title}** was found.\n"
                "💡 Tip: If the title contains spaces, use quotes like:\n"
                "`!delete \"Around a Cabin\"`"
            )
            return

        # Case 2: one match → delete directly
        if len(matches) == 1:
            watchlist_id, title, scheduled_time, scheduled_by = matches[0]
            delete_from_watchlist_by_id(watchlist_id)
            #Old Time Display code: await ctx.send(f"🗑️ Deleted **{title}** scheduled on {scheduled_time.strftime('%Y-%m-%d %H:%M')}.")
            await ctx.send(f"🗑️ Deleted **{movie_title}** scheduled on {discord_time_format(matches[0][2])}.")
            await ctx.invoke(self.bot.get_command("watchlist"))
            return

        # Case 3: multiple matches → ask user to pick
        msg_lines = [f"⚠️ Multiple entries found for **{movie_title}**:"]
        for idx, (watchlist_id, title, scheduled_time, scheduled_by) in enumerate(matches, start=1):
            user = ctx.guild.get_member(int(scheduled_by))
            name = user.display_name if user else "Unknown User"
            #Old Time Display Code: msg_lines.append(f"{idx}. {scheduled_time.strftime('%Y-%m-%d %H:%M')} (added by {name})")
            msg_lines.append(f"{idx}. {discord_time_format(scheduled_time)} (added by {name})")

        msg_lines.append("\nPlease reply with the number of the entry to delete (or `cancel`).")
        await ctx.send("\n".join(msg_lines))

        def check(m):
            return m.author == ctx.author and m.channel == ctx.channel

        try:
            response = await self.bot.wait_for("message", check=check, timeout=30.0)
        except Exception:
            await ctx.send("⏰ Timed out. No changes made.")
            return

        if response.content.lower() == "cancel":
            await ctx.send("❎ Delete canceled.")
            return

        try:
            choice = int(response.content)
        except ValueError:
            await ctx.send("⚠️ Invalid input. Please enter a number next time.")
            return

        if 1 <= choice <= len(matches):
            watchlist_id = matches[choice - 1][0]
            rows = delete_from_watchlist_by_id(watchlist_id)
            await ctx.send(f"🗑️ Deleted **{movie_title}** (entry #{choice}).")
            await ctx.invoke(self.bot.get_command("watchlist"))
        else:
            await ctx.send("⚠️ Invalid choice number.")

    @commands.command()
    async def welcome(self, ctx: commands.Context):
        embed = discord.Embed(
            title="Hi! I am ***movie*** night bot! 🎬 Here to help you with your ***movie*** night experience!",
            description="I can help you with things like reviewing past ***movies*** or submitting a movie recommendation. 🎬🍿 If you are ready, type ***!help*** to view my list of commands!",
            color=discord.Color.red()
        )
        await ctx.send(embed=embed)

    @commands.command(name="catalog")
    async def catalog(self, ctx: commands.Context, page: int = 1):
        movies, total_pages = get_movies_paginated(page, MOVIES_PER_PAGE)

        #remove print(movies)
        if not movies:
            await ctx.send(f"Page {page} does not exist. There are {total_pages} pages.")
            return

        msg_lines = [f"**Movie Catalog - Page {page}/{total_pages}**"]

        # Prepare list for schedule command (used later)
        catalog_results = []

        for i, movie in enumerate(movies, start=(page - 1) * MOVIES_PER_PAGE + 1):
            movie_title = movie[0]  # MovieName
            release_date = movie[1]  # ReleaseDate
            release_str = release_date.strftime("%Y-%m-%d") if release_date else "N/A"

            msg_lines.append(f"{i}. {movie_title} ({release_str})")

            catalog_results.append({
                "title": movie_title,
                "release_date": release_date,
                "id": str(i),  # optional ID, can replace with real DB ID if available
            })

        # Store results before sending message
        last_catalog_results[ctx.author.id] = catalog_results

        # Combine main message and follow-up instruction
        msg_lines.append(
            "\nUse `!schedule <movie_number> <time>` to schedule a movie night.\n"
            "Example: `!schedule 3 2025-10-20 19:30`"
        )

        text = "\n".join(msg_lines)
        # Optional safeguard against Discord’s 2000-character limit
        for chunk in [text[i:i + 1900] for i in range(0, len(text), 1900)]:
            await ctx.send(chunk)

    @commands.command(name="schedule")
    async def schedule(self, ctx: commands.Context, movie_number: int, *, time_str: str):
        guild_id = str(ctx.guild.id)
        user_id = str(ctx.author.id)

        if ctx.author.id not in last_catalog_results:
            await ctx.send("⚠️ You need to use the `!catalog` command before scheduling a movie.")
            return

        catalog = last_catalog_results[ctx.author.id]
        if movie_number < 1 or movie_number > len(catalog):
            await ctx.send("⚠️ Invalid movie number. Please use one from the catalog list.")
            return

        selected_movie = catalog[movie_number - 1]
        movie_title = selected_movie["title"]

        scheduled_time = parse_datetime_input(time_str)
        if not scheduled_time:
            await ctx.send(
                "⚠️ Invalid time format. Try examples like:\n"
                "`1/1/2025 7:00 PM` or `2025-01-01 19:00`."
            )
            return

        insert_into_watchlist(guild_id, user_id, movie_title, scheduled_time)

        await ctx.send(
            f"✅ **{movie_title}** scheduled for **{scheduled_time.strftime('%Y-%m-%d %H:%M')}** "
            f"by <@{ctx.author.id}>."
        )

    @commands.command(name="history")
    async def history(self, ctx: commands.Context, page: int = 1):
        """Shows paginated list of all past movie nights."""
        guild_id = str(ctx.guild.id)
        rows = get_watchlist_history(guild_id)

        if not rows:
            await ctx.send("📼 No movie history found yet. Host a few movie nights first!")
            return

        total_pages = (len(rows) - 1) // WATCHLIST_PER_PAGE + 1
        if page < 1 or page > total_pages:
            await ctx.send(f"⚠️ Page {page} does not exist. There are {total_pages} pages.")
            return

        start_idx = (page - 1) * WATCHLIST_PER_PAGE
        end_idx = start_idx + WATCHLIST_PER_PAGE
        page_rows = rows[start_idx:end_idx]

        msg_lines = [f"**🎞️ {ctx.guild.name}'s Movie History — Page {page}/{total_pages}:**"]
        results = []

        for idx, (watchlist_id, title, scheduled_time, scheduled_by) in enumerate(page_rows, start=start_idx + 1):
            time_str = scheduled_time.strftime("%Y-%m-%d %H:%M")
            user = ctx.guild.get_member(int(scheduled_by))
            name = user.display_name if user else "Unknown User"
            #old datetime code: msg_lines.append(f"{idx}. **{title}** — {time_str} (hosted by {name})")
            msg_lines.append(f"{idx}. **{title}** — {discord_time_format(scheduled_time)} (hosted by {name})")
            results.append({
                "id": watchlist_id,
                "title": title,
                "scheduled_time": scheduled_time,
                "scheduled_by": scheduled_by
            })

        last_watchlist_results[ctx.guild.id] = results

        msg_lines.append(
            "\nUse `!history <page>` to view more past movie nights."
        )
        await ctx.send("\n".join(msg_lines))
async def setup(bot):
    await bot.add_cog(MovieCommands(bot))