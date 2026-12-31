import json
from datetime import datetime
from pathlib import Path
from typing import List, Optional

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

app = FastAPI(title="BHX Catalog API", version="1.0.0")

# Cho phép gọi từ app iOS / LAN nội bộ
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

DATA_FILE = Path(__file__).parent / "catalog.json"

DEFAULT_ITEMS = [
    {
        "name": "Thịt ba rọi heo",
        "unit": "kg",
        "price": 145000,
        "category": "Thịt, cá, trứng, hải sản",
        "source": "bachhoaxanh.com",
    },
    {
        "name": "Ức gà phi lê tươi",
        "unit": "kg",
        "price": 89000,
        "category": "Thịt, cá, trứng, hải sản",
        "source": "bachhoaxanh.com",
    },
    {
        "name": "Trứng gà tươi hộp 10 quả",
        "unit": "hộp",
        "price": 32000,
        "category": "Thịt, cá, trứng, hải sản",
        "source": "bachhoaxanh.com",
    },
    {
        "name": "Rau cải ngọt",
        "unit": "gói 500g",
        "price": 14000,
        "category": "Rau, củ, nấm, trái cây",
        "source": "bachhoaxanh.com",
    },
    {
        "name": "Cà chua Đà Lạt",
        "unit": "kg",
        "price": 28000,
        "category": "Rau, củ, nấm, trái cây",
        "source": "bachhoaxanh.com",
    },
    {
        "name": "Sữa tươi Vinamilk 100% không đường",
        "unit": "lốc 4 hộp",
        "price": 33000,
        "category": "Sữa các loại",
        "source": "bachhoaxanh.com",
    },
    {
        "name": "Nước suối Aquafina 500ml",
        "unit": "chai",
        "price": 5000,
        "category": "Bia, nước ngọt, đồ uống",
        "source": "bachhoaxanh.com",
    },
    {
        "name": "Mì Hảo Hảo tôm chua cay",
        "unit": "gói",
        "price": 4500,
        "category": "Mì, miến, cháo, phở",
        "source": "bachhoaxanh.com",
    },
    {
        "name": "Nước mắm Nam Ngư 750ml",
        "unit": "chai",
        "price": 46000,
        "category": "Dầu ăn, nước chấm, gia vị",
        "source": "bachhoaxanh.com",
    },
    {
        "name": "Dầu ăn Neptune Light 1L",
        "unit": "chai",
        "price": 54000,
        "category": "Dầu ăn, nước chấm, gia vị",
        "source": "bachhoaxanh.com",
    },
    {
        "name": "Gạo thơm ST25 túi 5kg",
        "unit": "túi",
        "price": 165000,
        "category": "Gạo, bột, đồ khô",
        "source": "bachhoaxanh.com",
    },
    {
        "name": "Nước rửa chén Sunlight chanh 3.6kg",
        "unit": "can",
        "price": 98000,
        "category": "Vệ sinh nhà cửa",
        "source": "bachhoaxanh.com",
    },
]


class CatalogItem(BaseModel):
    name: str
    unit: str
    price: float
    category: str
    source: Optional[str] = "bachhoaxanh.com"


class CatalogResponse(BaseModel):
    updatedAt: str
    source: str
    items: List[CatalogItem]


def load_items() -> List[dict]:
    if not DATA_FILE.exists():
        save_items(DEFAULT_ITEMS)
        return DEFAULT_ITEMS
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def save_items(items: List[dict]) -> None:
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(items, f, ensure_ascii=False, indent=2)


@app.get("/")
def root():
    return {"status": "ok", "endpoint": "/api/bhx-catalog"}


@app.get("/api/bhx-catalog", response_model=CatalogResponse)
def get_bhx_catalog():
    items = load_items()
    return CatalogResponse(
        updatedAt=datetime.now().strftime("%d/%m/%Y %H:%M"),
        source="Bách Hóa Xanh",
        items=items,
    )


@app.post("/api/bhx-catalog/item", response_model=CatalogResponse)
def upsert_catalog_item(new_item: CatalogItem):
    items = load_items()
    updated = False
    for idx, item in enumerate(items):
        if item["name"].strip().lower() == new_item.name.strip().lower():
            items[idx] = new_item.dict()
            updated = True
            break
    if not updated:
        items.append(new_item.dict())

    save_items(items)
    return CatalogResponse(
        updatedAt=datetime.now().strftime("%d/%m/%Y %H:%M"),
        source="Bách Hóa Xanh",
        items=items,
    )


import os

if __name__ == "__main__":
    import uvicorn
    port = int(os.environ.get("PORT", 8000))
    uvicorn.run(app, host="0.0.0.0", port=port)
