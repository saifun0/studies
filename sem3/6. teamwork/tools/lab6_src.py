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
# **ОТЧЁТ ПО ПРАКТИЧЕСКОМУ ЗАНЯТИЮ № 6**<br>
# Тема занятия: «Фильтрация шумов. Сравнение эффективности методов»<br>
# Датчик: аналоговый датчик температуры LM35 (дрейф + шум)<br>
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
# ## 1. Условие задачи
#
# **Вариант 8 (повышенный уровень):** датчик LM35, температура, тип шума «дрейф + шум». Дополнительное задание: вычесть дрейф (полиномиальная аппроксимация), затем фильтровать.
#
# **Исходные данные.** На стенде из занятия № 4 датчик температуры LM35 стоит рядом с платой Arduino. После включения питания стабилизатор напряжения на плате нагревается, и LM35 постепенно показывает температуру выше, чем у окружающего воздуха (в плане эксперимента занятия № 1 этот эффект оценён в 1-2 °C). Дополнительно медленно уходит внутреннее опорное напряжение АЦП. Воздух в термокамере поддерживается при 23,0 °C, что подтверждает эталонный термометр. Поэтому весь медленный рост показаний - это дрейф датчика, а не изменение измеряемой величины.
#
# | Параметр | Значение |
# | :--- | :--- |
# | Длительность записи | 600 с (10 мин после включения питания) |
# | Частота опроса | 1 Гц, 600 отсчётов |
# | Температура воздуха (эталон) | 23,0 °C |
# | Смещение нуля LM35 (из занятия № 5) | +0,2 °C |
# | Дрейф от разогрева платы | экспонента до +1,0 °C, постоянная времени 150 с |
# | Дрейф опорного напряжения АЦП | линейный, +0,25 °C за 10 мин |
# | Шум | гауссовский, 1,5 мВ на выходе LM35 (≈ 0,15 °C) |
# | Квантование | 10-битный АЦП, опора 1,1 В, шаг 0,1075 °C |
#
# Сигнал смоделирован той же моделью LM35, что и на занятии № 4. Поэтому известен эталонный неискажённый сигнал датчика: 23,0 °C + смещение нуля 0,2 °C = 23,2 °C. Его используем для оценки качества фильтрации. Смещение нуля фильтрацией не убирается, оно устраняется калибровкой (занятие № 5).
#
# **Цель:** оценить дрейф полиномом и вычесть его, затем сравнить скользящее среднее, медианный фильтр и экспоненциальное сглаживание по СКО, приросту SNR и ошибке относительно эталона; подобрать параметры поиском по сетке, проверить комбинацию фильтров и проанализировать спектр сигнала.

# %% [markdown]
# ## 2. Генерация и загрузка данных

# %%
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from IPython.display import display
from scipy import ndimage, stats

%matplotlib inline
plt.rcParams.update({"figure.dpi": 100, "axes.grid": True, "grid.alpha": 0.3, "font.size": 10})

rng = np.random.default_rng(86)      # вариант 8, занятие 6
FS = 1.0                             # частота опроса, Гц
N = 600
T_AIR = 23.0
LM35_BIAS = 0.2
CLEAN_LEVEL = T_AIR + LM35_BIAS      # эталонный неискажённый сигнал датчика, °C
ADC_STEP = 1100 / 1023 / 10          # °C на один код АЦП

t = np.arange(N) / FS
drift_true = 1.0 * (1 - np.exp(-t / 150)) + 0.25 * t / t[-1]   # разогрев платы + уход опоры
v_mv = 10 * (T_AIR + LM35_BIAS + drift_true) + rng.normal(0, 1.5, N)
codes = np.clip(np.round(v_mv / 1100 * 1023), 0, 1023)
temp = codes * ADC_STEP

pd.DataFrame({"time_s": t, "temperature_c": np.round(temp, 3)}).to_csv("lm35_drift.csv", index=False)
df = pd.read_csv("lm35_drift.csv")
x = df["temperature_c"].to_numpy()
print(df.head().to_string(index=False))
print(f"n = {x.size}, среднее = {x.mean():.3f} °C, СКО = {x.std(ddof=1):.3f} °C, "
      f"min = {x.min():.2f}, max = {x.max():.2f}")

# %%
fig, ax = plt.subplots(figsize=(11, 4))
ax.plot(t, x, ".", ms=3, color="tab:gray", label="показания LM35")
ax.plot(t, CLEAN_LEVEL + drift_true, "r-", lw=1.5, label="неискажённый сигнал + истинный дрейф")
ax.axhline(CLEAN_LEVEL, color="green", ls="--", label=f"эталон {CLEAN_LEVEL:.1f} °C (без дрейфа)")
ax.set_xlabel("Время после включения, с")
ax.set_ylabel("Температура, °C")
ax.set_title("Исходный сигнал LM35: дрейф + шум")
ax.legend()
fig.tight_layout()
plt.show()

# %% [markdown]
# ## 3. Оценка и вычитание дрейфа полиномом
#
# Дрейф описывается полиномом степени k по времени, коэффициенты находятся МНК (`np.polyfit`, время нормировано на [0, 1], чтобы матрица не была плохо обусловленной). Степень выбирается по информационному критерию BIC = n·ln(RSS/n) + (k + 1)·ln(n): он штрафует лишние коэффициенты. Так как сигнал смоделирован, качество оценки дрейфа можно проверить по истинному дрейфу.
#
# После оценки из сигнала вычитается p(t) - p(0): уровень в момент включения (когда плата ещё холодная и дрейфа нет) сохраняется, а нарастающая часть убирается.

# %%
tn = t / t[-1]
rows, fits = [], {}
for k in range(0, 7):
    coef = np.polyfit(tn, x, k)
    fit = np.polyval(coef, tn)
    fits[k] = fit
    rss = np.sum((x - fit) ** 2)
    bic = N * np.log(rss / N) + (k + 1) * np.log(N)
    est_drift = fit - fit[0]
    rows.append({"степень": k, "СКО остатков, °C": np.sqrt(rss / (N - k - 1)), "BIC": bic,
                 "RMSE дрейфа к истинному, °C": np.sqrt(np.mean((est_drift - drift_true) ** 2))})
deg_table = pd.DataFrame(rows)
best_k = int(deg_table.loc[deg_table["BIC"].idxmin(), "степень"])
display(deg_table.round(4))
print(f"Минимум BIC при степени k = {best_k}")

# %%
fig, ax = plt.subplots(1, 2, figsize=(12, 4))
ax[0].plot(t, x, ".", ms=2, color="tab:gray", alpha=0.6, label="показания")
for k in (1, 2, best_k, 6):
    ax[0].plot(t, fits[k], lw=1.5, label=f"полином степени {k}")
ax[0].set_xlabel("Время, с")
ax[0].set_ylabel("Температура, °C")
ax[0].set_title("Аппроксимация дрейфа")
ax[0].legend(fontsize=8)
ax[1].plot(deg_table["степень"], deg_table["BIC"], "o-")
ax[1].axvline(best_k, color="red", ls="--", label=f"выбрано k = {best_k}")
ax[1].set_xlabel("Степень полинома")
ax[1].set_ylabel("BIC")
ax[1].set_title("Выбор степени по критерию BIC")
ax[1].legend()
fig.tight_layout()
plt.show()

trend = fits[best_k]
x_det = x - (trend - trend[0])       # сигнал после вычитания дрейфа
print(f"После вычитания дрейфа: среднее = {x_det.mean():.3f} °C, СКО = {x_det.std(ddof=1):.3f} °C "
      f"(до: {x.std(ddof=1):.3f} °C)")
print(f"Оценка уровня в момент включения p(0) = {trend[0]:.3f} °C (эталон {CLEAN_LEVEL:.1f} °C)")

# %% [markdown]
# ## 4. Реализация фильтров
#
# Все фильтры обрабатывают края так, будто сигнал продолжается крайним значением (режим `nearest`). Медианный фильтр `scipy.signal.medfilt` из методички на краях дополняет сигнал нулями и резко занижает первые и последние отсчёты, поэтому используется `scipy.ndimage.median_filter`.

# %%
def moving_average(data, window):
    """Скользящее среднее с нечётным окном, центрированное."""
    return ndimage.uniform_filter1d(data.astype(float), size=window, mode="nearest")


def median_filter(data, window):
    """Медианный фильтр с нечётным окном."""
    return ndimage.median_filter(data.astype(float), size=window, mode="nearest")


def exponential_smoothing(data, alpha):
    """Экспоненциальное сглаживание y[i] = alpha*x[i] + (1 - alpha)*y[i-1] (однопроходное, причинное)."""
    result = np.empty(data.size)
    result[0] = data[0]
    for i in range(1, data.size):
        result[i] = alpha * data[i] + (1 - alpha) * result[i - 1]
    return result


def snr_db(signal):
    """Оценка SNR по методичке: 20·lg(среднее / СКО)."""
    return 20 * np.log10(np.mean(signal) / np.std(signal))


def metrics(name, base, filtered, clean=CLEAN_LEVEL):
    err = filtered - clean
    return {"метод": name, "СКО, °C": np.std(filtered, ddof=1),
            "улучшение СКО, %": (np.std(base) - np.std(filtered)) / np.std(base) * 100,
            "SNR, дБ": snr_db(filtered), "прирост SNR, дБ": snr_db(filtered) - snr_db(base),
            "RMSE к эталону, °C": np.sqrt(np.mean(err ** 2)), "max |ошибка|, °C": np.max(np.abs(err))}

# %% [markdown]
# ## 5. Сравнение методов на сигнале после вычитания дрейфа

# %%
variants = [("Без фильтра", x_det)]
variants += [(f"MA({w})", moving_average(x_det, w)) for w in (3, 5, 7, 11, 21)]
variants += [(f"Median({w})", median_filter(x_det, w)) for w in (3, 5, 7)]
variants += [(f"ES(α={a})", exponential_smoothing(x_det, a)) for a in (0.1, 0.3, 0.5, 0.7)]
table = pd.DataFrame([metrics(name, x_det, y) for name, y in variants])
display(table.round(3))

# %%
fig, ax = plt.subplots(4, 1, figsize=(11, 11), sharex=True)
ax[0].plot(t, x, ".", ms=2, color="tab:gray", label="исходный (с дрейфом)")
ax[0].plot(t, x_det, ".", ms=2, color="tab:blue", label="после вычитания дрейфа")
ax[0].axhline(CLEAN_LEVEL, color="green", ls="--", label="эталон")
ax[0].set_title("Исходный сигнал и сигнал после вычитания дрейфа")
for i, (name, y, color) in enumerate([("MA(11)", moving_average(x_det, 11), "tab:red"),
                                      ("Median(7)", median_filter(x_det, 7), "tab:green"),
                                      ("ES(α=0.1)", exponential_smoothing(x_det, 0.1), "tab:purple")], start=1):
    ax[i].plot(t, x_det, ".", ms=2, color="tab:blue", alpha=0.3, label="после вычитания дрейфа")
    ax[i].plot(t, y, "-", lw=1.5, color=color, label=name)
    ax[i].axhline(CLEAN_LEVEL, color="green", ls="--", label="эталон")
    ax[i].set_title(name)
for a in ax:
    a.set_ylabel("°C")
    a.legend(fontsize=8, loc="upper left")
ax[-1].set_xlabel("Время, с")
fig.tight_layout()
plt.show()

# %% [markdown]
# **Остатки** (разность сигнала после вычитания дрейфа и отфильтрованного) показывают, что именно удалил фильтр. Если в остатках нет медленных волн, фильтр убрал только шум и не исказил полезный уровень.

# %%
fig, ax = plt.subplots(1, 3, figsize=(13, 3.6), sharey=True)
for a, (name, y) in zip(ax, [("MA(11)", moving_average(x_det, 11)), ("Median(7)", median_filter(x_det, 7)),
                             ("ES(α=0.1)", exponential_smoothing(x_det, 0.1))]):
    resid = x_det - y
    a.plot(t, resid, ".", ms=2)
    a.plot(t, moving_average(resid, 61), "r-", lw=1.5, label="тренд остатков (MA 61)")
    a.set_title(f"Остатки {name}: СКО {resid.std():.3f} °C")
    a.set_xlabel("Время, с")
    a.legend(fontsize=8)
ax[0].set_ylabel("°C")
fig.tight_layout()
plt.show()

# %% [markdown]
# ## 6. Автоматический подбор параметров (поиск по сетке)
#
# Критерий - RMSE отфильтрованного сигнала относительно эталонного неискажённого сигнала. Сначала поиск выполнен без ограничений: окна от 1 до 121 отсчёта, α от 0,01 до 0,99.

# %%
WINDOWS = list(range(1, 122, 2))
ALPHAS = np.round(np.arange(0.01, 1.0, 0.01), 2)
grid_ma = {w: metrics("", x_det, moving_average(x_det, w))["RMSE к эталону, °C"] for w in WINDOWS}
grid_med = {w: metrics("", x_det, median_filter(x_det, w))["RMSE к эталону, °C"] for w in WINDOWS}
grid_es = {a: metrics("", x_det, exponential_smoothing(x_det, a))["RMSE к эталону, °C"] for a in ALPHAS}
free = {"MA": min(grid_ma, key=grid_ma.get), "Median": min(grid_med, key=grid_med.get),
        "ES": min(grid_es, key=grid_es.get)}
print(f"Без ограничений: MA({free['MA']}) RMSE {grid_ma[free['MA']]:.4f}; "
      f"Median({free['Median']}) RMSE {grid_med[free['Median']]:.4f}; "
      f"ES(α={free['ES']}) RMSE {grid_es[free['ES']]:.4f} °C")

# %% [markdown]
# Оптимум скользящего среднего оказался на краю сетки: после вычитания дрейфа эталонный сигнал постоянен, и любое усиление сглаживания уменьшает ошибку. Такой критерий выбирает бесконечное окно, а фильтр с окном 121 с перестанет замечать реальные изменения температуры воздуха. Для задачи компенсации HC-SR04 это недопустимо, поэтому в критерий добавлено ограничение на быстродействие.
#
# **Ограничение:** время нарастания переходной характеристики фильтра (от 10% до 90% скачка) не больше **20 с**. Температура воздуха в помещении меняется медленнее 0,05 °C/с, значит за 20 с запаздывания ошибка не превысит 1 °C, что даёт 0,17% по расстоянию у HC-SR04. Время нарастания измеряется подачей на фильтр единичного скачка.

# %%
T_RISE_MAX = 20.0


def rise_time(filter_fn):
    """Время нарастания 10-90% отклика фильтра на единичный скачок, с."""
    step = np.r_[np.zeros(300), np.ones(300)]
    y = filter_fn(step)
    return (np.argmax(y >= 0.9) - np.argmax(y >= 0.1)) / FS


rise = {"MA": {w: rise_time(lambda s, w=w: moving_average(s, w)) for w in WINDOWS},
        "Median": {w: rise_time(lambda s, w=w: median_filter(s, w)) for w in WINDOWS},
        "ES": {a: rise_time(lambda s, a=a: exponential_smoothing(s, a)) for a in ALPHAS}}
grids = {"MA": grid_ma, "Median": grid_med, "ES": grid_es}
best = {}
for name in grids:
    allowed = {p: r for p, r in grids[name].items() if rise[name][p] <= T_RISE_MAX}
    best[name] = min(allowed, key=allowed.get)
best_ma, best_med, best_es = best["MA"], best["Median"], best["ES"]

# Комбинация Median(k) -> MA(L): медиана гасит одиночные выбросы и сохраняет фронты, среднее - гауссовский шум
combo = {}
for k in (3, 5, 7, 9, 11):
    for L in WINDOWS:
        f_combo = lambda s, k=k, L=L: moving_average(median_filter(s, k), L)
        combo[(k, L)] = (metrics("", x_det, f_combo(x_det))["RMSE к эталону, °C"], rise_time(f_combo))
allowed_combo = {p: v[0] for p, v in combo.items() if v[1] <= T_RISE_MAX}
best_combo = min(allowed_combo, key=allowed_combo.get)

search = pd.DataFrame([
    {"фильтр": "MA", "без ограничений": f"MA({free['MA']})", "RMSE": grid_ma[free["MA"]],
     "t нарастания, с": rise["MA"][free["MA"]],
     "с ограничением 20 с": f"MA({best_ma})", "RMSE ": grid_ma[best_ma], "t нарастания, с ": rise["MA"][best_ma]},
    {"фильтр": "Median", "без ограничений": f"Median({free['Median']})", "RMSE": grid_med[free["Median"]],
     "t нарастания, с": rise["Median"][free["Median"]],
     "с ограничением 20 с": f"Median({best_med})", "RMSE ": grid_med[best_med],
     "t нарастания, с ": rise["Median"][best_med]},
    {"фильтр": "ES", "без ограничений": f"ES(α={free['ES']})", "RMSE": grid_es[free["ES"]],
     "t нарастания, с": rise["ES"][free["ES"]],
     "с ограничением 20 с": f"ES(α={best_es})", "RMSE ": grid_es[best_es], "t нарастания, с ": rise["ES"][best_es]},
    {"фильтр": "Median -> MA", "без ограничений": "-", "RMSE": np.nan, "t нарастания, с": np.nan,
     "с ограничением 20 с": f"Median({best_combo[0]}) -> MA({best_combo[1]})", "RMSE ": combo[best_combo][0],
     "t нарастания, с ": combo[best_combo][1]},
])
display(search.round(4))

fig, ax = plt.subplots(1, 3, figsize=(13, 3.8))
ax[0].plot(WINDOWS, [grid_ma[w] for w in WINDOWS], "-", label="MA")
ax[0].plot(WINDOWS, [grid_med[w] for w in WINDOWS], "-", label="Median")
ax[0].axvline(best_ma, color="tab:blue", ls=":", label=f"MA({best_ma}) при t ≤ 20 с")
ax[0].axvline(best_med, color="tab:orange", ls=":", label=f"Median({best_med}) при t ≤ 20 с")
ax[0].set_xlabel("Окно, отсчётов")
ax[0].set_ylabel("RMSE к эталону, °C")
ax[0].set_title("Окно скользящего среднего и медианы")
ax[0].legend(fontsize=7)
ax[1].plot(ALPHAS, [grid_es[a] for a in ALPHAS], "-", color="tab:purple")
ax[1].axvline(best_es, color="tab:purple", ls=":", label=f"α = {best_es} при t ≤ 20 с")
ax[1].set_xscale("log")
ax[1].set_xlabel("α")
ax[1].set_title("Экспоненциальное сглаживание")
ax[1].legend(fontsize=8)
ax[2].plot(WINDOWS, [rise["MA"][w] for w in WINDOWS], label="MA")
ax[2].plot(WINDOWS, [rise["Median"][w] for w in WINDOWS], label="Median")
ax[2].axhline(T_RISE_MAX, color="red", ls="--", label="ограничение 20 с")
ax[2].set_xlabel("Окно, отсчётов")
ax[2].set_ylabel("Время нарастания, с")
ax[2].set_title("Быстродействие фильтров")
ax[2].legend(fontsize=8)
fig.tight_layout()
plt.show()

# %% [markdown]
# ## 7. Итоговое сравнение с эталонным сигналом
#
# В таблицу добавлены: фильтрация исходного сигнала без вычитания дрейфа (чтобы показать, зачем нужен этот шаг) и найденные по сетке параметры.

# %%
final = [("Исходный, без обработки", x),
         (f"MA({best_ma}) без вычитания дрейфа", moving_average(x, best_ma)),
         ("Дрейф вычтен, без фильтра", x_det),
         (f"Дрейф вычтен + MA({best_ma})", moving_average(x_det, best_ma)),
         (f"Дрейф вычтен + Median({best_med})", median_filter(x_det, best_med)),
         (f"Дрейф вычтен + ES(α={best_es})", exponential_smoothing(x_det, best_es)),
         (f"Дрейф вычтен + Median({best_combo[0]}) -> MA({best_combo[1]})",
          moving_average(median_filter(x_det, best_combo[0]), best_combo[1]))]
final_table = pd.DataFrame([metrics(name, x, y) for name, y in final])
final_table = final_table.rename(columns={"улучшение СКО, %": "улучшение СКО к исходному, %",
                                          "прирост SNR, дБ": "прирост SNR к исходному, дБ"})
display(final_table.round(3))

fig, ax = plt.subplots(figsize=(11, 4.2))
ax.plot(t, x, ".", ms=2, color="tab:gray", alpha=0.5, label="исходный")
ax.plot(t, moving_average(x, best_ma), "-", color="tab:orange", lw=1.5, label=f"MA({best_ma}) без вычитания дрейфа")
ax.plot(t, moving_average(median_filter(x_det, best_combo[0]), best_combo[1]), "-", color="tab:red", lw=2,
        label=f"дрейф вычтен + Median({best_combo[0]}) -> MA({best_combo[1]})")
ax.axhline(CLEAN_LEVEL, color="green", ls="--", label="эталон 23,2 °C")
ax.set_xlabel("Время, с")
ax.set_ylabel("Температура, °C")
ax.set_title("Сравнение с эталонным неискажённым сигналом")
ax.legend(fontsize=8)
fig.tight_layout()
plt.show()

# %% [markdown]
# ## 8. Спектральный анализ (БПФ)
#
# Амплитудный спектр считается для отклонений от среднего, чтобы постоянная составляющая не заслоняла остальное. Частотная ось - до частоты Найквиста 0,5 Гц.

# %%
def spectrum(signal):
    s = signal - signal.mean()
    amp = np.abs(np.fft.rfft(s)) / s.size * 2
    freq = np.fft.rfftfreq(s.size, d=1 / FS)
    return freq[1:], amp[1:]


fig, ax = plt.subplots(1, 2, figsize=(13, 4))
for name, sig, color in [("исходный", x, "tab:gray"), ("дрейф вычтен", x_det, "tab:blue"),
                         (f"дрейф вычтен + MA({best_ma})", moving_average(x_det, best_ma), "tab:red")]:
    f, a = spectrum(sig)
    ax[0].loglog(f, a, "-", lw=1, color=color, label=name)
ax[0].set_xlabel("Частота, Гц")
ax[0].set_ylabel("Амплитуда, °C")
ax[0].set_title("Амплитудные спектры")
ax[0].legend(fontsize=8)

# АЧХ фильтров: отношение спектров выхода и входа, теоретическая АЧХ скользящего среднего
f, a_in = spectrum(x_det)
for name, y, color in [(f"MA({best_ma})", moving_average(x_det, best_ma), "tab:red"),
                       (f"Median({best_med})", median_filter(x_det, best_med), "tab:green"),
                       (f"ES(α={best_es})", exponential_smoothing(x_det, best_es), "tab:purple")]:
    _, a_out = spectrum(y)
    ax[1].semilogy(f, moving_average(a_out, 9) / moving_average(a_in, 9), "-", color=color, lw=1, label=name)
L = best_ma
h_ma = np.abs(np.sin(np.pi * f * L / FS) / (L * np.sin(np.pi * f / FS)))
ax[1].semilogy(f, h_ma, "k--", lw=1, label=f"теория MA({L})")
ax[1].set_ylim(1e-3, 2)
ax[1].set_xlabel("Частота, Гц")
ax[1].set_ylabel("|H(f)|")
ax[1].set_title("Оценка АЧХ фильтров по данным")
ax[1].legend(fontsize=8)
fig.tight_layout()
plt.show()

f, a_raw = spectrum(x)
_, a_det = spectrum(x_det)
low = f < 0.01
print(f"Доля амплитуды ниже 0,01 Гц: исходный {a_raw[low].sum() / a_raw.sum() * 100:.1f}%, "
      f"после вычитания дрейфа {a_det[low].sum() / a_det.sum() * 100:.1f}%")
print(f"Средняя амплитуда шума на 0,1-0,5 Гц: {a_det[f > 0.1].mean():.4f} °C")

# %% [markdown]
# ## 9. Анализ и выводы
#
# **Таблица 1 - Итоговые показатели (эталон 23,2 °C, ограничение быстродействия 20 с)**
#
# | Обработка | СКО, °C | Прирост SNR, дБ | RMSE к эталону, °C | max ошибка, °C |
# | :--- | :--- | :--- | :--- | :--- |
# | Исходный сигнал | 0,357 | 0 | 0,945 | 1,53 |
# | MA(25) без вычитания дрейфа | 0,325 | +0,8 | 0,932 | 1,27 |
# | Дрейф вычтен (полином 3-й степени) | 0,156 | +6,9 | 0,160 | 0,47 |
# | Дрейф вычтен + MA(25) | 0,033 | +20,4 | 0,047 | 0,14 |
# | Дрейф вычтен + Median(75) | 0,040 | +18,7 | 0,047 | 0,30 |
# | Дрейф вычтен + ES(α = 0,11) | 0,047 | +17,4 | 0,056 | 0,30 |
# | Дрейф вычтен + Median(5) -> MA(25) | 0,034 | +20,1 | 0,047 | 0,15 |
#
# 1. **Дрейф важнее шума.** В исходном сигнале основная ошибка - медленный дрейф (+1,25 °C за 10 мин), а не шум: RMSE относительно эталона 0,945 °C при СКО шума около 0,15 °C. Обычная фильтрация дрейф не убирает: скользящее среднее с окном 25 без вычитания дрейфа уменьшило RMSE лишь с 0,945 до 0,932 °C. В спектре дрейф сосредоточен ниже 0,01 Гц (17,2% суммарной амплитуды), то есть в той же полосе, где находится полезный сигнал, поэтому частотный фильтр отделить его не может.
# 2. **Вычитание дрейфа.** Дрейф аппроксимирован полиномами степени 0-6. Критерий BIC выбрал степень 3: СКО остатков перестаёт снижаться (0,1565 °C), а ошибка восстановления дрейфа относительно истинного равна 0,040 °C. После вычитания p(t) - p(0) доля низкочастотной составляющей упала с 17,2% до 1,0%, СКО сигнала - с 0,357 до 0,156 °C (на 56%), RMSE - с 0,945 до 0,160 °C.
# 3. **Сравнение методов при одинаковых параметрах.** На гауссовском шуме после вычитания дрейфа скользящее среднее эффективнее медианного фильтра с тем же окном: MA(5) снижает СКО на 54%, Median(5) - на 45%; MA(11) даёт прирост SNR 10,2 дБ, Median(7) - 6,4 дБ. Экспоненциальное сглаживание с α = 0,1 по СКО сопоставимо с MA(11) (-71% и +10,6 дБ). Остатки всех трёх фильтров не содержат медленных волн, значит фильтры убрали только шум. Спектр шума равномерный (около 0,011 °C на 0,1-0,5 Гц), то есть шум белый, а оценённая по данным АЧХ скользящего среднего совпадает с теоретической |sin(πfL) / (L·sin(πf))|.
# 4. **Поиск по сетке.** Без ограничений критерий RMSE выбирает предельное сглаживание (MA с окном 121 - край сетки, время нарастания 96 с), потому что после вычитания дрейфа эталон постоянен. С ограничением на время нарастания 20 с найдены MA(25), ES(α = 0,11) и Median(75). Медианный фильтр не размывает фронт скачка (время нарастания 0 с), поэтому допускает большое окно и даёт тот же RMSE 0,047 °C. Комбинация Median(5) -> MA(25) выигрыша не дала: импульсных помех в этом сигнале нет, и медиане нечего подавлять. Её стоит применять на данных с выбросами, как в занятиях № 4 и № 5.
# 5. **Предел точности.** Все лучшие варианты упираются в RMSE около 0,047 °C. Это сумма остаточного шума (СКО 0,033 °C) и ошибки оценки уровня p(0) = 23,236 °C вместо 23,2 °C (+0,036 °C): √(0,033² + 0,036²) ≈ 0,049 °C. Дальнейшее усиление фильтрации почти ничего не даёт, точность ограничена качеством модели дрейфа. Итог - снижение RMSE в 20 раз (с 0,945 до 0,047 °C) и прирост SNR на 20 дБ.
# 6. **Рекомендации для стенда HC-SR04.** Для обработки записанных данных подходит цепочка «полином 3-й степени -> MA(25)». В реальном времени полином по всей записи недоступен, а центрированные MA и медиана используют будущие отсчёты. Поэтому на микроконтроллере рекомендуется: устранить причину дрейфа (вынести LM35 на шлейфе подальше от стабилизатора, выждать 10 мин прогрева) и применять экспоненциальное сглаживание с α ≈ 0,1. Оно однопроходное, не требует буфера и укладывается в 20 с запаздывания. Оставшаяся ошибка 0,05 °C даёт ошибку дальномера всего 0,008%, а неустранённый дрейф 1,25 °C дал бы 0,22% (2,2 мм на 1 м).
#
# ## Список литературы
#
# 1. Смит, С. Цифровая обработка сигналов. Практическое руководство для инженеров и научных работников / С. Смит ; пер. с англ. — Москва : Додэка-XXI, 2012. — 720 с.
# 2. Лайонс, Р. Цифровая обработка сигналов / Р. Лайонс ; пер. с англ. — 2-е изд. — Москва : Бином-Пресс, 2006. — 656 с.
# 3. Петин, В. А. Проекты с использованием контроллера Arduino / В. А. Петин. — 4-е изд. — Санкт-Петербург : БХВ-Петербург, 2021. — 480 с.
# 4. LM35 Precision Centigrade Temperature Sensors : Datasheet SNIS159H / Texas Instruments. — 2017. — URL: https://www.ti.com/lit/ds/symlink/lm35.pdf (дата обращения: 01.12.2026).
# 5. SciPy Documentation. Multidimensional image processing (scipy.ndimage). — URL: https://docs.scipy.org/doc/scipy/reference/ndimage.html (дата обращения: 01.12.2026).
