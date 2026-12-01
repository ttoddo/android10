import requests
from db import get_connection

YEARS = [2025, 2026, 2027]
COUNTRIES = ["RU", "US"]


def seed() -> None:
    conn = get_connection()
    cursor = conn.cursor()

    sql = """
        INSERT OR IGNORE INTO holidays (holiday_date, title, description, country_code)
        VALUES (?, ?, ?, ?)
    """

    added = 0
    for year in YEARS:
        for country in COUNTRIES:
            url = f"https://date.nager.at/api/v3/PublicHolidays/{year}/{country}"
            response = requests.get(url, timeout=15)
            response.raise_for_status()
            items = response.json()

            for item in items:
                holiday_date = item.get("date")
                local_name = item.get("localName") or item.get("name") or ""
                intl_name = item.get("name") or ""
                types = ", ".join(item.get("types") or [])

                if intl_name and intl_name != local_name:
                    description = f"Международное название: {intl_name}"
                else:
                    description = f"Тип: {types}" if types else "Праздничный день"

                cursor.execute(sql, (holiday_date, local_name, description, country))
                added += cursor.rowcount

    conn.commit()
    cursor.close()
    conn.close()
    print(f"Готово. Добавлено записей: {added}")


if __name__ == "__main__":
    seed()