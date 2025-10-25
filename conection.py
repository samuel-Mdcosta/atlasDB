# ...existing code...
import os
import logging
from dotenv import load_dotenv
from pymongo import MongoClient
from pymongo.server_api import ServerApi
from typing import List, Optional

load_dotenv()

def get_mongo_collection():
    mongo_url = os.getenv("MONGO_URL")
    mongo_name = os.getenv("MONGO_NAME")
    mongo_collection_name = os.getenv("MONGO_COLLECTION")

    if not all([mongo_url, mongo_name, mongo_collection_name]):
        logging.error("Missing one of MONGO_URL / MONGO_NAME / MONGO_COLLECTION in environment")
        return None

    try:
        client = MongoClient(mongo_url, server_api=ServerApi("1"))
        client.admin.command("ping")
        db = client[mongo_name]
        return db[mongo_collection_name]
    except Exception as e:
        logging.error(f"MongoDB connection error: {e}")
        return None

#conecta ao banco
client=MongoClient(os.getenv("MONGO_URL"), server_api=ServerApi("1"))
db=client[os.getenv("MONGO_NAME")]
collection=db[os.getenv("MONGO_COLLECTION")]
    
def create_obj(doc_name: str, chunk_id: int, text: str, embedding: list[float]) -> dict:
    return {
        "doc_name": doc_name,
        "chunk_id": chunk_id,
        "text": text,
        "embedding": embedding
    }

def insert_objs(collection, data: dict) -> str | None:
    #verifica se o objeto da colecao e valido
    if collection is None:
        logging.error("Collection unavailable for insertion.")
        return None
    try:
        res = collection.insert_many(data, ordered=False)
        return [str(_id) for _id in res.inserted_ids]
    except Exception as e:
        logging.error(f"Error inserting many objects: {e}")
        return None

def get_embedding_documents(doc_name: str) -> List[dict]:
    collection = get_mongo_collection()
    if collection is None:
        logging.error("Collection unavailable for embedding query.")
        return []
    cursor = collection.find({"doc_name": doc_name}).sort("chunk_id", 1)
    return list(cursor)

def get_all_document_names() -> List[str]:
    collection = get_mongo_collection()
    if collection is None:
        logging.error("Collection unavailable to list document names.")
        return []
    return collection.distinct("doc_name")

insert_objs = insert_objs(collection, data=[
    {"doc_name": "teste", "chunk_id": 1, "text": "esse e um teste para ver se tudo roda", "embedding": [0.1, 0.2, 0.3]}
])

if insert_objs:
    print(f"Documento inserido com ID: {insert_objs}")
else:
    print("Falha ao inserir o documento.")