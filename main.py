from datetime import date as dt_date
from typing import Optional
from fastapi import FastAPI, HTTPException, Query
from db import get_connection

app = FastAPI(title="Holiday Calendar API")


@app.get("/api/holidays")
def get_holidays(
    date: Optional[str] = Query(default=None, description="Дата в формате YYYY-MM-DD"),
    country: Optional[str] = Query(default=None, description="Код страны, например RU"),
):
    target_date = date or dt_date.today().isoformat()

    try:
        conn = get_connection()
        cursor = conn.cursor()

        if country:
            cursor.execute(
                """
                SELECT id, holiday_date, title, description, country_code
                FROM holidays
                WHERE holiday_date = ? AND country_code = ?
                ORDER BY id ASC
                """,
                (target_date, country.upper()),
            )
        else:
            cursor.execute(
                """
                SELECT id, holiday_date, title, description, country_code
                FROM holidays
                WHERE holiday_date = ?
                ORDER BY id ASC
                """,
                (target_date,),
            )

        rows = [dict(row) for row in cursor.fetchall()]
        cursor.close()
        conn.close()
        return {"date": target_date, "holidays": rows}
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Ошибка сервера: {exc}")