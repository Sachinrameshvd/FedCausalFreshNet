from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Optional
from backend.db.database import SessionLocal, Item, get_all_items, add_item
from backend.core.causal_twin import run_causal_analysis, get_cleaning_advice
from backend.core.recipe_model import generator as recipe_generator

from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="FedCausalFresh Net API")

# Enable CORS - Broadest possible for local dev
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["*"],
)

class ItemCreate(BaseModel):
    name: str
    category: str
    vendor_type: str
    zone: str
    days_to_expiry: Optional[int] = None

@app.get("/")
def root():
    print("Backend reached: /")
    return {"message": "FedCausalFresh Net API is running locally"}

@app.get("/items")
def read_items():
    print("Backend reached: /items")
    return get_all_items()

@app.post("/items")
def create_item(item: ItemCreate):
    return add_item(item.name, item.category, item.vendor_type, item.zone, item.days_to_expiry)

@app.get("/predict/{item_id}")
def predict_spoilage(item_id: int, target_zone: str):
    db = SessionLocal()
    item = db.query(Item).filter(Item.id == item_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Item not found")
    
    effect = run_causal_analysis(item.name, target_zone)
    advice = get_cleaning_advice(item.vendor_type, item.category)
    
    return {
        "item": item.name,
        "prediction": effect,
        "cleaning_advice": advice
    }

@app.post("/items/{item_id}/refresh")
def refresh_status(item_id: int):
    from backend.db.database import update_item_status
    update_item_status(item_id)
    return {"status": "updated"}

@app.post("/generate-recipes")
def generate_recipes(inventory: List[dict]):
    recipes = recipe_generator.generate(inventory)
    return {"recipes": recipes}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
