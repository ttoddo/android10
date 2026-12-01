import re
from datetime import date as dt_date
from typing import Optional
from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel, Field
from db import get_connection

app = FastAPI(title="Holiday Calendar API")

DATE_PATTERN = re.compile(r"^\d{4}-\d{2}-\d{2}$")


class HolidayCreate(BaseModel):
    holiday_date: str = Field(..., description="Дата в формате YYYY-MM-DD")
    title: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = Field(default="Пользовательский праздник")
    country_code: Optional[str] = Field(default="CUSTOM", max_length=8)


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
                ORDER BY id DESC
                """,
                (target_date, country.upper()),
            )
        else:
            cursor.execute(
                """
                SELECT id, holiday_date, title, description, country_code
                FROM holidays
                WHERE holiday_date = ?
                ORDER BY id DESC
                """,
                (target_date,),
            )

        rows = [dict(row) for row in cursor.fetchall()]
        cursor.close()
        conn.close()
        return {"date": target_date, "holidays": rows}
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Ошибка сервера: {exc}")


@app.post("/api/holidays", status_code=201)
def create_holiday(payload: HolidayCreate):
    if not DATE_PATTERN.match(payload.holiday_date):
        raise HTTPException(status_code=400, detail="Дата должна быть в формате YYYY-MM-DD")

    clean_title = payload.title.strip()
    if not clean_title:
        raise HTTPException(status_code=400, detail="Название праздника не может быть пустым")

    clean_desc = (payload.description or "").strip() or "Пользовательский праздник"
    clean_country = (payload.country_code or "CUSTOM").strip().upper() or "CUSTOM"

    try:
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute(
            """
            INSERT OR IGNORE INTO holidays (holiday_date, title, description, country_code)
            VALUES (?, ?, ?, ?)
            """,
            (payload.holiday_date, clean_title, clean_desc, clean_country),
        )
        conn.commit()

        cursor.execute(
            """
            SELECT id, holiday_date, title, description, country_code
            FROM holidays
            WHERE holiday_date = ? AND title = ? AND country_code = ?
            """,
            (payload.holiday_date, clean_title, clean_country),
        )
        row = cursor.fetchone()
        cursor.close()
        conn.close()

        return {"status": "ok", "holiday": dict(row) if row else None}
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Ошибка при сохранении: {exc}")