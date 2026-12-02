// Презентация для занятия 9 (7 слайдов). Нужны npm-пакеты pptxgenjs и скрипт apply_theme.js из навыка pptx.
// Запуск из папки "6. teamwork":  node tools/lab9_slides.js <путь к apply_theme.js>
const path = require("path");
const fs = require("fs");
const pptxgen = require("pptxgenjs");
const { applyTheme } = require(process.argv[2]);

const OUT = path.join(__dirname, "..", "lab9");
const ST = {
  full: process.env.STUDENT_FULL || "Гаджиев Магомед Исламович",
  short: process.env.STUDENT_SHORT || "Гаджиев М. И.",
  spoken: process.env.STUDENT_SPOKEN || "Магомед Гаджиев",
  surname: process.env.STUDENT_SURNAME || "Гаджиев",
  group: process.env.STUDENT_GROUP || "ПИЖ-б-о-25-2(2)",
};
const FILE = path.join(process.env.OUT_DIR || OUT, `${ST.surname}_НИР_занятие9_вариант8_презентация.pptx`);
const fig = (name) => path.join(OUT, "figures", name);

const THEME = {
  name: "Ultrasonic Teal",
  headFontFace: "Cambria",
  bodyFontFace: "Calibri",
  colors: {
    dk1: "1B2A34", lt1: "FFFFFF", dk2: "0F4C5C", lt2: "EEF4F5",
    accent1: "0F7C8C", accent2: "E07A2E", accent3: "2E8B57", accent4: "C0392B",
    accent5: "7F8C8D", accent6: "F2C14E", hlink: "0F7C8C", folHlink: "6B4C9A",
  },
};

const pres = new pptxgen();
pres.layout = "LAYOUT_16x9";              // 10 x 5.625 дюйма
pres.author = ST.short;
pres.title = "Автоматическая температурная компенсация скорости звука в HC-SR04";
pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
const C = pres.SchemeColor;

// ---------- Макеты ----------
pres.defineSlideMaster({
  title: "TITLE_DARK",
  background: { color: C.text2 },
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: 0.6, y: 1.15, w: 8.8, h: 1.7, fontSize: 30, bold: true,
      color: C.background1, valign: "bottom", align: "left" }, text: "" } },
    { placeholder: { options: { name: "body", type: "body", x: 0.6, y: 3.05, w: 8.8, h: 1.9, fontSize: 15,
      color: "D5E6E9", valign: "top", align: "left" }, text: "" } },
  ],
});
pres.defineSlideMaster({
  title: "CONTENT",
  background: { color: C.background1 },
  margin: [0.5, 0.5, 0.5, 0.5],
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: 0.5, y: 0.28, w: 9.0, h: 0.75, fontSize: 26, bold: true,
      color: C.text2, valign: "middle", align: "left" }, text: "" } },
    { text: { text: `${ST.short} · НИР, занятие № 9 · СКФУ, 2026`, options: { x: 0.5, y: 5.22, w: 6.0, h: 0.3, fontSize: 10,
      color: "7F8C8D", fontFace: "Calibri" } } },
  ],
  slideNumber: { x: 9.0, y: 5.22, w: 0.5, h: 0.3, fontSize: 10, color: "7F8C8D", align: "right" },
});
pres.defineSlideMaster({
  title: "FINAL_DARK",
  background: { color: C.text2 },
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: 0.5, y: 0.28, w: 9.0, h: 0.75, fontSize: 26, bold: true,
      color: C.background1, valign: "middle", align: "left" }, text: "" } },
  ],
  slideNumber: { x: 9.0, y: 5.22, w: 0.5, h: 0.3, fontSize: 10, color: "A9C3C8", align: "right" },
});

// ---------- Вспомогательные элементы ----------
function card(slide, x, y, w, h, name, fill) {
  slide.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h, rectRadius: 0.08, fill: { color: fill || C.background2 },
    line: { color: fill || C.background2 }, objectName: name });
}
function stat(slide, x, y, w, value, label, color, name, size = 28, h = 1.15) {
  card(slide, x, y, w, h, name + " фон");
  slide.addText(value, { x: x + 0.15, y: y + 0.08, w: w - 0.3, h: 0.58, fontSize: size, bold: true, color: color || C.accent1,
    fontFace: "Cambria", isTextBox: true, objectName: name + " число", margin: 0 });
  slide.addText(label, { x: x + 0.15, y: y + 0.62, w: w - 0.3, h: h - 0.68, fontSize: 12, color: C.text1, isTextBox: true,
    objectName: name + " подпись", margin: 0, valign: "top" });
}
function badge(slide, x, y, num, color, name) {
  slide.addShape(pres.shapes.OVAL, { x, y, w: 0.42, h: 0.42, fill: { color: color || C.accent1 }, line: { color: color || C.accent1 },
    objectName: name });
  slide.addText(String(num), { x, y, w: 0.42, h: 0.42, fontSize: 14, bold: true, color: C.background1, align: "center",
    valign: "middle", isTextBox: true, margin: 0, objectName: name + " номер" });
}

// ---------- Слайд 1. Титульный ----------
pres.addSection({ title: "Введение" });
let s = pres.addSlide({ masterName: "TITLE_DARK", sectionTitle: "Введение" });
s.addText("Автоматическая температурная компенсация скорости звука в ультразвуковом дальномере HC-SR04", { placeholder: "title" });
s.addText([
  { text: `${ST.full}, группа ${ST.group}`, options: { breakLine: true, bold: true, color: "FFFFFF" } },
  { text: "Научный руководитель: Самойлов Ф. В., доцент МИБК", options: { breakLine: true } },
  { text: "Дисциплина «Командная работа» · Практическое занятие № 9 · Вариант 8", options: { breakLine: true } },
  { text: "Северо-Кавказский федеральный университет, Ставрополь, 2026", options: {} },
], { placeholder: "body" });
s.addNotes(`Здравствуйте, уважаемые члены комиссии! Меня зовут ${ST.spoken}, я студент группы ПИЖ-б-о-25-2. Представляю работу «Автоматическая температурная компенсация скорости звука в ультразвуковом дальномере HC-SR04».`);

// ---------- Слайд 2. Актуальность и цель ----------
s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Введение" });
s.addText("Скорость 343 м/с даёт ошибки в сантиметры", { placeholder: "title" });
s.addText([
  { text: "Расстояние по времени эха: D = c·t / 2", options: { bullet: true, breakLine: true } },
  { text: "В прошивке скорость звука постоянна: c = 343 м/с", options: { bullet: true, breakLine: true } },
  { text: "Реально c растёт на 0,6 м/с на каждый градус", options: { bullet: true, breakLine: true } },
  { text: "Ошибка растёт с дистанцией и перепадом температуры", options: { bullet: true } },
], { x: 0.5, y: 1.2, w: 5.4, h: 2.4, fontSize: 16, color: C.text1, paraSpaceAfter: 8, valign: "top", isTextBox: true,
  objectName: "Проблема" });
stat(s, 6.1, 1.2, 3.4, "−7,0 см", "ошибка на 2 м при 40 °C без компенсации", C.accent4, "Ошибка");
stat(s, 6.1, 2.5, 3.4, "3 мм", "паспортная точность HC-SR04", C.accent1, "Паспорт");
card(s, 0.5, 3.85, 9.0, 1.15, "Цель фон", "E3EFF1");
s.addText([
  { text: "Цель: ", options: { bold: true, color: C.text2 } },
  { text: "оценить, насколько программная компенсация скорости звука по синхронному датчику температуры LM35 " +
    "и медианный фильтр уменьшают ошибку дальномера на дистанциях 30-200 см при 10-40 °C", options: { color: C.text1 } },
], { x: 0.7, y: 3.95, w: 8.6, h: 0.95, fontSize: 15, valign: "middle", isTextBox: true, objectName: "Цель" });
s.addNotes("Дальномер HC-SR04 стоит дешевле ста рублей и есть почти в каждом учебном роботе. Расстояние он считает по времени эха, а скорость звука в прошивке берут постоянной, обычно 343 метра в секунду. Но скорость звука зависит от температуры: на каждый градус она меняется примерно на 0,6 метра в секунду. На двух метрах перепад в 15 градусов даёт ошибку больше пяти сантиметров, а паспортная точность модуля 3 миллиметра. Цель работы - проверить, насколько эту ошибку убирает программная компенсация по дешёвому датчику температуры.");

// ---------- Слайд 3. Методика ----------
pres.addSection({ title: "Методика" });
s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Методика" });
s.addText("Методика: синхронный опрос и три алгоритма", { placeholder: "title" });
const box = (x, y, w, label, fill, name) => {
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h: 0.62, rectRadius: 0.08, fill: { color: fill }, line: { color: fill },
    objectName: name });
  s.addText(label, { x, y, w, h: 0.62, fontSize: 14, bold: true, color: C.background1, align: "center", valign: "middle",
    isTextBox: true, margin: 0, objectName: name + " текст" });
};
box(0.5, 1.35, 1.55, "HC-SR04", C.accent1, "Блок HC-SR04");
box(2.55, 1.35, 1.75, "Arduino Uno", C.text2, "Блок Arduino");
box(4.8, 1.35, 1.25, "LM35", C.accent2, "Блок LM35");
s.addShape(pres.shapes.LINE, { x: 2.05, y: 1.66, w: 0.5, h: 0, line: { color: C.text1, width: 1.5, endArrowType: "triangle" },
  objectName: "Стрелка 1" });
s.addShape(pres.shapes.LINE, { x: 4.3, y: 1.66, w: 0.5, h: 0, line: { color: C.text1, width: 1.5, beginArrowType: "triangle" },
  objectName: "Стрелка 2" });
s.addText("5 Гц, одна метка времени на эхо и температуру", { x: 0.5, y: 2.05, w: 5.55, h: 0.35, fontSize: 12, color: "56656D",
  align: "center", isTextBox: true, objectName: "Подпись схемы" });
card(s, 0.5, 2.55, 5.55, 0.75, "Формула фон", "E3EFF1");
s.addText([{ text: "c(T) = 331,3 + 0,606·T", options: { bold: true, fontFace: "Cambria", fontSize: 20, color: C.text2 } },
  { text: "   м/с", options: { fontSize: 14, color: C.text1 } }],
{ x: 0.5, y: 2.55, w: 5.55, h: 0.75, align: "center", valign: "middle", isTextBox: true, objectName: "Формула" });
s.addText([
  { text: "Модель стенда: паспортные параметры модулей, ложные и потерянные эхо, квантование", options: { bullet: true, breakLine: true } },
  { text: "План: 3 температуры × 4 дистанции × 50 замеров = 600", options: { bullet: true, breakLine: true } },
  { text: "Калибровка нуля один раз: 30 см, 23 °C", options: { bullet: true } },
], { x: 0.5, y: 3.45, w: 5.55, h: 1.6, fontSize: 14, color: C.text1, paraSpaceAfter: 5, valign: "top", isTextBox: true,
  objectName: "План" });
const algos = [["C1", "c = 343 м/с", "как в типовой прошивке", C.accent5],
  ["C2", "c(T) по LM35", "температура из той же записи", C.accent1],
  ["C3", "c(T) + медиана", "окно 5 замеров", C.accent3]];
algos.forEach(([code, name, desc, color], i) => {
  const y = 1.35 + i * 1.25;
  card(s, 6.45, y, 3.05, 1.05, `Алгоритм ${code} фон`);
  badge(s, 6.62, y + 0.31, code, color, `Алгоритм ${code} значок`);
  s.addText([{ text: name, options: { bold: true, breakLine: true, fontSize: 15, color: C.text2 } },
    { text: desc, options: { fontSize: 12, color: C.text1 } }],
  { x: 7.2, y: y + 0.1, w: 2.2, h: 0.85, valign: "middle", isTextBox: true, margin: 0, objectName: `Алгоритм ${code}` });
});
s.addNotes("Методика. Стенд - Arduino Uno, дальномер HC-SR04 и аналоговый датчик температуры LM35. Оба датчика опрашиваются в одном цикле пять раз в секунду, поэтому у каждого эха есть своя температура. LM35 выбран потому, что читается за десятую долю миллисекунды, а цифровой DS18B20 тратит на одно измерение 750 миллисекунд. Измерения выполнены на модели стенда, которая повторяет паспортные характеристики модулей, включая квантование, ложные и потерянные эхо и помехи. Сравнивались три алгоритма: постоянная скорость 343 метра в секунду, скорость по формуле c от T и та же формула с медианным фильтром по пяти замерам. План эксперимента - три температуры, четыре дистанции, по 50 замеров в каждой точке, всего 600 замеров. Постоянную задержку модуля убрали калибровкой нуля на 30 сантиметрах.");

// ---------- Слайд 4. Синхронная запись ----------
pres.addSection({ title: "Результаты" });
s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Результаты" });
s.addText("Нагрев «укорачивает» 100 см на 2,9 см", { placeholder: "title" });
s.addImage({ path: fig("fig_sync_lab4.png"), x: 0.5, y: 1.2, w: 5.9, h: 5.9 * 680 / 1240,
  altText: "Диаграмма рассеяния: температура LM35 и расстояние HC-SR04 в двух режимах, с компенсацией и без", objectName: "График синхронных пар" });
stat(s, 6.7, 1.2, 2.8, "−2,89 см", "сдвиг 23 → 40 °C без компенсации", C.accent4, "Сдвиг без компенсации");
stat(s, 6.7, 2.5, 2.8, "+0,01 см", "тот же сдвиг с компенсацией c(T)", C.accent3, "Сдвиг с компенсацией");
stat(s, 6.7, 3.8, 2.8, "0,16 °C", "СКО LM35; смещение +0,2 °C не зависит от T", C.accent2, "LM35");
s.addText("500 синхронных пар, 5 Гц, эталон 100 см", { x: 0.5, y: 4.55, w: 5.9, h: 0.35, fontSize: 12, color: "56656D",
  isTextBox: true, objectName: "Подпись графика" });
s.addNotes("Перед основным опытом мы записали 500 синхронных пар показаний. Видно, что при нагреве с 23 до 40 градусов дальномер без компенсации «укорачивает» расстояние на 2,9 сантиметра, а с компенсацией - всего на одну десятую миллиметра. Статистика LM35 показала, что его погрешность около 0,2 градуса и от температуры не зависит. Для дальномера это всего 0,035 процента.");

// ---------- Слайд 5. Основной результат ----------
s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Результаты" });
s.addText("Компенсация снижает ошибку на 97-98%", { placeholder: "title" });
s.addImage({ path: fig("fig1_bias.png"), x: 1.2, y: 1.08, w: 7.6, h: 7.6 * 660 / 1720,
  altText: "Систематическая ошибка трёх алгоритмов от температуры и дистанции", objectName: "График смещения" });
const chips = [["+3,35 / −7,01 см", "C1 на 2 м при 10 / 40 °C", C.accent4],
  ["≤ 0,12 см", "C2 и C3 во всех 12 точках", C.accent3],
  ["−97,2% / −98,1%", "снижение при 10 / 40 °C", C.accent1]];
chips.forEach(([v, l, col], i) => stat(s, 0.5 + i * 3.08, 4.05, 2.84, v, l, col, `Итог ${i + 1}`, 22, 1.05));
s.addNotes("Основной результат. Без компенсации ошибка растёт с дистанцией и с отклонением температуры от 20 градусов. На двух метрах она плюс 3,3 сантиметра при 10 градусах и минус 7 сантиметров при 40. После компенсации систематическая ошибка во всех двенадцати точках не больше 1,2 миллиметра, то есть снижение на 97-98 процентов. Интересно, что и при комнатных 23 градусах без компенсации остаётся ошибка больше сантиметра: значение 343 метра в секунду соответствует 19 градусам, а не комнатной температуре.");

// ---------- Слайд 6. Медианный фильтр ----------
s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Результаты" });
s.addText("Медианный фильтр убирает ложные эхо", { placeholder: "title" });
s.addImage({ path: fig("fig2_series.png"), x: 1.56, y: 1.08, w: 2.4 * 1720 / 600, h: 2.4,
  altText: "50 замеров при 40 °C и 200 см для трёх алгоритмов, отмечено ложное эхо", objectName: "График замеров" });
const hdr = { bold: true, color: C.background1, fill: { color: C.text2 }, fontSize: 12, align: "center", valign: "middle" };
const cellOpt = { fontSize: 12, color: C.text1, align: "center", valign: "middle" };
const rowsT = [
  [{ text: "Показатель", options: { ...hdr, align: "left" } }, { text: "C1: 343 м/с", options: hdr },
    { text: "C2: c(T)", options: hdr }, { text: "C3: c(T) + медиана", options: hdr }],
  ["Макс. систематическая ошибка, см", "7,01", "0,12", "0,12"],
  ["Ложных эхо (из 597 замеров)", "15", "15", "0"],
  ["СКО без выбросов, см", "0,11-0,16", "0,13-0,17", "0,06-0,11"],
  ["Макс. ошибка замера, см", "98,5", "99,2", "0,29"],
].map((r, i) => (i === 0 ? r : r.map((t, j) => ({ text: t, options: { ...cellOpt, align: j === 0 ? "left" : "center",
  bold: j === 3, fill: { color: i % 2 ? "FFFFFF" : "EEF4F5" } } }))));
s.addTable(rowsT, { x: 0.5, y: 3.62, w: 9.0, colW: [3.3, 1.9, 1.9, 1.9], rowH: 0.28,
  border: { type: "solid", pt: 0.5, color: "C9D6D9" }, objectName: "Таблица метрик" });
s.addNotes("Но одной компенсации мало. Около 2,5 процента замеров - ложные эхо от посторонних предметов, они дают ошибки до метра. Медианный фильтр по пяти замерам убрал их все и уменьшил разброс почти вдвое. Максимальная ошибка отдельного замера стала 2,9 миллиметра.");

// ---------- Слайд 7. Выводы ----------
pres.addSection({ title: "Выводы" });
s = pres.addSlide({ masterName: "FINAL_DARK", sectionTitle: "Выводы" });
s.addText("Выводы", { placeholder: "title" });
const concl = [
  "Гипотеза подтверждена на модели: систематическая ошибка снижена на 97-98% (порог 70%)",
  "С медианным фильтром ошибка ≤ 0,29 см на 30-200 см при 10-40 °C (порог 0,5 см)",
  "Нужен один датчик LM35 и несколько строк прошивки; DS18B20 слишком медленный для синхронного опроса",
  "Дальше: реальный стенд, поправка на влажность, вынос LM35 от нагретой платы",
];
concl.forEach((t, i) => {
  const y = 1.2 + i * 0.72;
  badge(s, 0.55, y + 0.06, i + 1, i === 3 ? C.accent2 : C.accent1, `Вывод ${i + 1} значок`);
  s.addText(t, { x: 1.15, y, w: 8.3, h: 0.55, fontSize: 16, color: C.background1, valign: "middle", isTextBox: true,
    margin: 0, objectName: `Вывод ${i + 1}` });
});
s.addText("Спасибо за внимание! Готов ответить на вопросы", { x: 0.5, y: 4.3, w: 9.0, h: 0.6, fontSize: 22, bold: true,
  color: "F2C14E", fontFace: "Cambria", isTextBox: true, objectName: "Благодарность" });
s.addNotes("Выводы. Гипотеза подтвердилась: компенсация снижает систематическую ошибку больше чем на 70 процентов, а ошибка остаётся в пределах половины сантиметра на дистанциях от 30 сантиметров до 2 метров. Для этого нужен один датчик за несколько десятков рублей и несколько строк кода. Ограничения: результаты получены на модели, не учтены влажность воздуха и неравномерный нагрев. Следующий шаг - проверка на реальном стенде и поправка на влажность. Спасибо за внимание! Готов ответить на ваши вопросы.");

(async () => {
  await pres.writeFile({ fileName: FILE });
  await applyTheme(FILE, THEME);
  console.log("Сохранено:", FILE);
})();
