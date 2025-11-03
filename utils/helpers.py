from datetime import datetime, timezone
from discord.ext import commands
import discord
from utils.sql_helper import is_bot_maintainer

BOT_MAINTAINER_ROLE = "MovieNightBotMaintainer"

def parse_datetime_input(time_str: str) -> datetime | None:
    """
    Try multiple datetime formats for user input.
    Accepts both U.S. (MM/DD/YYYY h:mm AM/PM) and ISO (YYYY-MM-DD HH:MM).
    Returns a datetime object or None if parsing fails.
    """
    formats = [
        "%m/%d/%Y %I:%M %p",   # 1/1/2025 7:00 PM
        "%m/%d/%Y %H:%M",      # 1/1/2025 19:00
        "%Y-%m-%d %H:%M",      # 2025-01-01 19:00
        "%Y-%m-%d %I:%M %p",   # 2025-01-01 7:00 PM
        "%Y-%m-%d",            # date only fallback
    ]
    for fmt in formats:
        try:
            return datetime.strptime(time_str.strip(), fmt)
        except ValueError:
            continue
    return None

def maintainer_only(allow_guild_owner=True):
    async def predicate(ctx: commands.Context):
        guild_id = ctx.guild.id
        role = discord.utils.get(ctx.guild.roles, name=BOT_MAINTAINER_ROLE)
        has_role = role in ctx.author.roles if role else False
        has_db_access = is_bot_maintainer(ctx.author.id, guild_id)

        # ✅ Always allow the guild owner (for bootstrap)
        if allow_guild_owner and ctx.author == ctx.guild.owner:
            return True

        if has_role or has_db_access:
            return True

        await ctx.send("🚫 You are not a maintainer for this server.")
        return False
    return commands.check(predicate)

def discord_time_format(dt: datetime, fmt: str = "f") -> str:
    """
    Returns a Discord timestamp string that shows local time for each user.
    Example output: <t:1704067200:f>
    fmt options:
      t - short time (7:00 PM)
      T - long time (7:00:00 PM)
      d - short date (01/01/2025)
      D - long date (January 1, 2025)
      f - short date/time (January 1, 2025 7:00 PM)
      F - long date/time (Wednesday, January 1, 2025 7:00 PM)
      R - relative time (in 2 hours / 3 days ago)
    """
    if not dt:
        return "N/A"
    # Ensure datetime is timezone-aware (use UTC)
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    timestamp = int(dt.timestamp())
    return f"<t:{timestamp}:{fmt}>"