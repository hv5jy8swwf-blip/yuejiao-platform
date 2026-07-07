"""Add agent_type and is_public columns"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from sqlalchemy import text
from app.db.base import engine


def run():
    with engine.connect() as conn:
        tables = [row[0] for row in conn.execute(text("SHOW TABLES")).fetchall()]

        if "chat_session" in tables:
            cols = [row[0] for row in conn.execute(text("SHOW COLUMNS FROM chat_session")).fetchall()]
            if "agent_type" not in cols:
                conn.execute(text("ALTER TABLE chat_session ADD COLUMN agent_type VARCHAR(50) DEFAULT 'customer_service' COMMENT 'Agent类型'"))
                print("+ Added agent_type to chat_session")

        if "chat_knowledge_doc" in tables:
            cols = [row[0] for row in conn.execute(text("SHOW COLUMNS FROM chat_knowledge_doc")).fetchall()]
            if "is_public" not in cols:
                conn.execute(text("ALTER TABLE chat_knowledge_doc ADD COLUMN is_public SMALLINT DEFAULT 1 COMMENT '是否公开：1公开/0内部'"))
                print("+ Added is_public to chat_knowledge_doc")

        conn.commit()
    print("Migration complete")


if __name__ == "__main__":
    run()
