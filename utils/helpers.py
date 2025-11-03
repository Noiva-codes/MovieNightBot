from datetime import datetime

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