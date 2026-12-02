"""Расчётный эксперимент для статьи (занятие 9).

Факторный план из занятия 1: температура 10 / 23 / 40 °C x дистанция 30 / 80 / 150 / 200 см x 50 замеров,
три алгоритма: C1 - постоянная скорость 343 м/с, C2 - c(T) по LM35, C3 - c(T) + медианный фильтр (окно 5).
Модель датчиков та же, что в занятии 4 (HC-SR04 + LM35, ложные и потерянные эхо, квантование pulseIn и АЦП).

Запуск из папки "6. teamwork":  .venv\\Scripts\\python.exe tools\\lab9_experiment.py
Результат: lab9/figures/*.png, lab9/experiment_results.csv, сводка в консоли.
"""
from pathlib import Path

import matplotlib
import numpy as np
import pandas as pd
from scipy import ndimage

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

OUT = Path(__file__).resolve().parent.parent / "lab9"
FIG = OUT / "figures"
FIG.mkdir(parents=True, exist_ok=True)
plt.rcParams.update({"font.family": "Times New Roman", "font.size": 11, "axes.grid": True, "grid.alpha": 0.3,
                     "figure.dpi": 150})

rng = np.random.default_rng(9)
TEMPS = [10.0, 23.0, 40.0]
DISTS = [30.0, 80.0, 150.0, 200.0]
N = 50
C_FIXED = 343.0
COMPARATOR_US, JITTER_US, STEP_US = 12.0, 8.0, 4
P_FALSE, P_LOST = 0.02, 0.01
LM35_BIAS, LM35_NOISE_MV, VREF, ADC_MAX = 0.2, 1.5, 1100.0, 1023


def c_of_t(temp):
    return 331.3 + 0.606 * temp


def measure(dist, temp):
    """N синхронных замеров: длительность эха (мкс) и температура LM35 (°C)."""
    echo = np.empty(N)
    tmp = np.empty(N)
    for i in range(N):
        t_air = temp + rng.normal(0, 0.05)
        code = np.clip(np.round((10 * (t_air + LM35_BIAS) + rng.normal(0, LM35_NOISE_MV)) / VREF * ADC_MAX), 0, ADC_MAX)
        tmp[i] = code * VREF / ADC_MAX / 10
        u = rng.random()
        if u < P_LOST:
            echo[i] = 0
            continue
        d = rng.uniform(0.35, 0.8) * dist if u < P_LOST + P_FALSE else dist
        e = 2 * d / 100 / c_of_t(t_air) * 1e6 + COMPARATOR_US + rng.normal(0, JITTER_US)
        echo[i] = round(e / STEP_US) * STEP_US
    return echo, tmp


def to_cm(echo, speed):
    return echo * speed * 100 / 2 / 1e6


raw = []
for temp in TEMPS:
    for dist in DISTS:
        echo, tmp = measure(dist, temp)
        raw.append((temp, dist, echo, tmp))

# Калибровка нуля (план занятия 1): постоянный сдвиг оценивается при 23 °C на эталонной дистанции 30 см
# по алгоритму C2 без выбросов (медиана устойчива к ложным эхо)
_, _, echo_cal, tmp_cal = next(r for r in raw if r[0] == 23.0 and r[1] == 30.0)
ok = echo_cal > 0
zero_offset = np.median(to_cm(echo_cal[ok], c_of_t(tmp_cal[ok]))) - 30.0

rows, series = [], {}
for temp, dist, echo, tmp in raw:
    valid = echo > 0                                         # потерянные эхо (0) отбрасываются во всех алгоритмах
    c1 = to_cm(echo[valid], C_FIXED) - zero_offset
    c2 = to_cm(echo[valid], c_of_t(tmp[valid])) - zero_offset
    c3 = ndimage.median_filter(c2, size=5, mode="nearest")
    series[(temp, dist)] = (c1, c2, c3)
    for name, d in (("C1", c1), ("C2", c2), ("C3", c3)):
        err = d - dist
        core = np.abs(err - np.median(err)) <= 2.0          # без грубых выбросов (ложных эхо)
        rows.append({"T": temp, "D": dist, "alg": name,
                     "bias": np.median(err),                  # систематическая ошибка (устойчивая оценка)
                     "mean_err": np.mean(err), "sko_core": np.std(err[core], ddof=1),
                     "max_abs": np.max(np.abs(err)), "n_outliers": int((~core).sum()), "n": d.size})
res = pd.DataFrame(rows)
res.to_csv(OUT / "experiment_results.csv", index=False, float_format="%.4f")

print(f"Калибровка нуля: {zero_offset:+.3f} см")
pivot = res.pivot_table(index=["T", "D"], columns="alg", values=["bias", "sko_core", "max_abs", "n_outliers"]).round(3)
print(pivot.to_string())

# Критерии гипотезы занятия 1
for temp in (10.0, 40.0):
    b1 = res[(res["T"] == temp) & (res["alg"] == "C1")]["bias"].abs().mean()
    b3 = res[(res["T"] == temp) & (res["alg"] == "C3")]["bias"].abs().mean()
    print(f"T = {temp:.0f} °C: средн. |смещение| C1 = {b1:.3f} см, C3 = {b3:.3f} см, снижение {(1 - b3 / b1) * 100:.1f}%")
print("Макс. |ошибка| C3 по всем 12 точкам:", round(res[res["alg"] == "C3"]["max_abs"].max(), 3), "см")
print("Макс. |ошибка| C2 по всем 12 точкам:", round(res[res["alg"] == "C2"]["max_abs"].max(), 3), "см")
print("Макс. |смещение| C3:", round(res[res["alg"] == "C3"]["bias"].abs().max(), 3), "см")
print("Макс. |смещение| C2:", round(res[res["alg"] == "C2"]["bias"].abs().max(), 3), "см")
print("Выбросов C1/C2/C3:", res.groupby("alg")["n_outliers"].sum().to_dict(), "из", res[res["alg"] == "C1"]["n"].sum())
for alg in ("C1", "C2", "C3"):
    print(alg, "СКО без выбросов: от", round(res[res["alg"] == alg]["sko_core"].min(), 3),
          "до", round(res[res["alg"] == alg]["sko_core"].max(), 3))

# Рисунок 1: смещение от температуры при 200 см
styles = {"C1": ("o-", "C1: c = 343 м/с"), "C2": ("s--", "C2: c(T) по LM35"), "C3": ("^-", "C3: c(T) + медиана (5)")}
fig, ax = plt.subplots(1, 2, figsize=(8.6, 3.3))
for alg, (st, label) in styles.items():
    part = res[(res["D"] == 200.0) & (res["alg"] == alg)]
    ax[0].plot(part["T"], part["bias"], st, label=label)
    part = res[(res["T"] == 40.0) & (res["alg"] == alg)]
    ax[1].plot(part["D"], part["bias"], st, label=label)
for a in ax:
    a.axhline(0, color="black", lw=0.8)
    a.axhspan(-0.5, 0.5, color="green", alpha=0.08)
ax[0].set_xlabel("Температура воздуха, °C")
ax[0].set_ylabel("Систематическая ошибка, см")
ax[0].set_title("а) дистанция 200 см", fontsize=11)
ax[1].set_xlabel("Эталонная дистанция, см")
ax[1].set_title("б) температура 40 °C", fontsize=11)
ax[1].legend(fontsize=8.5, loc="lower left")
fig.tight_layout()
fig.savefig(FIG / "fig1_bias.png", dpi=200)

# Рисунок 2: последовательность 50 замеров при 40 °C и 200 см
c1, c2, c3 = series[(40.0, 200.0)]
fig, ax = plt.subplots(figsize=(8.6, 3.0))
idx = np.arange(c1.size)
ax.plot(idx, c1, "o", ms=3.5, color="tab:gray", label="C1: c = 343 м/с")
ax.plot(idx, c2, ".", ms=5, color="tab:blue", label="C2: c(T)")
ax.plot(idx, c3, "-", lw=1.8, color="tab:red", label="C3: c(T) + медиана (5)")
ax.axhline(200, color="green", ls="--", lw=1, label="эталон 200 см")
low = np.flatnonzero(c2 < 185)
for i in low:
    ax.annotate(f"ложное эхо: {c2[i]:.0f} см", xy=(i, 185.3), xytext=(i + 2, 188.5), fontsize=8.5,
                arrowprops={"arrowstyle": "->", "lw": 0.8})
    ax.plot(i, 185.3, "v", color="tab:blue", ms=7)
ax.set_ylim(185, 203)
ax.set_xlabel("Номер замера")
ax.set_ylabel("Расстояние, см")
ax.legend(fontsize=8.5, ncol=2, loc="lower right")
fig.tight_layout()
fig.savefig(FIG / "fig2_series.png", dpi=200)

# Рисунок для презентации: синхронные пары из занятия 4
lab4 = pd.read_csv(OUT.parent / "lab4" / "sync_hcsr04_lm35.csv")
ok4 = (lab4["echo_us"] > 0) & (lab4["distance_cm"] > 90)
ok4 &= (lab4.groupby("mode")["temperature_c"].transform(lambda s: (s - s.median()).abs()) <= 1.0)
d_comp = lab4["echo_us"] * c_of_t(lab4["temperature_c"]) * 100 / 2 / 1e6
fig, ax = plt.subplots(figsize=(6.2, 3.4))
for mode, color in (("A", "tab:blue"), ("B", "tab:red")):
    m = ok4 & (lab4["mode"] == mode)
    ax.plot(lab4.loc[m, "temperature_c"], lab4.loc[m, "distance_cm"], "o", ms=3, alpha=0.4, color=color)
    ax.plot(lab4.loc[m, "temperature_c"], d_comp[m], "s", ms=3, alpha=0.4, color="tab:green")
tt = np.linspace(20, 43, 50)
ax.plot(tt, 100 * C_FIXED / c_of_t(tt), "k--", lw=1, label="без компенсации: 100·343/c(T)")
ax.plot([], [], "o", color="tab:blue", label="C1: c = 343 м/с, 23 °C")
ax.plot([], [], "o", color="tab:red", label="C1: c = 343 м/с, 40 °C")
ax.plot([], [], "s", color="tab:green", label="C2: c(T) по LM35")
ax.axhline(100, color="green", lw=0.8)
ax.set_xlabel("Температура LM35, °C")
ax.set_ylabel("Расстояние HC-SR04, см")
ax.legend(fontsize=8.5, loc="lower left")
fig.tight_layout()
fig.savefig(FIG / "fig_sync_lab4.png", dpi=200)
print("Рисунки:", sorted(p.name for p in FIG.glob("*.png")))
