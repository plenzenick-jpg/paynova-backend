from app.core.config import settings
from sqlalchemy import create_engine, text

engine = create_engine(settings.database_url)

with engine.connect() as conn:
    print("DATABASE:", conn.execute(text("SELECT current_database()")).scalar())
    print("SCHEMA:", conn.execute(text("SELECT current_schema()")).scalar())

    columns = conn.execute(
        text(
            """
            SELECT column_name
            FROM information_schema.columns
            WHERE table_schema = 'public'
              AND table_name = 'investments'
            ORDER BY ordinal_position
            """
        )
    ).fetchall()

    print("INVESTMENTS COLUMNS:")
    for column in columns:
        print(" -", column[0])
