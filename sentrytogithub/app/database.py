from pymongo import AsyncMongoClient

from .config import Config


client = AsyncMongoClient(Config.DATABASE_URI)
database = client[Config.DATABASE_NAME]
