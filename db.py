from pymongo import MongoClient

MONGO_HOST = "172.31.25.100"  # <-- IP PRIVADA de la instancia donde está Mongo
MONGO_PORT = 27017
MONGO_DB = "provesi"
COLLECTION_NAME = "products"

MONGO_URI = f"mongodb://{MONGO_HOST}:{MONGO_PORT}"

client = MongoClient(MONGO_URI)
db = client[MONGO_DB]
products_collection = db[COLLECTION_NAME]
