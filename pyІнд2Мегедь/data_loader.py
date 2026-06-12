import requests
import pandas as pd
from datetime import datetime, timedelta


# Функція для завантаження даних (бере до уваги обмеження NASA у 7 днів за запит)
def fetch_asteroid_data(start_date_str, end_date_str):
    api_url = "https://api.nasa.gov/neo/rest/v1/feed"
    api_key = "DEMO_KEY"  # Використовуємо навчальний ключ

    start_date = datetime.strptime(start_date_str, "%Y-%m-%d")
    end_date = datetime.strptime(end_date_str, "%Y-%m-%d")

    all_asteroids = []
    current_start = start_date

    # Цикл розбиває обраний проміжок на шматки по 7 днів, як просить викладач
    while current_start <= end_date:
        current_end = current_start + timedelta(days=6)
        if current_end > end_date:
            current_end = end_date

        params = {
            "start_date": current_start.strftime("%Y-%m-%d"),
            "end_date": current_end.strftime("%Y-%m-%d"),
            "api_key": api_key
        }

        try:
            response = requests.get(api_url, params=params)
            if response.status_code == 200:
                data = response.json()
                near_earth_objects = data.get("near_earth_objects", {})

                # Обробка вкладеного JSON
                for date_key in near_earth_objects:
                    for asteroid in near_earth_objects[date_key]:
                        name = asteroid.get("name")
                        is_hazardous = asteroid.get("is_potentially_hazardous_asteroid")

                        # Отримуємо діаметри в метрах
                        diam_dict = asteroid.get("estimated_diameter", {}).get("meters", {})
                        d_min = float(diam_dict.get("estimated_diameter_min", 0))
                        d_max = float(diam_dict.get("estimated_diameter_max", 0))
                        d_avg = (d_min + d_max) / 2  # Обчислюємо середній діаметр

                        # Швидкість та відстань зближення
                        approach_list = asteroid.get("close_approach_data", [])
                        velocity = 0.0
                        miss_distance = 0.0
                        orbiting_body = "Earth"

                        if approach_list:
                            app_data = approach_list[0]
                            velocity = float(app_data.get("relative_velocity", {}).get("kilometers_per_hour", 0))
                            miss_distance = float(app_data.get("miss_distance", {}).get("kilometers", 0))
                            orbiting_body = app_data.get("orbiting_body", "Earth")

                        # Формуємо словник для астероїда
                        asteroid_dict = {
                            "name": name,
                            "date": date_key,
                            "is_hazardous": is_hazardous,
                            "diameter_min_m": d_min,
                            "diameter_max_m": d_max,
                            "diameter_avg_m": d_avg,
                            "velocity_kmh": velocity,
                            "miss_distance_km": miss_distance,
                            "orbiting_body": orbiting_body
                        }
                        all_asteroids.append(asteroid_dict)
        except Exception as e:
            print(f"Помилка завантаження: {e}")

        # Крок до наступного тижня
        current_start = current_end + timedelta(days=1)

    # Створюємо фінальний датафрейм
    df = pd.DataFrame(all_asteroids)
    return df


# Функція для запису результату в файл asteroids.csv
def save_to_csv(df, filename="asteroids.csv"):
    if not df.empty:
        df.to_csv(filename, index=False, encoding="utf-8")
        return True
    return False