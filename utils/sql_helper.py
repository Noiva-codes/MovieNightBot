from cogs import getSQLConnection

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

#Favorite Movie Commands