# services/__init__.py
from __future__ import annotations
from bson import ObjectId
from db.init_db import get_db

def oid(s: str) -> ObjectId:
    return s if isinstance(s, ObjectId) else ObjectId(str(s))
