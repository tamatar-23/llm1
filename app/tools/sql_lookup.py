def execute_sql(query: str, db_session) -> dict:
    try:
        from sqlalchemy import text
        result = db_session.execute(text(query))
        rows = [dict(row._mapping) for row in result]
        return {"status": "success", "rows": rows[:100]} # Limit rows
    except Exception as e:
        return {"status": "error", "error": str(e)}
