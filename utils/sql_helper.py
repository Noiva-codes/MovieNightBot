#User Commands
def add_user(conn, name, discord_id, is_subscribed, guild_id):
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO Users (Name, DiscordID, IsSubscribed, GuildID)
        VALUES (?, ?, ?, ?)
    """, (name, discord_id, is_subscribed, guild_id))
    conn.commit()

def user_exists(conn, discord_id):
    cursor = conn.cursor()
    cursor.execute(""" SELECT 1 FROM Users WHERE DiscordID = ?
    """, discord_id)
    result = cursor.fetchone()
    return result is not None

def is_user_subscribed(conn, user_id):
    cursor = conn.cursor()
    cursor.execute("SELECT IsSubscribed FROM users WHERE DiscordID = ?", user_id)
    row = cursor.fetchone()
    return row and row[0] == 1

def set_user_subscribed(conn, user_id, subscribed=True):
    cursor = conn.cursor()
    cursor.execute("""
        UPDATE users
        SET IsSubscribed = ?
        WHERE DiscordID = ?
    """, (1 if subscribed else 0, user_id))
    conn.commit()

#Movie Commands


#Favorite Movie Commands