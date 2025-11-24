from fastapi import FastAPI
from pydantic import BaseModel
from db import products_collection
from bson import ObjectId
from fastapi import HTTPException

app = FastAPI()


@app.get("/")
async def root():
    return {"message": "Hello World boom"}

# ----- Modelos -----

# Modelo de salida (lo que devuelve Mongo)
class Product(BaseModel):
    id: str
    name: str
    sku: str
    price: float

# Modelo de entrada (lo que envia el cliente)
class ProductCreate(BaseModel):
    name: str
    sku: str
    price: float

# --- Helpers ---
def product_to_json(doc):
    return {
        "id": str(doc["_id"]),   # ObjectId → string
        "name": doc["name"],
        "sku": doc["sku"],
        "price": doc["price"]
    }

# --- Rutas ---
@app.get("/products")
def list_products():
    docs = products_collection.find()
    return [product_to_json(d) for d in docs]

@app.post("/products", response_model=Product)
def create_product(product: ProductCreate):
    product_dict = product.dict()
    result = products_collection.insert_one(product_dict)
    return Product(
        id=str(result.inserted_id),
        **product_dict
    )
    
@app.get("/products/{product_id}", response_model=Product)
def get_product(product_id: str):
    try:
        oid = ObjectId(product_id)
    except:
        raise HTTPException(status_code=400, detail="Invalid product ID")

    doc = products_collection.find_one({"_id": oid})

    if not doc:
        raise HTTPException(status_code=404, detail="Product not found")

    return Product(**product_to_json(doc))

@app.delete("/products/{product_id}")
def delete_product(product_id: str):
    try:
        oid = ObjectId(product_id)
    except:
        raise HTTPException(status_code=400, detail="Invalid product ID")

    result = products_collection.delete_one({"_id": oid})

    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Product not found")

    return {"message": "Product deleted successfully"}

@app.put("/products/{product_id}", response_model=Product)
def update_product(product_id: str, product: ProductCreate):
    try:
        oid = ObjectId(product_id)
    except:
        raise HTTPException(status_code=400, detail="Invalid product ID")

    update_result = products_collection.update_one(
        {"_id": oid},
        {"$set": product.dict()}
    )

    if update_result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Product not found")

    # Obtener documento actualizado
    updated_doc = products_collection.find_one({"_id": oid})
    return Product(**product_to_json(updated_doc))