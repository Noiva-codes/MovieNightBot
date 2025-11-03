from datetime import datetime

from cogs import getSQLConnection
import math

#User Commands
def add_user(name, discord_id, is_subscribed, guild_id):
    conn = getSQLConnection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO Users (Name, DiscordID, IsSubscribed, GuildID)
        VALUES (?, ?, ?, ?)
    """, (name, discord_id, is_subscribed, guild_id))
    conn.commit()
    cursor.close()
    conn.close()

def user_exists(discord_id):
    conn = getSQLConnection()
    cursor = conn.cursor()
    cursor.execute(""" SELECT 1 FROM Users WHERE DiscordID = ?
    """, discord_id)
    result = cursor.fetchone()
    cursor.close()
    conn.close()
    return result is not None

def is_user_subscribed(user_id):
    conn = getSQLConnection()
    cursor = conn.cursor()
    cursor.execute("SELECT IsSubscribed FROM users WHERE DiscordID = ?", user_id)
    row = cursor.fetchone()
    cursor.close()
    conn.close()
    return row and row[0] == 1

def set_user_subscribed(user_id, subscribed=True):
    conn = getSQLConnection()
    cursor = conn.cursor()
    cursor.execute("""
        UPDATE users
        SET IsSubscribed = ?
        WHERE DiscordID = ?
    """, (1 if subscribed else 0, user_id))
    conn.commit()
    cursor.close()
    conn.close()

#Movie Commands
def insert_movie_if_not_exists(tmdb_id: int, title: str, discordid: int, release_date: str | None) -> tuple[bool, str]:
    """
    Inserts a movie into the Movies table if it does not already exist.
    Returns (success, message).

    success = True if inserted, False otherwise
    message = human-readable response
    """
    conn = getSQLConnection()
    cursor = conn.cursor()

    try:
        # Check if movie already exists (by TMDB_Id)
        cursor.execute("""
                       SELECT COUNT(*)
                       FROM Movies
                       WHERE tmdb_id = ?
                       """, tmdb_id)
        exists = cursor.fetchone()[0]

        if exists > 0:
            return (False, f"⚠️ **{title}** ({release_date}) already exists in the database. Please try picking a"
                           f"different movie.")

        # Insert new record
        cursor.execute("""
                       INSERT INTO Movies (TMDB_ID, Title, ReleaseDate, CreatedBy)
                       VALUES (?, ?, ?, ?)
                       """, (tmdb_id, title, release_date, discordid))
        conn.commit()
        return (True, f"✅ Added **{title}** ({release_date}) to the database! Continue picking movies with the \n"
                      f"!pick command or search for different movies!")

    except Exception as e:
        return (False, f"⚠️ Database error: {e}")
    finally:
        cursor.close()
        conn.close()

def get_total_movies():
    """Returns the total number of movies in the database."""
    conn = getSQLConnection()
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT COUNT(*) FROM Movies")
        total_movies = cursor.fetchone()[0]
    finally:
        cursor.close()
        conn.close()
    return total_movies

def insert_into_watchlist(guild_id: int, user_id: int, movie_title: str, scheduled_time: datetime):
    conn = getSQLConnection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            """
            INSERT INTO Watchlist (GuildID, MovieTitle, ScheduledTime, ScheduledBy)
            VALUES (?, ?, ?, ?)
            """,
            (guild_id, movie_title, scheduled_time, user_id),
        )
        conn.commit()
    finally:
        cursor.close()
        conn.close()

def get_upcoming_watchlist(guild_id: str):
    conn = getSQLConnection()
    cursor = conn.cursor()

    with conn.cursor() as cursor:
        cursor.execute("""
                SELECT WatchlistID, MovieTitle, ScheduledTime, ScheduledBy
                FROM Watchlist
                WHERE GuildID = ? and ScheduledTime >= GETDATE()
                ORDER BY ScheduledTime ASC
            """, (guild_id,))
        return cursor.fetchall()

def delete_from_watchlist(guild_id: str, movie_title: str) -> int:
    conn = getSQLConnection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            """
            DELETE FROM Watchlist
            WHERE GuildID = ? AND MovieTitle = ? AND ScheduledTime >= GETDATE()
            """,
            (guild_id, movie_title),
        )
        rows = cursor.rowcount
        conn.commit()
        return rows
    finally:
        cursor.close()
        conn.close()

def delete_from_watchlist_by_id(watchlist_id: int) -> int:
    conn = getSQLConnection()
    cursor = conn.cursor()
    try:
        cursor.execute("DELETE FROM Watchlist WHERE WatchlistID = ?", (watchlist_id,))
        rows = cursor.rowcount
        conn.commit()
        return rows
    finally:
        cursor.close()
        conn.close()

def reschedule_watchlist_entry(guild_id: str, movie_title: str, new_time: datetime) -> int:
    conn = getSQLConnection()
    cursor = conn.cursor()
    try:
        cursor.execute("""
            UPDATE Watchlist
            SET ScheduledTime = ?
            WHERE GuildID = ? AND MovieTitle = ?
        """, (new_time, guild_id, movie_title))
        rows = cursor.rowcount
        conn.commit()
        return rows
    finally:
        cursor.close()
        conn.close()

def get_movies_paginated(page: int, movies_per_page: int = 10):
    """
    Returns a list of movies for a specific page along with total pages.
    Each movie is a tuple: (Title, ReleaseDate)
    """
    total_movies = get_total_movies()
    total_pages = max(1, math.ceil(total_movies / movies_per_page))

    if page < 1 or page > total_pages:
        return [], total_pages  # Empty list if page invalid

    offset = (page - 1) * movies_per_page

    conn = getSQLConnection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            "SELECT Title, ReleaseDate FROM Movies ORDER BY Title "
            "OFFSET ? ROWS FETCH NEXT ? ROWS ONLY",
            offset,
            movies_per_page
        )
        movies = cursor.fetchall()
    finally:
        cursor.close()
        conn.close()

    return movies, total_pages

def get_watchlist_entries_by_title(guild_id: str, movie_title: str):
    """Return upcoming rows (ScheduledTime >= now) matching a movie title for this guild."""
    conn = getSQLConnection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            """
            SELECT WatchlistID, MovieTitle, ScheduledTime, ScheduledBy
            FROM Watchlist
            WHERE GuildID = ? AND MovieTitle = ? AND ScheduledTime >= GETDATE()
            ORDER BY ScheduledTime ASC
            """,
            (guild_id, movie_title),
        )
        return cursor.fetchall()
    finally:
        cursor.close()
        conn.close()

def reschedule_watchlist_by_id(watchlist_id: int, new_time: datetime) -> int:
    conn = getSQLConnection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            "UPDATE Watchlist SET ScheduledTime = ? WHERE WatchlistID = ?",
            (new_time, watchlist_id),
        )
        rows = cursor.rowcount
        conn.commit()
        return rows
    finally:
        cursor.close()
        conn.close()

def get_watchlist_history(guild_id: str):
    """Return all past movies for this guild (ScheduledTime < now)."""
    conn = getSQLConnection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            """
            SELECT WatchlistID, MovieTitle, ScheduledTime, ScheduledBy
            FROM Watchlist
            WHERE GuildID = ? AND ScheduledTime < GETDATE()
            ORDER BY ScheduledTime DESC
            """,
            (guild_id,),
        )
        return cursor.fetchall()
    finally:
        cursor.close()
        conn.close()

def is_bot_maintainer(discord_id: int, guild_id: int) -> bool:
    """True if the user is a maintainer for this guild."""
    conn = getSQLConnection()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT 1 FROM BotMaintainers WHERE DiscordID = ? AND GuildID = ?",
        (discord_id, guild_id),
    )
    result = cursor.fetchone()
    cursor.close()
    conn.close()
    return result is not None


def add_bot_maintainer(discord_id: int, guild_id: int, added_by: int | None = None):
    """Register a user as maintainer for a specific guild."""
    conn = getSQLConnection()
    cursor = conn.cursor()
    cursor.execute(
        """
        IF NOT EXISTS (SELECT 1 FROM BotMaintainers WHERE DiscordID = ? AND GuildID = ?)
            INSERT INTO BotMaintainers (DiscordID, GuildID, AddedBy)
            VALUES (?, ?, ?)
        """,
        (discord_id, guild_id, discord_id, guild_id, added_by),
    )
    conn.commit()
    cursor.close()
    conn.close()


def remove_bot_maintainer(discord_id: int, guild_id: int):
    """Remove a maintainer for a specific guild."""
    conn = getSQLConnection()
    cursor = conn.cursor()
    cursor.execute(
        "DELETE FROM BotMaintainers WHERE DiscordID = ? AND GuildID = ?",
        (discord_id, guild_id),
    )
    conn.commit()
    cursor.close()
    conn.close()

def list_bot_maintainer(guild_id: int):
    conn = getSQLConnection()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT DiscordID FROM BotMaintainers WHERE GuildID = ?",
        guild_id,
    )
    rows = cursor.fetchall()
    cursor.close()
    conn.close()
    return rows

def dbtest():
    conn = getSQLConnection()
    cursor = conn.cursor()
    cursor.execute("SELECT GETDATE()")
    result = cursor.fetchone()
    
    return result