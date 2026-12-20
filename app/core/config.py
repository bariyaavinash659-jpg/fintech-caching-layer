import os
from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")
REDIS_URL = os.getenv("REDIS_URL", "redis://127.0.0.1:6379/0")
CACHE_TTL = int(os.getenv("CACHE_TTL", "300"))
APP_NAME = os.getenv("APP_NAME", "FinTech Caching Layer")