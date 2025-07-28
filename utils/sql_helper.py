import pyodbc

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

#Movie Commands


#Favorite Movie Commands