from pymongo import MongoClient
from config import config

def get_mongo_client():
    return MongoClient(config["mongodb"]["uri"])

def get_database():
    client = get_mongo_client()
    return client[config["mongodb"]["database"]]
