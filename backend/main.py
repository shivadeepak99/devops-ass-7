import os
from fastapi import FastAPI
from pymongo import MongoClient
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Environment variables
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = int(os.getenv("DB_PORT", 27017))
DB_NAME = os.getenv("DB_NAME", "three_tier")
DB_USER = os.getenv("DB_USER", "admin")
DB_PASSWORD = os.getenv("DB_PASSWORD", "password123")
MONGO_URI = os.getenv("MONGO_URI")

# Support both direct URI (Kubernetes) and component variables (Docker Compose).
if MONGO_URI:
    connection_string = MONGO_URI
elif DB_USER and DB_PASSWORD:
    connection_string = f"mongodb://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/"
else:
    connection_string = f"mongodb://{DB_HOST}:{DB_PORT}/"

client = MongoClient(connection_string)
db = client[DB_NAME]
collection = db["items"]

class Item(BaseModel):
    name: str
    value: str


@app.get("/")
def health_check():
    return {"message": "Backend service is running"}

@app.post("/create")
def create_item(item: Item):
    try:
        collection.insert_one(item.dict())
        return {"message": "Item created successfully", "data": item.dict()}
    except Exception as e:
        return {"error": str(e)}

@app.get("/read")
def read_items():
    try:
        data = list(collection.find({}, {"_id": 0}))
        return {"data": data}
    except Exception as e:
        return {"error": str(e)}

@app.put("/update")
def update_item(name: str, value: str):
    try:
        collection.update_one({"name": name}, {"$set": {"value": value}})
        return {"message": "Item updated successfully"}
    except Exception as e:
        return {"error": str(e)}

@app.delete("/delete")
def delete_item(name: str):
    try:
        collection.delete_one({"name": name})
        return {"message": "Item deleted successfully"}
    except Exception as e:
        return {"error": str(e)}