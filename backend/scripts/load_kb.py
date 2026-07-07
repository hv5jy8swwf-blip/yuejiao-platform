"""Simple knowledge base import script"""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from app.services.knowledge_service import import_knowledge_from_dir
from app.db.base import SessionLocal

dir_path = sys.argv[1] if len(sys.argv) > 1 else r"D:\教育服务\知识库"
print(f"Importing from: {dir_path}")
db = SessionLocal()
try:
    result = import_knowledge_from_dir(dir_path, db)
    print("OK -", result)
finally:
    db.close()
