import streamlit as st
import pandas as pd
from datetime import datetime, timedelta
import plotly.express as px
from data_loader import fetch_asteroid_data, save_to_csv

# Налаштування зовнішнього вигляду сторінки
st.set_page_config(page_title="Аналізатор астероїдів", layout="wide")
st.title("☄️ Аналіз навколоземних астероїдів на основі NASA API")

# --- БІЧНА ПАНЕЛЬ НАЛАШТУВАНЬ ---
st.sidebar.header("Параметри вибору")
mode = st.sidebar.radio(
    "Оберіть період:",
    ("Попередні 7 днів", "Наступні 7 днів", "Власний діапазон дат")
)

today = datetime.today()

if mode == "Попередні 7 днів":
    start_date = today - timedelta(days=7)
    end_date = today
elif mode == "Наступні 7 днів":
    start_date = today
    end_date = today + timedelta(days=7)
else:
    start_date = st.sidebar.date_input("Початкова дата", today - timedelta(days=3))
    end_date = st.sidebar.date_input("Кінцева дата", today)

start_str = start_date.strftime("%Y-%m-%d")
end_str = end_date.strftime("%Y-%m-%d")

# Кнопка для старту завантаження
if st.sidebar.button("Завантажити дані"):
    with st.spinner("Очікуйте, йде збір даних з NASA..."):
        df = fetch_asteroid_data(start_str, end_str)
        if not df.empty:
            save_to_csv(df)
            st.success(f"Успішно завантажено! Знайдено об'єктів: {len(df)}")
        else:
            st.error("Дані відсутні або виникла помилка.")

# --- ВІДОБРАЖЕННЯ РЕЗУЛЬТАТІВ ---
try:
    df_loaded = pd.read_csv("asteroids.csv")

    # Секція ключових показників (Метрики)
    st.subheader("📊 Головні показники")

    total = len(df_loaded)
    hazardous = int(df_loaded["is_hazardous"].sum())

    # Знаходимо екстремальні значення через індекси
    closest_obj = df_loaded.loc[df_loaded["miss_distance_km"].idxmin()]
    biggest_obj = df_loaded.loc[df_loaded["diameter_avg_m"].idxmax()]
    fastest_obj = df_loaded.loc[df_loaded["velocity_kmh"].idxmax()]

    # Виводимо картки
    c1, c2, c3 = st.columns(3)
    c1.metric("Всього астероїдів", total)
    c2.metric("Небезпечних об'єктів", hazardous)
    c3.metric("Найближчий до Землі (км)", f"{closest_obj['miss_distance_km']:.1f}")

    c4, c5 = st.columns(2)
    c4.metric("Найбільший (сер. діаметр)", f"{biggest_obj['diameter_avg_m']:.1f} м ({biggest_obj['name']})")
    c5.metric("Найвища швидкість", f"{fastest_obj['velocity_kmh']:.1f} км/год ({fastest_obj['name']})")

    st.markdown("---")

    # Вивід таблиці
    st.subheader("📋 Таблиця з даними")
    st.dataframe(df_loaded)

    st.markdown("---")

    # Графіки (як вимагає ТЗ)
    st.subheader("📈 Візуальний аналіз")

    col_g1, col_g2 = st.columns(2)

    with col_g1:
        st.write("**Кількість об'єктів по днях**")
        df_daily = df_loaded.groupby("date").size().reset_index(name="Кількість")
        fig1 = px.bar(df_daily, x="date", y="Кількість", template="ggplot2")
        st.plotly_chart(fig1, use_container_width=True)

    with col_g2:
        st.write("**Співвідношення небезпечних об'єктів**")
        fig2 = px.pie(df_loaded, names="is_hazardous", hole=0.2)
        st.plotly_chart(fig2, use_container_width=True)

    st.write("**Залежність розміру астероїда від відстані прольоту**")
    fig3 = px.scatter(df_loaded, x="miss_distance_km", y="diameter_avg_m", color="is_hazardous", hover_name="name")
    st.plotly_chart(fig3, use_container_width=True)

except FileNotFoundError:
    st.info("Файлу 'asteroids.csv' ще немає. Будь ласка, натисніть кнопку 'Завантажити дані' на лівій панелі.")