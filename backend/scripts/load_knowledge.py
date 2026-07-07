"""
批量导入知识库文档

用法:
    python scripts/load_knowledge.py "D:\教育服务\知识库"
"""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from app.db.base import SessionLocal
from app.services.knowledge_service import import_knowledge_from_dir


def main():
    dir_path = sys.argv[1] if len(sys.argv) > 1 else r"D:\教育服务\知识库"
    if not os.path.isdir(dir_path):
        print(f"错误: 目录不存在: {dir_path}")
        sys.exit(1)

    db = SessionLocal()
    try:
        result = import_knowledge_from_dir(dir_path, db)
        print(f"导入完成!")
        print(f"  文档数: {result['total_docs']}")
        print(f"  片段数: {result['total_chunks']}")
        for d in result["docs"]:
            print(f"  - [{d['category']}] {d['doc_name']}: {d['chunks']} 片段")
    finally:
        db.close()


if __name__ == "__main__":
    main()
