from datetime import datetime
import pytz

def antananarivo_time_tool(user_question: str, parent_span=None) -> str:
    tz = pytz.timezone("Indian/Antananarivo")
    now = datetime.now(tz)
    return (
        f"Il est actuellement {now:%H:%M:%S} "
        f"à Antananarivo le {now:%d/%m/%Y}."
    )

