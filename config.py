import os
from dataclasses import dataclass
from dotenv import load_dotenv

load_dotenv()


@dataclass(frozen=True)
class Config:
    bot_token: str
    db_path: str
    page_size: int = 5


def load_config() -> Config:
    token = os.getenv("BOT_TOKEN", "").strip()
    if not token:
        raise ValueError("BOT_TOKEN is not set! Add it to .env or Railway Variables.")
    db_path = os.getenv("DB_PATH", "watchlist.db").strip() or "watchlist.db"
    return Config(bot_token=token, db_path=db_path)
