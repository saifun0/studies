# %% [markdown]
# <div class="title-page">
#
# МИНИСТЕРСТВО НАУКИ И ВЫСШЕГО ОБРАЗОВАНИЯ РОССИЙСКОЙ ФЕДЕРАЦИИ<br>
# Федеральное государственное автономное образовательное учреждение высшего образования<br>
# «СЕВЕРО-КАВКАЗСКИЙ ФЕДЕРАЛЬНЫЙ УНИВЕРСИТЕТ»<br>
# Институт перспективной инженерии<br>
# Департамент цифровых, робототехнических систем и электроники<br>
# Межинститутская базовая кафедра
#
# <br><br>
#
# **ОТЧЁТ ПО ПРАКТИЧЕСКОМУ ЗАНЯТИЮ № 4**<br>
# Тема занятия: «Сбор экспериментальных данных (симуляция или реальное железо)»<br>
# Датчики: ультразвуковой дальномер HC-SR04 и аналоговый датчик температуры LM35 (синхронный опрос)<br>
# Тема исследования: «Автоматическая температурная компенсация скорости звука в ультразвуковом дальномере HC-SR04»<br>
# Вариант 8 (повышенный уровень)<br>
# Дисциплина: «Командная работа»
#
# <br><br>
#
# <div class="signed">
# Выполнил: студент группы ПИЖ-б-о-25-2(2),<br>
# направление подготовки 09.03.04 «Программная инженерия»<br>
# Гаджиев Магомед Исламович<br><br>
# Проверил: доцент МИБК<br>
# Самойлов Филипп Владимирович
# </div>
#
# <br><br>
#
# Ставрополь, 2026 г.
#
# </div>

# %% [markdown]
# ## 1. Описание эксперимента
#
# **Задание варианта 8 (повышенный уровень):** симуляция с синхронизацией, 500 измерений, два датчика одновременно.
#
# В рамках темы исследования синхронно опрашиваются два датчика, подключённых к одной плате Arduino Uno:
#
# | Параметр | Значение |
# | :--- | :--- |
# | Датчик 1 | HC-SR04 - ультразвуковой дальномер (40 кГц, 2-400 см, паспортная точность 3 мм) |
# | Датчик 2 | LM35 - аналоговый датчик температуры (10 мВ/°C, паспортная точность ±0,5 °C) |
# | Синхронизация | Оба датчика читаются в одном цикле `loop()`: одна временная метка на запись |
# | Число измерений | 500 записей (по 250 в каждом из двух режимов), в каждой записи оба датчика |
# | Частота опроса | 5 Гц (период 200 мс, не меньше рекомендованных 60 мс между импульсами Trig) |
# | Мишень | Плоская пластина из оргстекла на эталонном расстоянии 100,0 см |
# | Режим A | Комнатная температура воздуха 23 °C |
# | Режим B | Термокамера 40 °C (запись после выдержки стенда 15 минут) |
# | Расчёт расстояния в прошивке | Стандартная формула с постоянной скоростью звука 343 м/с |
# | Логгирование | CSV-файл и база данных SQLite (запись каждой строки во время сбора) |
#
# **Почему LM35, а не DS18B20.** Цифровой DS18B20 тратит 750 мс на одно 12-битное преобразование и не успевает за опросом дальномера с частотой 5 Гц. Аналоговый LM35 читается через АЦП Arduino примерно за 0,1 мс, поэтому температура и расстояние попадают в одну и ту же временную метку. Кроме того, LM35 задан в вариантах 8 занятий № 5 и № 6, и собранные здесь данные используются в них дальше.
#
# **Схема подключения (для реального стенда):** HC-SR04: VCC - 5V, GND - GND, Trig - D9, Echo - D10. LM35: +Vs - 5V, GND - GND, Vout - A0, опорное напряжение АЦП внутреннее 1,1 В (`analogReference(INTERNAL)`), что даёт шаг 1,1 В / 1023 ≈ 1,075 мВ ≈ 0,1075 °C.
#
# Реального оборудования под рукой нет, поэтому по условию варианта выполнена **симуляция**. Чтобы она была убедительной, модель повторяет физику и аппаратные ограничения реального стенда:
#
# 1. Скорость звука в воздухе зависит от температуры: c(T) = 331,3 + 0,606·T м/с. Эхо приходит через время t = 2d / c(T), а прошивка пересчитывает его в расстояние по постоянной 343 м/с. Поэтому в режиме B дальномер должен «укорачивать» расстояние.
# 2. Длительность эха измеряется функцией `pulseIn()` с шагом 4 мкс; добавлены задержка срабатывания компаратора (12 мкс) и джиттер фронта (8 мкс).
# 3. LM35: смещение нуля +0,2 °C, шум выхода 1,5 мВ, квантование 10-битным АЦП с опорой 1,1 В.
# 4. Выбросы: у HC-SR04 2% ложных эхо от посторонних предметов и 1% потерянных эхо (`pulseIn()` возвращает 0), у LM35 1% импульсных помех по общей шине питания и земли (импульсные токи модуля HC-SR04, пульсации USB-питания).
# 5. Температура воздуха в каждом режиме слабо флуктуирует (конвекция, σ ≈ 0,05 °C).
#
# Для повторяемости зафиксировано зерно генератора случайных чисел. Флаг `REALTIME = True` включает реальные паузы 200 мс между измерениями (сбор занимает 100 с), в отчёте сбор ускорен.
#
# Скетч Arduino, который соответствует модели (для переноса на реальное железо):
#
# ```cpp
# const int TRIG = 9, ECHO = 10, LM35_PIN = A0;
#
# void setup() {
#   Serial.begin(115200);
#   pinMode(TRIG, OUTPUT);
#   pinMode(ECHO, INPUT);
#   analogReference(INTERNAL);              // опора 1,1 В: шаг 0,1075 °C
# }
#
# void loop() {
#   unsigned long t = millis();             // одна метка времени на оба датчика
#   int adc = analogRead(LM35_PIN);         // температура читается ДО импульса Trig
#   digitalWrite(TRIG, LOW);  delayMicroseconds(2);
#   digitalWrite(TRIG, HIGH); delayMicroseconds(10);
#   digitalWrite(TRIG, LOW);
#   unsigned long echo = pulseIn(ECHO, HIGH, 30000);  // 0 при потере эха
#   float distance = echo * 0.0343 / 2.0;   // постоянная скорость 343 м/с
#   float temp = adc * 1100.0 / 1023.0 / 10.0;
#   Serial.print(t); Serial.print(',');
#   Serial.print(echo); Serial.print(',');
#   Serial.print(distance, 2); Serial.print(',');
#   Serial.print(adc); Serial.print(',');
#   Serial.println(temp, 2);
#   delay(200 - (millis() - t));            // период опроса 200 мс
# }
# ```

# %% [markdown]
# ## 2. Программный код
#
# ### 2.1. Подключение библиотек и параметры модели

# %%
import csv
import io
import sqlite3
import time

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from IPython.display import clear_output, display
from PIL import Image
from scipy import stats

%matplotlib inline
plt.rcParams.update({"figure.dpi": 100, "axes.grid": True, "grid.alpha": 0.3, "font.size": 10})

SEED = 8                     # зерно генератора (номер варианта)
REALTIME = False             # True - реальные паузы 200 мс между измерениями
rng = np.random.default_rng(SEED)

# Условия эксперимента
N_PER_MODE = 250             # измерений в каждом режиме (всего 500)
PERIOD_MS = 200              # период опроса, мс (частота 5 Гц)
SOAK_MS = 15 * 60 * 1000     # выдержка стенда в термокамере между режимами, мс
DIST_TRUE = 100.0            # эталонное расстояние до мишени, см
MODES = {"A": 23.0, "B": 40.0}  # режим -> температура воздуха, °C

# Модель HC-SR04
C_FIXED = 343.0              # скорость звука, зашитая в прошивку, м/с
COMPARATOR_US = 12.0         # задержка срабатывания компаратора приёмника, мкс
JITTER_US = 8.0              # СКО джиттера фронта эха, мкс
PULSEIN_STEP_US = 4          # шаг квантования pulseIn() на Arduino Uno, мкс
P_FALSE_ECHO = 0.02          # вероятность ложного эха от постороннего предмета
P_LOST_ECHO = 0.01           # вероятность потери эха (pulseIn вернул 0)

# Модель LM35 + АЦП Arduino
LM35_GAIN_MV = 10.0          # чувствительность, мВ/°C
LM35_BIAS_C = 0.2            # смещение нуля конкретного экземпляра, °C
LM35_NOISE_MV = 1.5          # СКО шума на выходе, мВ
VREF_MV = 1100.0             # внутренняя опора АЦП, мВ
ADC_MAX = 1023               # 10-битный АЦП
P_TEMP_SPIKE = 0.01          # вероятность импульсной помехи на канале температуры


def sound_speed(temp_c):
    """Скорость звука в сухом воздухе, м/с (линейная модель)."""
    return 331.3 + 0.606 * temp_c


print(f"Шаг АЦП по температуре: {VREF_MV / ADC_MAX / LM35_GAIN_MV:.4f} °C")
print(f"Скорость звука: 23 °C -> {sound_speed(23):.2f} м/с, 40 °C -> {sound_speed(40):.2f} м/с")

# %% [markdown]
# ### 2.2. Модель одного цикла опроса
#
# Функция `read_sensors()` повторяет один проход `loop()` скетча: сначала читает АЦП с LM35, затем измеряет длительность эха HC-SR04, и возвращает одну синхронную запись.

# %%
def read_lm35(t_air):
    """Показание LM35 через 10-битный АЦП: код АЦП и температура, °C."""
    v_mv = LM35_GAIN_MV * (t_air + LM35_BIAS_C) + rng.normal(0, LM35_NOISE_MV)
    if rng.random() < P_TEMP_SPIKE:                     # импульсная помеха по земле
        v_mv += LM35_GAIN_MV * rng.uniform(2.0, 6.0)
    code = int(np.clip(round(v_mv / VREF_MV * ADC_MAX), 0, ADC_MAX))
    return code, code * VREF_MV / ADC_MAX / LM35_GAIN_MV


def read_hcsr04(t_air):
    """Длительность эха, мкс (как pulseIn), и расстояние по постоянной 343 м/с, см."""
    u = rng.random()
    if u < P_LOST_ECHO:
        return 0, 0.0                                   # эхо потеряно, pulseIn вернул 0
    distance = DIST_TRUE
    if u < P_LOST_ECHO + P_FALSE_ECHO:
        distance = rng.uniform(35.0, 80.0)              # отражение от постороннего предмета
    echo_us = 2 * distance / 100 / sound_speed(t_air) * 1e6      # время пролёта туда и обратно
    echo_us += COMPARATOR_US + rng.normal(0, JITTER_US)
    echo_us = int(round(echo_us / PULSEIN_STEP_US) * PULSEIN_STEP_US)
    return echo_us, echo_us * C_FIXED * 100 / 2 / 1e6


def read_sensors(timestamp_ms, mode, t_air):
    """Один синхронный цикл опроса: одна метка времени на оба датчика."""
    adc_code, temp_c = read_lm35(t_air)
    echo_us, dist_cm = read_hcsr04(t_air)
    return {"timestamp_ms": timestamp_ms, "mode": mode, "echo_us": echo_us,
            "distance_cm": round(dist_cm, 2), "adc_code": adc_code, "temperature_c": round(temp_c, 2)}

# %% [markdown]
# ### 2.3. Сбор данных: CSV + SQLite + график в реальном времени
#
# Во время сбора каждая запись сразу дописывается в CSV-файл и в таблицу SQLite, а каждые 25 измерений перерисовывается «живой» график. Кадры графика сохраняются в анимацию `realtime.gif` (в PDF виден только последний кадр).

# %%
CSV_PATH = "sync_hcsr04_lm35.csv"
DB_PATH = "measurements.db"
FIELDS = ["timestamp_ms", "mode", "echo_us", "distance_cm", "adc_code", "temperature_c"]

conn = sqlite3.connect(DB_PATH)
conn.execute("DROP TABLE IF EXISTS measurements")
conn.execute("""CREATE TABLE measurements (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    timestamp_ms INTEGER NOT NULL,
    mode TEXT NOT NULL,
    echo_us INTEGER,
    distance_cm REAL,
    adc_code INTEGER,
    temperature_c REAL)""")


def draw_live(records, total):
    """Перерисовка графика по уже собранным записям, возвращает кадр для GIF."""
    d = pd.DataFrame(records)
    fig, ax = plt.subplots(2, 1, figsize=(10, 5.5), sharex=True)
    ax[0].plot(d.index, d["distance_cm"], ".-", ms=3, lw=0.6, color="tab:blue")
    ax[0].set_ylabel("Расстояние, см")
    ax[0].set_ylim(-5, 110)
    ax[1].plot(d.index, d["temperature_c"], ".-", ms=3, lw=0.6, color="tab:red")
    ax[1].set_ylabel("Температура, °C")
    ax[1].set_ylim(20, 48)
    ax[1].set_xlabel("Номер измерения")
    ax[1].set_xlim(0, total)
    ax[0].set_title(f"Сбор данных в реальном времени: {len(d)} из {total}, режим {d['mode'].iloc[-1]}")
    fig.tight_layout()
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=70)
    buf.seek(0)
    frame = Image.open(buf).convert("P")
    clear_output(wait=True)
    display(fig)
    plt.close(fig)
    return frame


records, frames = [], []
total = N_PER_MODE * len(MODES)
start = time.perf_counter()
with open(CSV_PATH, "w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=FIELDS)
    writer.writeheader()
    t_ms = 0
    for m_idx, (mode, t_mode) in enumerate(MODES.items()):
        if m_idx > 0:
            t_ms += SOAK_MS                              # пауза на выдержку в термокамере
        fluct = 0.0
        for i in range(N_PER_MODE):
            fluct = 0.95 * fluct + rng.normal(0, 0.016)  # медленные конвективные колебания воздуха
            rec = read_sensors(t_ms, mode, t_mode + fluct)
            writer.writerow(rec)
            conn.execute("INSERT INTO measurements (timestamp_ms, mode, echo_us, distance_cm, adc_code, temperature_c) "
                         "VALUES (:timestamp_ms, :mode, :echo_us, :distance_cm, :adc_code, :temperature_c)", rec)
            records.append(rec)
            if len(records) % 25 == 0:
                conn.commit()
                frames.append(draw_live(records, total))
            if REALTIME:
                time.sleep(PERIOD_MS / 1000)
            t_ms += PERIOD_MS + int(rng.integers(-1, 2))  # дрожание периода опроса +-1 мс
conn.commit()
frames[0].save("realtime.gif", save_all=True, append_images=frames[1:], duration=250, loop=0)
print(f"Собрано {len(records)} записей за {time.perf_counter() - start:.1f} с, кадров анимации: {len(frames)}")

# %% [markdown]
# Для совместимости с общим форматом задания (колонки `timestamp` и `value`) показания каждого датчика дополнительно сохранены в отдельные CSV-файлы.

# %%
df = pd.read_csv(CSV_PATH)
df[["timestamp_ms", "distance_cm"]].rename(columns={"timestamp_ms": "timestamp", "distance_cm": "value"}) \
    .to_csv("hcsr04_distance.csv", index=False)
df[["timestamp_ms", "temperature_c"]].rename(columns={"timestamp_ms": "timestamp", "temperature_c": "value"}) \
    .to_csv("lm35_temperature.csv", index=False)
print("Размер таблицы:", df.shape)
print("Записей по режимам:", df["mode"].value_counts().to_dict())

# %% [markdown]
# ## 3. Результаты
#
# ### 3.1. Первые и последние 5 строк CSV

# %%
display(df.head(5))
display(df.tail(5))

# %% [markdown]
# ### 3.2. Проверка записи в SQLite
#
# Запросы выполняются к базе `measurements.db`, а не к CSV, чтобы убедиться, что автоматическая запись прошла полностью.

# %%
query = """
SELECT mode,
       COUNT(*)                                         AS records,
       SUM(echo_us = 0)                                 AS lost_echo,
       ROUND(AVG(CASE WHEN echo_us > 0 THEN distance_cm END), 2) AS avg_distance_cm,
       ROUND(AVG(temperature_c), 2)                     AS avg_temperature_c,
       MIN(timestamp_ms)                                AS first_ms,
       MAX(timestamp_ms)                                AS last_ms
FROM measurements
GROUP BY mode
"""
display(pd.read_sql_query(query, conn))
print("Всего строк в БД:", conn.execute("SELECT COUNT(*) FROM measurements").fetchone()[0])

# %% [markdown]
# ### 3.3. Графики собранных данных

# %%
mode_colors = {"A": "tab:blue", "B": "tab:red"}
fig, ax = plt.subplots(2, 1, figsize=(11, 7), sharex=True)
for mode, part in df.groupby("mode"):
    ax[0].plot(part.index, part["distance_cm"], ".", ms=3, color=mode_colors[mode],
               label=f"Режим {mode} ({MODES[mode]:.0f} °C)")
    ax[1].plot(part.index, part["temperature_c"], ".", ms=3, color=mode_colors[mode],
               label=f"Режим {mode} ({MODES[mode]:.0f} °C)")
ax[0].axhline(DIST_TRUE, color="green", ls="--", lw=1, label="Эталон 100,0 см")
ax[0].set_ylabel("Расстояние, см")
ax[0].set_title("HC-SR04: расстояние по формуле с постоянной скоростью 343 м/с")
ax[0].legend(loc="lower left")
ax[1].set_ylabel("Температура, °C")
ax[1].set_xlabel("Номер измерения (между режимами - выдержка 15 мин)")
ax[1].set_title("LM35: температура воздуха")
ax[1].legend(loc="upper left")
fig.tight_layout()
plt.show()

# %% [markdown]
# Крупный план без выбросов показывает, как дальномер реагирует на смену температуры при неизменном расстоянии до мишени:

# %%
valid = df[(df["echo_us"] > 0) & (df["distance_cm"] > 90)]
fig, ax = plt.subplots(figsize=(11, 3.8))
for mode, part in valid.groupby("mode"):
    ax.plot(part.index, part["distance_cm"], ".", ms=3, color=mode_colors[mode], label=f"Режим {mode}")
for mode, t_mode in MODES.items():
    expected = DIST_TRUE * C_FIXED / sound_speed(t_mode)
    ax.axhline(expected, color=mode_colors[mode], ls=":", lw=1.2,
               label=f"Расчёт для {t_mode:.0f} °C: {expected:.2f} см")
ax.axhline(DIST_TRUE, color="green", ls="--", lw=1, label="Эталон 100,0 см")
ax.set_xlabel("Номер измерения")
ax.set_ylabel("Расстояние, см")
ax.set_title("Показания HC-SR04 без выбросов (ложные и потерянные эхо исключены)")
ax.legend(loc="center right", fontsize=8)
fig.tight_layout()
plt.show()

# %% [markdown]
# ### 3.4. Первичная статистика
#
# Статистика считается по каждому датчику в каждом режиме по всем записям (с выбросами). Размах и СКО - оценка шума для каждого режима.

# %%
def primary_stats(series):
    return pd.Series({"n": series.size, "среднее": series.mean(), "СКО": series.std(ddof=1),
                      "min": series.min(), "max": series.max(), "размах": series.max() - series.min(),
                      "медиана": series.median()})


summary = []
for sensor, col, unit in [("HC-SR04", "distance_cm", "см"), ("LM35", "temperature_c", "°C")]:
    summary.append(primary_stats(df[col]).rename(f"{sensor}, все, {unit}"))
    for mode, part in df.groupby("mode"):
        summary.append(primary_stats(part[col]).rename(f"{sensor}, режим {mode}, {unit}"))
stats_table = pd.DataFrame(summary).round(3)
stats_table["n"] = stats_table["n"].astype(int)
display(stats_table)

# %% [markdown]
# Те же характеристики без грубых выбросов (для HC-SR04 отброшены потерянные и ложные эхо, для LM35 - значения дальше 1 °C от медианы режима). Они показывают собственный шум датчиков:

# %%
clean_rows = []
for mode, part in df.groupby("mode"):
    d = part["distance_cm"][(part["echo_us"] > 0) & (part["distance_cm"] > 90)]
    t = part["temperature_c"][(part["temperature_c"] - part["temperature_c"].median()).abs() <= 1.0]
    clean_rows.append(primary_stats(d).rename(f"HC-SR04, режим {mode}, см"))
    clean_rows.append(primary_stats(t).rename(f"LM35, режим {mode}, °C"))
clean_table = pd.DataFrame(clean_rows).round(3)
clean_table["n"] = clean_table["n"].astype(int)
display(clean_table)

outliers = pd.DataFrame({
    "потерянные эхо (0 см)": df.groupby("mode")["echo_us"].apply(lambda s: int((s == 0).sum())),
    "ложные эхо (< 90 см)": df.groupby("mode").apply(
        lambda p: int(((p["echo_us"] > 0) & (p["distance_cm"] < 90)).sum()), include_groups=False),
    "всплески LM35 (> 1 °C)": df.groupby("mode")["temperature_c"].apply(
        lambda s: int(((s - s.median()).abs() > 1.0).sum())),
})
display(outliers)

# %% [markdown]
# ### 3.5. Сравнение распределений по режимам (гистограммы)

# %%
fig, ax = plt.subplots(2, 2, figsize=(11, 7))
for j, mode in enumerate(MODES):
    part = df[df["mode"] == mode]
    d = part["distance_cm"][(part["echo_us"] > 0) & (part["distance_cm"] > 90)]
    ax[0, j].hist(d, bins=np.arange(d.min() - 0.0686, d.max() + 0.14, 0.0686), color=mode_colors[mode],
                  edgecolor="black", lw=0.4)
    ax[0, j].axvline(d.mean(), color="black", ls="--", label=f"среднее {d.mean():.2f} см")
    ax[0, j].set_title(f"HC-SR04, режим {mode} ({MODES[mode]:.0f} °C), без выбросов")
    ax[0, j].set_xlabel("Расстояние, см")
    ax[0, j].legend(fontsize=8)
    t = part["temperature_c"]
    ax[1, j].hist(t, bins=np.arange(t.min() - 0.054, t.max() + 0.11, 0.1075), color=mode_colors[mode],
                  edgecolor="black", lw=0.4)
    ax[1, j].axvline(t.median(), color="black", ls="--", label=f"медиана {t.median():.2f} °C")
    ax[1, j].set_title(f"LM35, режим {mode}, все значения")
    ax[1, j].set_xlabel("Температура, °C")
    ax[1, j].legend(fontsize=8)
for a in ax[:, 0]:
    a.set_ylabel("Частота")
fig.tight_layout()
plt.show()

# %% [markdown]
# Ширина столбца гистограммы равна шагу квантования: 4 мкс эха ≈ 0,0686 см для HC-SR04 и 0,1075 °C для LM35. Поэтому распределения дискретные: значения принимают только отдельные уровни.
#
# ### 3.6. Анализ синхронизации
#
# Обе величины пишутся в одну строку с общей меткой `timestamp_ms`, поэтому рассинхронизации внутри записи нет по построению. Проверяется равномерность самого опроса: интервалы между соседними метками внутри каждого режима.

# %%
sync_rows = []
for mode, part in df.groupby("mode"):
    dt = part["timestamp_ms"].diff().dropna()
    sync_rows.append({"режим": mode, "интервалов": dt.size, "средний период, мс": dt.mean(),
                      "СКО периода, мс": dt.std(), "min, мс": dt.min(), "max, мс": dt.max(),
                      "пропусков (> 300 мс)": int((dt > 300).sum())})
display(pd.DataFrame(sync_rows).round(3))

gap = df.loc[df["mode"] == "B", "timestamp_ms"].iloc[0] - df.loc[df["mode"] == "A", "timestamp_ms"].iloc[-1]
print(f"Пауза между режимами: {gap / 60000:.1f} мин (выдержка стенда в термокамере)")

# %% [markdown]
# Синхронная запись позволяет сопоставить показания двух датчиков в одни и те же моменты времени. Ниже - диаграмма рассеяния «температура LM35 - расстояние HC-SR04» по записям без выбросов и теоретическая зависимость d = 100·343 / c(T):

# %%
pairs = df[(df["echo_us"] > 0) & (df["distance_cm"] > 90) &
           (df.groupby("mode")["temperature_c"].transform(lambda s: (s - s.median()).abs()) <= 1.0)]
fig, ax = plt.subplots(figsize=(8, 4.5))
for mode, part in pairs.groupby("mode"):
    ax.plot(part["temperature_c"], part["distance_cm"], ".", ms=4, alpha=0.5, color=mode_colors[mode],
            label=f"Режим {mode}")
tt = np.linspace(20, 44, 50)
ax.plot(tt, DIST_TRUE * C_FIXED / sound_speed(tt), "k--", lw=1.2, label="Теория: 100·343 / c(T)")
ax.set_xlabel("Температура LM35, °C")
ax.set_ylabel("Расстояние HC-SR04, см")
ax.set_title("Синхронные пары показаний")
ax.legend()
fig.tight_layout()
plt.show()

r_all = stats.pearsonr(pairs["temperature_c"], pairs["distance_cm"])
print(f"Корреляция Пирсона по всем парам: r = {r_all.statistic:.3f} (p = {r_all.pvalue:.1e})")
for mode, part in pairs.groupby("mode"):
    r = stats.pearsonr(part["temperature_c"], part["distance_cm"])
    print(f"Внутри режима {mode}: r = {r.statistic:+.3f} (p = {r.pvalue:.2f})")

# %% [markdown]
# ### 3.7. Анализ стационарности (скользящее среднее)
#
# Ряд считается стационарным, если его среднее и разброс не меняются во времени. Для проверки внутри каждого режима строятся скользящее среднее и скользящее СКО с окном 25 измерений (5 с), а ряд делится на 5 блоков по 50 измерений, средние которых сравниваются критерием Краскела-Уоллиса (он не требует нормальности, что важно для квантованных данных).

# %%
WIN = 25
fig, ax = plt.subplots(2, 2, figsize=(11, 6.5), sharex="col")
for j, mode in enumerate(MODES):
    part = df[df["mode"] == mode].reset_index(drop=True)
    d = part["distance_cm"].where((part["echo_us"] > 0) & (part["distance_cm"] > 90))
    t = part["temperature_c"].where((part["temperature_c"] - part["temperature_c"].median()).abs() <= 1.0)
    for row, (series, label, unit) in enumerate([(d, "HC-SR04", "см"), (t, "LM35", "°C")]):
        roll_mean = series.rolling(WIN, center=True, min_periods=15).mean()
        roll_std = series.rolling(WIN, center=True, min_periods=15).std()
        ax[row, j].plot(series.index, series, ".", ms=2, color="gray", alpha=0.5, label="измерения")
        ax[row, j].plot(roll_mean.index, roll_mean, color=mode_colors[mode], lw=2, label=f"скольз. среднее ({WIN})")
        ax[row, j].fill_between(roll_mean.index, roll_mean - roll_std, roll_mean + roll_std,
                                color=mode_colors[mode], alpha=0.15, label="± скольз. СКО")
        ax[row, j].set_title(f"{label}, режим {mode}")
        ax[row, j].set_ylabel(unit)
        ax[row, j].legend(fontsize=7, loc="upper right")
    ax[1, j].set_xlabel("Номер измерения в режиме")
fig.tight_layout()
plt.show()

block_rows = []
for mode in MODES:
    part = df[df["mode"] == mode].reset_index(drop=True)
    part["block"] = part.index // 50 + 1
    d_ok = part[(part["echo_us"] > 0) & (part["distance_cm"] > 90)]
    t_ok = part[(part["temperature_c"] - part["temperature_c"].median()).abs() <= 1.0]
    for label, data, col in [("HC-SR04, см", d_ok, "distance_cm"), ("LM35, °C", t_ok, "temperature_c")]:
        means = data.groupby("block")[col].mean()
        kw = stats.kruskal(*[g[col].values for _, g in data.groupby("block")])
        block_rows.append({"датчик": label, "режим": mode,
                           **{f"блок {b}": round(v, 3) for b, v in means.items()},
                           "разброс средних": round(means.max() - means.min(), 3),
                           "p (Краскел-Уоллис)": round(kw.pvalue, 3)})
display(pd.DataFrame(block_rows))
conn.close()

# %% [markdown]
# ### 3.8. Предварительная оценка температурной компенсации
#
# Синхронная запись даёт для каждого эха свою температуру. Это позволяет уже на этапе сбора проверить идею исследования: пересчитать расстояние по скорости звука c(T), вычисленной из показания LM35 в той же строке, вместо постоянных 343 м/с. Выбросы исключены так же, как выше.

# %%
comp_rows = []
for mode, part in pairs.groupby("mode"):
    d_fixed = part["distance_cm"]
    d_comp = part["echo_us"] * sound_speed(part["temperature_c"]) * 100 / 2 / 1e6
    comp_rows.append({"режим": mode, "T воздуха, °C": MODES[mode],
                      "343 м/с: среднее, см": d_fixed.mean(), "343 м/с: смещение, см": d_fixed.mean() - DIST_TRUE,
                      "c(T): среднее, см": d_comp.mean(), "c(T): смещение, см": d_comp.mean() - DIST_TRUE,
                      "c(T): СКО, см": d_comp.std()})
comp = pd.DataFrame(comp_rows).round(3)
display(comp)
shift_fixed = comp["343 м/с: среднее, см"].iloc[1] - comp["343 м/с: среднее, см"].iloc[0]
shift_comp = comp["c(T): среднее, см"].iloc[1] - comp["c(T): среднее, см"].iloc[0]
print(f"Сдвиг показаний между режимами: без компенсации {shift_fixed:+.3f} см, с компенсацией {shift_comp:+.3f} см")

# %% [markdown]
# ## 4. Вывод
#
# 1. **Сбор и логгирование.** Выполнена симуляция синхронного опроса двух датчиков (HC-SR04 и LM35) на частоте 5 Гц: 500 записей, по 250 в режимах A (23 °C) и B (40 °C). Каждая запись автоматически дописывалась в CSV-файл и в базу SQLite во время сбора; запрос к базе вернул те же 500 строк. Во время сбора каждые 25 измерений перерисовывался график, кадры сохранены в анимацию `realtime.gif`.
# 2. **Синхронизация.** Оба датчика пишутся с общей меткой времени. Период опроса в обоих режимах 200,0 ± 0,8 мс, разброс 199-201 мс, пропусков нет. Между режимами зафиксирована пауза 15 мин на выдержку стенда в термокамере.
# 3. **Шум и выбросы.** Без выбросов собственный шум дальномера составляет СКО 0,15 см и размах около 0,7 см, у LM35 СКО 0,16-0,18 °C и размах около 0,9 °C в обоих режимах. Это укладывается в паспортные ±3 мм и ±0,5 °C. Выбросы заметно портят сырые данные: 2 потерянных эха (0 см), 13 ложных эхо и 6 импульсных всплесков температуры увеличили СКО расстояния в режиме A с 0,15 до 10,8 см, а размах температуры с 0,9 до 5,7 °C. Поэтому перед дальнейшей обработкой нужна фильтрация (медианный фильтр, правило IQR).
# 4. **Влияние условий.** Смена режима не меняет шум датчиков, но смещает показания дальномера: при неизменном расстоянии 100,0 см среднее упало с 99,57 до 96,68 см (на 2,89 см, около 0,17 см на каждый градус). Наблюдаемые средние совпали с расчётом 100·343 / c(T) с поправкой на задержку компаратора. Систематическая ошибка от температуры почти в 20 раз больше случайного шума. Между синхронными показаниями температуры и расстояния корреляция r = -0,995, а внутри одного режима корреляции нет (p = 0,45 и 0,80): там температура меняется только на уровне шума.
# 5. **Стационарность.** Скользящее среднее и СКО (окно 25) внутри каждого режима не имеют трендов. Для HC-SR04 средние пяти блоков различаются не больше чем на 0,07 см (критерий Краскела-Уоллиса p = 0,66 и 0,14), ряд стационарен. Для LM35 критерий находит различия средних блоков (p < 0,01) величиной 0,13-0,15 °C. Это медленные конвективные колебания температуры воздуха, они в 3 раза меньше паспортной погрешности и сравнимы с шагом АЦП 0,1075 °C. Ряд температуры можно считать стационарным на практике, но не строго.
# 6. **Предварительный результат по теме исследования.** Пересчёт расстояния по скорости c(T), вычисленной по синхронному показанию LM35, убрал температурный сдвиг между режимами: −2,885 см без компенсации и +0,009 см с компенсацией. Осталось постоянное смещение +0,24-0,25 см, его дают задержка компаратора HC-SR04 (около 0,21 см) и смещение нуля LM35. Это смещение не зависит от температуры и убирается разовой калибровкой нуля.
#
# Собранный файл `sync_hcsr04_lm35.csv` используется дальше: канал LM35 - на занятии № 5 (статистика двух режимов) и в статье занятия № 9.
#
# ## Список литературы
#
# 1. Петин, В. А. Проекты с использованием контроллера Arduino / В. А. Петин. — 4-е изд. — Санкт-Петербург : БХВ-Петербург, 2021. — 480 с.
# 2. Маккинни, У. Python и анализ данных / У. Маккинни ; пер. с англ. А. А. Слинкина. — Москва : ДМК Пресс, 2020. — 540 с.
# 3. LM35 Precision Centigrade Temperature Sensors : Datasheet SNIS159H / Texas Instruments. — 2017. — URL: https://www.ti.com/lit/ds/symlink/lm35.pdf (дата обращения: 01.12.2026).
# 4. Ultrasonic Ranging Module HC-SR04 : техническое описание // ЧИП и ДИП : [сайт]. — URL: https://www.chipdip.ru/product/hc-sr04 (дата обращения: 01.12.2026).
# 5. sqlite3 — DB-API 2.0 interface for SQLite databases // Python 3 Documentation. — URL: https://docs.python.org/3/library/sqlite3.html (дата обращения: 01.12.2026).
