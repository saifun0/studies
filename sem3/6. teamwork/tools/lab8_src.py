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
# **ОТЧЁТ ПО ПРАКТИЧЕСКОМУ ЗАНЯТИЮ № 8**<br>
# Тема занятия: «Аппроксимация экспериментальных данных методом наименьших квадратов (МНК)»<br>
# Данные: спектр люминесценции (гауссов пик), зависимость интенсивности от длины волны<br>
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
# **Вариант 8 (повышенный уровень):** спектр люминесценции (гауссов пик); x - длина волны λ, нм; y - интенсивность; дополнительное задание - аппроксимировать гауссианом через МНК.
#
# **Исходные данные.** Спектр фотолюминесценции зелёного люминофора записан малогабаритным спектрометром в диапазоне 450-610 нм с шагом 4 нм (41 точка). Из каждого отсчёта уже вычтен темновой сигнал, поэтому вдали от пика интенсивность колеблется около нуля и может быть слегка отрицательной. Интенсивность дана в относительных единицах (отсчёты АЦП спектрометра). Данные смоделированы: известная форма пика позволяет проверить, насколько точно разные модели восстанавливают параметры.
#
# Форма полосы люминесценции описывается функцией Гаусса:
#
# I(λ) = A · exp(−(λ − μ)² / (2σ²)),
#
# где A - амплитуда, μ - длина волны максимума, σ - ширина. Полная ширина на половине высоты FWHM = 2√(2 ln 2)·σ ≈ 2,355σ.
#
# **Цель:** построить линейную и полиномиальные модели, оценить их качество (MSE, RMSE, MAE, R²), выбрать степень полинома кросс-валидацией, линеаризовать гауссиан логарифмированием и найти его параметры обычным МНК, сравнить все модели и рассчитать параметры пика (μ, FWHM, A).

# %%
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from IPython.display import display
from scipy.optimize import curve_fit
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import KFold, LeaveOneOut

%matplotlib inline
plt.rcParams.update({"figure.dpi": 100, "axes.grid": True, "grid.alpha": 0.3, "font.size": 10})
pd.set_option("display.max_columns", 50)

# Параметры, с которыми смоделирован спектр (в реальном опыте неизвестны)
A_TRUE, MU_TRUE, SIGMA_TRUE, NOISE = 1000.0, 532.0, 18.0, 12.0
rng = np.random.default_rng(88)
lam = np.arange(450, 611, 4).astype(float)
intensity = A_TRUE * np.exp(-(lam - MU_TRUE) ** 2 / (2 * SIGMA_TRUE ** 2)) + rng.normal(0, NOISE, lam.size)
pd.DataFrame({"lambda_nm": lam, "intensity": np.round(intensity, 1)}).to_csv("luminescence_spectrum.csv", index=False)

df = pd.read_csv("luminescence_spectrum.csv")
x, y = df["lambda_nm"].to_numpy(), df["intensity"].to_numpy()
print(f"Точек: {x.size}, диапазон {x.min():.0f}-{x.max():.0f} нм, шаг {x[1] - x[0]:.0f} нм")
print(f"Максимум: {y.max():.1f} при λ = {x[np.argmax(y)]:.0f} нм; отрицательных значений: {(y < 0).sum()}")
display(df.T.iloc[:, :21])
display(df.T.iloc[:, 21:])

# %%
def quality(y_true, y_pred, n_params):
    mse = mean_squared_error(y_true, y_pred)
    n = y_true.size
    return {"MSE": mse, "RMSE": np.sqrt(mse), "MAE": mean_absolute_error(y_true, y_pred),
            "R²": r2_score(y_true, y_pred),
            "AIC": n * np.log(mse) + 2 * n_params, "BIC": n * np.log(mse) + n_params * np.log(n)}


fig, ax = plt.subplots(figsize=(10, 4))
ax.plot(x, y, "o", ms=5, label="экспериментальные точки")
ax.axhline(0, color="black", lw=0.8)
ax.set_xlabel("Длина волны λ, нм")
ax.set_ylabel("Интенсивность, отн. ед.")
ax.set_title("Спектр люминесценции")
ax.legend()
fig.tight_layout()
plt.show()

# %% [markdown]
# ## 2. Линейная регрессия (базовый уровень)
#
# Модель I = a·λ + b. Коэффициенты считаются по формулам МНК a = (nΣxy − ΣxΣy) / (nΣx² − (Σx)²), b = (Σy − aΣx) / n и проверяются через `np.polyfit`.

# %%
n = x.size
a = (n * np.sum(x * y) - x.sum() * y.sum()) / (n * np.sum(x ** 2) - x.sum() ** 2)
b = (y.sum() - a * x.sum()) / n
a_pf, b_pf = np.polyfit(x, y, 1)
y_lin = a * x + b
print(f"Формулы МНК: a = {a:.4f}, b = {b:.2f};  np.polyfit: a = {a_pf:.4f}, b = {b_pf:.2f}")
print(f"Уравнение: I = {a:.4f}·λ + {b:.2f}")
lin_q = quality(y, y_lin, 2)
print(f"MSE = {lin_q['MSE']:.1f}, RMSE = {lin_q['RMSE']:.1f}, R² = {lin_q['R²']:.4f}")
print(f"Предсказание при λ = 550 нм: {a * 550 + b:.1f} отн. ед.")

# %% [markdown]
# ## 3. Полиномиальная регрессия степени 2 (средний уровень)

# %%
# Длина волны нормируется к отрезку [-1, 1]: при λ ~ 500 нм степени λ⁶ ~ 10¹⁶ дают плохо обусловленную матрицу
X0, XS = (x.max() + x.min()) / 2, (x.max() - x.min()) / 2
z = (x - X0) / XS
c2 = np.polyfit(z, y, 2)
y_q = np.polyval(c2, z)
q_q = quality(y, y_q, 3)
print(f"Квадратичная модель: MSE = {q_q['MSE']:.1f}, RMSE = {q_q['RMSE']:.1f}, R² = {q_q['R²']:.4f}")
vertex = X0 - c2[1] / (2 * c2[0]) * XS
print(f"Вершина параболы: λ = {vertex:.1f} нм, I = {np.polyval(c2, (vertex - X0) / XS):.1f}")

xf = np.linspace(440, 620, 500)
zf = (xf - X0) / XS
fig, ax = plt.subplots(figsize=(10, 4.5))
ax.plot(x, y, "o", ms=5, label="эксперимент")
ax.plot(xf, a * xf + b, "-", label=f"линейная, R² = {lin_q['R²']:.3f}")
ax.plot(xf, np.polyval(c2, zf), "-", label=f"квадратичная, R² = {q_q['R²']:.3f}")
ax.axhline(0, color="black", lw=0.8)
ax.set_ylim(-500, 1150)
ax.set_xlabel("Длина волны λ, нм")
ax.set_ylabel("Интенсивность, отн. ед.")
ax.set_title("Линейная и квадратичная аппроксимация")
ax.legend()
fig.tight_layout()
plt.show()

# %% [markdown]
# ## 4. Выбор степени полинома: степени 1-12, кросс-валидация
#
# Качество на обучающих данных (MSE, R²) с ростом степени только улучшается, поэтому для выбора степени используется кросс-валидация: модель обучается на части точек и проверяется на отложенных. Применены 5-кратная кросс-валидация (5 разбиений, повторенная 20 раз с разным перемешиванием) и исключение по одной точке (LOO). Дополнительно рассчитаны информационные критерии AIC и BIC.

# %%
def cv_mse(degree, splitter):
    errs = []
    for train, test in splitter.split(z):
        coef = np.polyfit(z[train], y[train], degree)
        errs.append(np.mean((y[test] - np.polyval(coef, z[test])) ** 2))
    return np.mean(errs)


degrees = range(1, 13)
rows = []
for d in degrees:
    coef = np.polyfit(z, y, d)
    q = quality(y, np.polyval(coef, z), d + 1)
    kf = np.mean([cv_mse(d, KFold(5, shuffle=True, random_state=r)) for r in range(20)])
    rows.append({"степень": d, "MSE обуч.": q["MSE"], "R²": q["R²"], "MSE 5-fold CV": kf,
                 "MSE LOO": cv_mse(d, LeaveOneOut()), "AIC": q["AIC"], "BIC": q["BIC"]})
deg_table = pd.DataFrame(rows)
display(deg_table.round(4))
best_cv = int(deg_table.loc[deg_table["MSE 5-fold CV"].idxmin(), "степень"])
best_loo = int(deg_table.loc[deg_table["MSE LOO"].idxmin(), "степень"])
best_bic = int(deg_table.loc[deg_table["BIC"].idxmin(), "степень"])
print(f"Оптимальная степень: 5-fold CV -> {best_cv}, LOO -> {best_loo}, BIC -> {best_bic}")

# %%
fig, ax = plt.subplots(1, 2, figsize=(12, 4.3))
ax[0].semilogy(deg_table["степень"], deg_table["MSE обуч."], "o-", label="обучающая выборка")
ax[0].semilogy(deg_table["степень"], deg_table["MSE 5-fold CV"], "s-", label="5-fold CV")
ax[0].semilogy(deg_table["степень"], deg_table["MSE LOO"], "^-", label="LOO")
ax[0].axhline(NOISE ** 2, color="gray", ls="--", label=f"дисперсия шума {NOISE ** 2:.0f}")
ax[0].axvline(best_cv, color="red", ls=":", label=f"минимум CV: степень {best_cv}")
ax[0].set_xlabel("Степень полинома")
ax[0].set_ylabel("MSE (лог. шкала)")
ax[0].set_title("MSE от степени полинома")
ax[0].legend(fontsize=8)
ax[1].plot(deg_table["степень"], deg_table["R²"], "o-")
ax[1].set_xlabel("Степень полинома")
ax[1].set_ylabel("R² на обучающей выборке")
ax[1].set_title("R² от степени полинома")
ax[1].set_ylim(0, 1.02)
fig.tight_layout()
plt.show()

# %% [markdown]
# **Анализ переобучения.** Ниже полиномы оптимальной и избыточной степени построены на более широком интервале 440-620 нм (на 10 нм за пределами данных с каждой стороны) и на прореженных данных (обучение на каждой второй точке).

# %%
fig, ax = plt.subplots(1, 2, figsize=(12, 4.5))
for d, style in ((2, "-"), (best_cv, "-"), (12, "--")):
    ax[0].plot(xf, np.polyval(np.polyfit(z, y, d), zf), style, label=f"степень {d}")
ax[0].plot(x, y, "ko", ms=4, label="эксперимент")
ax[0].axvspan(440, 450, color="gray", alpha=0.15)
ax[0].axvspan(610, 620, color="gray", alpha=0.15, label="экстраполяция")
ax[0].set_ylim(-400, 1200)
ax[0].set_xlabel("λ, нм")
ax[0].set_ylabel("Интенсивность")
ax[0].set_title("Все 41 точка: интерполяция и экстраполяция")
ax[0].legend(fontsize=8)

train, test = np.arange(0, n, 2), np.arange(1, n, 2)
over_rows = []
for d, style in ((best_cv, "-"), (12, "--")):
    coef = np.polyfit(z[train], y[train], d)
    ax[1].plot(xf, np.polyval(coef, zf), style, label=f"степень {d}")
    over_rows.append({"степень": d,
                      "RMSE обучение (21 точка)": np.sqrt(np.mean((y[train] - np.polyval(coef, z[train])) ** 2)),
                      "RMSE проверка (20 точек)": np.sqrt(np.mean((y[test] - np.polyval(coef, z[test])) ** 2))})
ax[1].plot(x[train], y[train], "ko", ms=4, label="обучение")
ax[1].plot(x[test], y[test], "rx", ms=6, label="проверка")
ax[1].set_ylim(-400, 1200)
ax[1].set_xlabel("λ, нм")
ax[1].set_title("Обучение на каждой второй точке")
ax[1].legend(fontsize=8)
fig.tight_layout()
plt.show()
display(pd.DataFrame(over_rows).round(2))
for d in (best_cv, 12):
    print(f"Степень {d}: значения на краях экстраполяции I(440) = {np.polyval(np.polyfit(z, y, d), (440 - X0) / XS):.0f}, "
          f"I(620) = {np.polyval(np.polyfit(z, y, d), (620 - X0) / XS):.0f} (истинные ≈ 0)")

# %% [markdown]
# ## 5. Линеаризация гауссиана и МНК
#
# Логарифм функции Гаусса - парабола относительно λ:
#
# ln I = ln A − (λ − μ)² / (2σ²) = c₀ + c₁·λ + c₂·λ²,
#
# откуда σ = √(−1 / (2c₂)), μ = −c₁ / (2c₂), A = exp(c₀ − c₁² / (4c₂)).
#
# Логарифм определён только для положительных значений. На крыльях спектра сигнал сравним с шумом, поэтому в расчёт берутся точки с интенсивностью выше 10% максимума (≈ 8 СКО шума). Логарифмирование неравномерно меняет вес точек: погрешность ln I ≈ σ_шума / I, то есть слабые точки на крыльях дают огромный разброс. Поэтому кроме обычного МНК применён взвешенный МНК с весами wᵢ = Iᵢ (в `np.polyfit` вес умножает невязку, что эквивалентно делению на погрешность ln I).

# %%
def gauss(lam_nm, amp, mu, sigma):
    return amp * np.exp(-(lam_nm - mu) ** 2 / (2 * sigma ** 2))


def gauss_from_quadratic(c):
    c2_, c1_, c0_ = c
    sigma = np.sqrt(-1 / (2 * c2_))
    mu = -c1_ / (2 * c2_)
    amp = np.exp(c0_ - c1_ ** 2 / (4 * c2_))
    return amp, mu, sigma


mask = y > 0.1 * y.max()
xm, ym = x[mask] - 530, y[mask]          # сдвиг λ на 530 нм улучшает обусловленность
print(f"Точек выше 10% максимума: {mask.sum()} (λ от {x[mask].min():.0f} до {x[mask].max():.0f} нм)")

fits = {}
coef_u = np.polyfit(xm, np.log(ym), 2)
amp, mu, sig = gauss_from_quadratic(coef_u)
fits["Гаусс: ln-МНК без весов"] = (amp, mu + 530, sig)
coef_w = np.polyfit(xm, np.log(ym), 2, w=ym)
amp, mu, sig = gauss_from_quadratic(coef_w)
fits["Гаусс: ln-МНК с весами I"] = (amp, mu + 530, sig)

# Нелинейный МНК в исходных координатах по всем 41 точкам (эталон для сравнения)
p_nl, cov_nl = curve_fit(gauss, x, y, p0=fits["Гаусс: ln-МНК с весами I"])
fits["Гаусс: нелинейный МНК"] = tuple(p_nl)
err_nl = np.sqrt(np.diag(cov_nl))

fig, ax = plt.subplots(1, 2, figsize=(12, 4.3))
ax[0].plot(x[mask], np.log(ym), "o", label="ln I (точки выше 10%)")
xx = np.linspace(x[mask].min() - 4, x[mask].max() + 4, 200)
ax[0].plot(xx, np.polyval(coef_u, xx - 530), "-", label="парабола, МНК без весов")
ax[0].plot(xx, np.polyval(coef_w, xx - 530), "--", label="парабола, МНК с весами")
ax[0].set_xlabel("λ, нм")
ax[0].set_ylabel("ln I")
ax[0].set_title("Линеаризованные координаты")
ax[0].legend(fontsize=8)
ax[1].plot(x, y, "ko", ms=4, label="эксперимент")
for name, style in zip(fits, ("-", "--", ":")):
    ax[1].plot(xf, gauss(xf, *fits[name]), style, lw=1.8, label=name)
ax[1].set_xlabel("λ, нм")
ax[1].set_ylabel("Интенсивность")
ax[1].set_title("Гауссианы в исходных координатах")
ax[1].legend(fontsize=8)
fig.tight_layout()
plt.show()

par_rows = [{"модель": "истинные параметры", "A": A_TRUE, "μ, нм": MU_TRUE, "σ, нм": SIGMA_TRUE,
             "FWHM, нм": 2.3548 * SIGMA_TRUE}]
for name, (amp, mu, sig) in fits.items():
    par_rows.append({"модель": name, "A": amp, "μ, нм": mu, "σ, нм": sig, "FWHM, нм": 2.3548 * sig})
display(pd.DataFrame(par_rows).round(2))
print(f"Стандартные ошибки нелинейного МНК: A ± {err_nl[0]:.1f}, μ ± {err_nl[1]:.2f} нм, σ ± {err_nl[2]:.2f} нм")

# %% [markdown]
# ## 6. Сравнение всех моделей
#
# Все модели оцениваются по всем 41 точкам в исходных координатах. Для гауссиана через линеаризацию кросс-валидация выполнена так же: на каждом шаге параметры заново находятся по обучающим точкам.

# %%
def cv_gauss(method, n_rep=20):
    errs = []
    for r in range(n_rep):
        for train, test in KFold(5, shuffle=True, random_state=r).split(x):
            xt, yt = x[train], y[train]
            if method == "nl":
                p, _ = curve_fit(gauss, xt, yt, p0=(900, 530, 20))
            else:
                mk = yt > 0.1 * yt.max()
                w = yt[mk] if method == "w" else None
                c = np.polyfit(xt[mk] - 530, np.log(yt[mk]), 2, w=w)
                amp, mu, sig = gauss_from_quadratic(c)
                p = (amp, mu + 530, sig)
            errs.append(np.mean((y[test] - gauss(x[test], *p)) ** 2))
    return np.mean(errs)


comp = []
comp.append({"модель": "линейная", "параметров": 2, **quality(y, y_lin, 2),
             "MSE 5-fold CV": deg_table.loc[0, "MSE 5-fold CV"]})
for d in (2, best_cv):
    coef = np.polyfit(z, y, d)
    comp.append({"модель": f"полином степени {d}", "параметров": d + 1, **quality(y, np.polyval(coef, z), d + 1),
                 "MSE 5-fold CV": deg_table.loc[d - 1, "MSE 5-fold CV"]})
for name, key in (("Гаусс: ln-МНК без весов", "u"), ("Гаусс: ln-МНК с весами I", "w"), ("Гаусс: нелинейный МНК", "nl")):
    comp.append({"модель": name, "параметров": 3, **quality(y, gauss(x, *fits[name]), 3),
                 "MSE 5-fold CV": cv_gauss(key)})
comp = pd.DataFrame(comp)
display(comp.round(4))

# %% [markdown]
# **Остатки** лучших моделей. У адекватной модели остатки хаотично разбросаны около нуля в пределах ±2 СКО шума, без систематических волн.

# %%
fig, ax = plt.subplots(1, 3, figsize=(13, 3.6), sharey=True)
for a_, (name, pred) in zip(ax, [("полином степени 2", np.polyval(c2, z)),
                                  (f"полином степени {best_cv}", np.polyval(np.polyfit(z, y, best_cv), z)),
                                  ("Гаусс: ln-МНК с весами I", gauss(x, *fits["Гаусс: ln-МНК с весами I"]))]):
    resid = y - pred
    a_.stem(x, resid, basefmt="k-")
    a_.axhspan(-2 * NOISE, 2 * NOISE, color="green", alpha=0.1, label="±2 СКО шума")
    a_.set_title(f"{name}\nRMSE = {np.sqrt(np.mean(resid ** 2)):.1f}")
    a_.set_xlabel("λ, нм")
    a_.legend(fontsize=8)
ax[0].set_ylabel("Остаток, отн. ед.")
fig.tight_layout()
plt.show()

# %% [markdown]
# ## 7. Предсказание и параметры пика

# %%
amp, mu, sig = fits["Гаусс: ln-МНК с весами I"]
print(f"Гауссиан (ln-МНК с весами): максимум при λ = {mu:.1f} нм, A = {amp:.0f}, σ = {sig:.2f} нм, "
      f"FWHM = {2.3548 * sig:.1f} нм")
for lam_new in (510, 550, 575):
    print(f"λ = {lam_new} нм: гауссиан {gauss(lam_new, amp, mu, sig):.1f}, "
          f"полином степени {best_cv}: {np.polyval(np.polyfit(z, y, best_cv), (lam_new - X0) / XS):.1f}, "
          f"линейная: {a * lam_new + b:.1f}, истинное {gauss(lam_new, A_TRUE, MU_TRUE, SIGMA_TRUE):.1f}")

# %% [markdown]
# ## 8. Выводы
#
# **Таблица 1 - Сравнение моделей (41 точка, дисперсия шума 144)**
#
# | Модель | Параметров | RMSE | R² | MSE 5-fold CV |
# | :--- | :--- | :--- | :--- | :--- |
# | Линейная | 2 | 345,7 | 0,001 | 130 690 |
# | Полином степени 2 | 3 | 223,6 | 0,582 | 58 717 |
# | Полином степени 6 | 7 | 61,1 | 0,969 | 8 951 |
# | Полином степени 10 (оптимум CV) | 11 | 11,9 | 0,9988 | 3 294 |
# | Гауссиан, ln-МНК без весов | 3 | 11,1 | 0,9990 | 153 |
# | Гауссиан, ln-МНК с весами | 3 | 10,5 | 0,9991 | 131 |
# | Гауссиан, нелинейный МНК | 3 | 10,5 | 0,9991 | 130 |
#
# 1. **Линейная модель** (I = 0,2751·λ + 130,02) для спектра непригодна: R² = 0,001, то есть она не объясняет ничего, а прямая проходит почти горизонтально через средний уровень. Предсказание при 550 нм (281) отличается от истинного (607) более чем вдвое.
# 2. **Квадратичная модель** находит положение максимума (вершина параболы 531,0 нм), но не форму пика: R² = 0,58, на крыльях парабола уходит в отрицательные значения до −400.
# 3. **Выбор степени полинома.** На обучающих данных R² растёт до 0,999 при степени 12, поэтому такая оценка для выбора степени бесполезна. Пятикратная кросс-валидация и LOO дали оптимум при степени 10 (MSE CV 3294). В требуемом диапазоне 1-6 лучшая степень 6 (MSE CV 8951, R² = 0,969). Нечётные степени почти не улучшают подгонку (симметричному пику нечётные слагаемые не нужны), зато увеличивают разброс: MSE CV у степеней 5, 7, 9, 11 в 1,6-13 раз выше, чем у соседних чётных. Критерий BIC продолжает убывать до степени 12 и здесь ненадёжен.
# 4. **Переобучение.** У полинома степени 12 MSE на обучающих данных (92) меньше дисперсии шума (144): модель описывает уже сам шум. Его MSE на кросс-валидации в 100 раз выше, чем у степени 10. За пределами данных полиномы высокой степени бессмысленны: на 10 нм от края степень 10 даёт −1172, степень 12 даёт +1230, хотя истинная интенсивность около нуля.
# 5. **Гауссиан через линеаризацию.** Логарифмирование превращает функцию Гаусса в параболу, параметры которой находятся обычным линейным МНК по 19 точкам выше 10% максимума. МНК с весами I учитывает, что погрешность ln I на крыльях больше. Он дал μ = 531,8 нм, σ = 17,97 нм, FWHM = 42,3 нм, A = 1004 при истинных 532,0; 18,0; 42,4; 1000. Отклонения меньше стандартных ошибок нелинейного МНК (±0,10 нм по μ и σ, ±4,7 по A). Без весов результат чуть хуже (MSE CV 153 против 131).
# 6. **Итог сравнения.** Гауссиан с тремя параметрами точнее полинома с одиннадцатью: MSE на кросс-валидации в 25 раз меньше (131 против 3294), а RMSE 10,5 сравним с СКО шума 12. Это значит, что модель извлекла весь сигнал, и остатки - чистый шум. Линеаризованный МНК практически совпал с нелинейным МНК (curve_fit), но не требует начального приближения и итераций, поэтому удобен как самостоятельный метод или как начальное приближение для нелинейной подгонки.
# 7. **Практический вывод.** Полиномы подходят для интерполяции внутри диапазона данных, но не описывают физику процесса и не годятся для экстраполяции. Если вид зависимости известен из теории (гауссова полоса, экспонента, степенной закон), её нужно линеаризовать и аппроксимировать физической моделью: параметры (положение максимума, ширина) сразу получают физический смысл.
#
# ## Список литературы
#
# 1. Дрейпер, Н. Прикладной регрессионный анализ / Н. Дрейпер, Г. Смит ; пер. с англ. — 3-е изд. — Москва : Вильямс, 2016. — 912 с.
# 2. Брюс, П. Практическая статистика для специалистов Data Science / П. Брюс, Э. Брюс ; пер. с англ. — Санкт-Петербург : БХВ-Петербург, 2018. — 304 с.
# 3. Caruana, R. A. Fast algorithm for the resolution of spectra / R. A. Caruana, R. B. Searle, T. Heller, S. I. Shupack // Analytical Chemistry. — 1986. — Vol. 58, № 6. — P. 1162–1167. — DOI: 10.1021/ac00297a041.
# 4. Guo, H. A Simple Algorithm for Fitting a Gaussian Function / H. Guo // IEEE Signal Processing Magazine. — 2011. — Vol. 28, № 5. — P. 134–137. — DOI: 10.1109/MSP.2011.941846.
# 5. NumPy Documentation. numpy.polyfit. — URL: https://numpy.org/doc/stable/reference/generated/numpy.polyfit.html (дата обращения: 01.12.2026).
# 6. scikit-learn Documentation. Cross-validation: evaluating estimator performance. — URL: https://scikit-learn.org/stable/modules/cross_validation.html (дата обращения: 01.12.2026).
