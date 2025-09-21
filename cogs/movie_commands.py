import discord
from discord.ext import commands
from cogs import getTMDBAPIKey
import tmdbsimple as tmdb
from utils.sql_helper import insert_movie_if_not_exists, get_movies_paginated

# Class Definitions and Variables

#Session store technique for in-memory caching per-user.
# Definition {(guild_id, user_id): [search results]}
user_search_results = {}

# Constant value that changes how many movies per !catalog
# query will be shown. Recommended to stay at 10.
MOVIES_PER_PAGE = 10
class MovieCommands(commands.Cog):
    def __init__(self, bot):
        print("MovieCommands Cog initialized")
        self.bot = bot
        self.tmdbapikey = getTMDBAPIKey()

# Events

#Commands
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

        #TODO Pagination for going from page to page
        search = tmdb.Search()
        response= search.movie(query=title)
        results = response.get("results", [])

        if not results:
            await ctx.send(f"No movies found for **{title}**")
            return

        # Build the embed
        embed = discord.Embed(
            title=f"🎬 Search results for: {title}",
            color=discord.Color.blue()
        )
        embed.set_footer(text="Use !pick <number> to choose a movie. Movie results provided by the TMDB API.")

        # Save results for this user in this guild
        user_search_results[(ctx.guild.id, ctx.author.id)] = results[:10]

        for idx, movie in enumerate(results[:10], start=1):
            movie_title = movie.get("title", "Unknown Title")
            release_date = movie.get("release_date", "N/A")
            overview = movie.get ("overview", "No description available.")
            overview_short = (overview[:200] + "...") if len(overview) > 200 else overview

            embed.add_field(
                name=f"{idx}. {movie_title} ({release_date})",
                value=overview_short,
                inline=False
            )
        await ctx.send(embed=embed)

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

    #This command is for listing all the movies that have been added to the movie watchlist
    #TODO: Special print function that prints out dates along with the movie title.
    @commands.command()
    async def watchlist(self, ctx: commands.Context):
        await ctx.send(f"This command is working.")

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

        print(movies)
        if not movies:
            await ctx.send(f"Page {page} does not exist. There are {total_pages} pages.")
            return

        msg = f"**Movie Catalog - Page {page}/{total_pages}**\n"
        for i, movie in enumerate(movies, start=(page - 1) * MOVIES_PER_PAGE + 1):
            movie_title = movie[0]  # MovieName
            release_date = movie[1]  # ReleaseDate
            release_str = release_date.strftime("%Y-%m-%d") if release_date else "N/A"
            msg += f"{i}. {movie_title} ({release_str})\n"

        await ctx.send(msg)

async def setup(bot):
    await bot.add_cog(MovieCommands(bot))