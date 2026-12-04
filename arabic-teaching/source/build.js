const pptxgen = require("pptxgenjs");
const { applyTheme } = require("/root/.claude/skills/synced/085b1a9b-24c2-4eae-b833-7b12d81519fd_6fc3844f-f286-43d4-82d0-6e6e733e7de1/pptx/scripts/apply_theme.js");
const DATA = require("./content.js");

const OUT = process.argv[2] || ".";
const W = 13.333, H = 7.5, M = 0.6;

const THEME = {
  name: "Arabic Classroom",
  headFontFace: "Arial",
  bodyFontFace: "Arial",
  colors: {
    dk1: "1B2631", lt1: "FFFFFF", dk2: "0B4F5C", lt2: "E8F3F2",
    accent1: "0B4F5C", accent2: "F28C28", accent3: "2A9D8F",
    accent4: "E9C46A", accent5: "6C8EAD", accent6: "E76F51",
    hlink: "0B4F5C", folHlink: "2A9D8F",
  },
};
const HEX = THEME.colors;

const AR = { rtlMode: true, lang: "ar-SA", align: "right", isTextBox: true };

async function build(level) {
  const pres = new pptxgen();
  pres.layout = "LAYOUT_WIDE";
  pres.rtlMode = true;
  pres.title = `اللغة العربية لغير الناطقين بها — ${level.levelName} — الأسبوعان الأول والثاني`;
  pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
  const C = pres.SchemeColor;

  pres.defineSlideMaster({
    title: "DARK",
    background: { color: C.accent1 },
    objects: [
      { placeholder: { options: { name: "title", type: "title", x: M, y: 2.2, w: W - 2 * M, h: 1.4, fontSize: 44, bold: true, color: C.background1, align: "right", valign: "middle" }, text: "" } },
    ],
  });
  pres.defineSlideMaster({
    title: "CONTENT",
    background: { color: C.background1 },
    objects: [
      { placeholder: { options: { name: "title", type: "title", x: M, y: 0.35, w: W - 2 * M, h: 0.9, fontSize: 36, bold: true, color: C.accent1, align: "right", valign: "middle" }, text: "" } },
      { text: { text: `${level.levelName} · اللغة العربية لغير الناطقين بها`, options: { x: M, y: H - 0.45, w: 8, h: 0.3, fontSize: 10, color: C.accent5, align: "left", rtlMode: true } } },
    ],
    slideNumber: { x: W - M - 0.6, y: H - 0.45, w: 0.6, h: 0.3, fontSize: 10, color: C.accent5, align: "right" },
  });

  const title = (s, t) => s.addText(t, { placeholder: "title", rtlMode: true, lang: "ar-SA" });

  // ---------- Cover ----------
  pres.addSection({ title: "البداية" });
  let s = pres.addSlide({ masterName: "DARK", sectionTitle: "البداية" });
  s.addShape(pres.shapes.OVAL, { x: -1.5, y: 3.6, w: 6, h: 6, fill: { color: C.accent3, transparency: 60 }, line: { type: "none" }, objectName: "deco1" });
  s.addShape(pres.shapes.OVAL, { x: 1.2, y: -1.2, w: 3, h: 3, fill: { color: C.accent2, transparency: 30 }, line: { type: "none" }, objectName: "deco2" });
  s.addText("أهلًا وسهلًا", { ...AR, x: M, y: 1.0, w: W - 2 * M, h: 0.8, fontSize: 28, color: C.accent4, bold: true, objectName: "welcome" });
  title(s, "اللغة العربية لغير الناطقين بها");
  s.addText(`${level.levelName} (${level.levelSub}) · الأسبوعان الأول والثاني`, { ...AR, x: M, y: 3.7, w: W - 2 * M, h: 0.7, fontSize: 24, color: C.background1, objectName: "sub" });
  s.addText("اسم المعلم/ة: ....................      العام الدراسي: ..........", { ...AR, x: M, y: 5.9, w: W - 2 * M, h: 0.5, fontSize: 16, color: C.background2, objectName: "teacher" });
  s.addNotes("شريحة الترحيب. عرّف بنفسك بالعربية ببطء: أنا المعلم/ة ...، أنا معلم/ة اللغة العربية. اكتب اسمك على السبورة بالعربية.");

  // ---------- Rules ----------
  s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "البداية" });
  title(s, "قوانين صفّنا");
  const rw = 2.75, rg = 0.37, rh = 3.9, ry = 1.75;
  level.rules.forEach((r, i) => {
    const x = W - M - rw - i * (rw + rg);
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y: ry, w: rw, h: rh, rectRadius: 0.2, fill: { color: C.background2 }, line: { type: "none" }, objectName: `rule-card-${i + 1}` });
    s.addShape(pres.shapes.OVAL, { x: x + rw / 2 - 0.85, y: ry + 0.45, w: 1.7, h: 1.7, fill: { color: C.background1 }, line: { color: C.accent2, width: 3 }, objectName: `rule-circle-${i + 1}` });
    s.addText(r.e, { x: x + rw / 2 - 0.85, y: ry + 0.45, w: 1.7, h: 1.7, fontSize: 48, align: "center", valign: "middle", isTextBox: true, objectName: `rule-icon-${i + 1}` });
    s.addText(r.t, { ...AR, align: "center", x: x + 0.15, y: ry + 2.5, w: rw - 0.3, h: 1.0, fontSize: 24, bold: true, color: C.accent1, valign: "middle", objectName: `rule-text-${i + 1}` });
  });
  s.addNotes("اقرأ كل قانون وأشر إلى الصورة، والطلاب يكررون. اطلب من الطلاب اقتراح قانون خامس واكتبه بالعربية. ثبّت القوانين على جدار الصف.");

  // ---------- Overview ----------
  s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "البداية" });
  title(s, "ماذا سنتعلم في الأسبوعين؟");
  const ow = 2.75, og = 0.37, oh = 2.2;
  [1, 2].forEach((wk, r) => {
    const y = 1.55 + r * 2.65;
    s.addText(`الأسبوع ${wk === 1 ? "الأول" : "الثاني"}`, { ...AR, x: W - M - 3, y, w: 3, h: 0.35, fontSize: 14, bold: true, color: C.accent2, margin: 0, objectName: `week-label-${wk}` });
    level.lessons.filter((l) => l.week === wk).forEach((l, i) => {
      const n = r * 4 + i + 1;
      const x = W - M - ow - i * (ow + og);
      s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y: y + 0.45, w: ow, h: oh - 0.45, rectRadius: 0.15, fill: { color: r === 0 ? C.background2 : C.accent1 }, line: { type: "none" }, objectName: `ov-card-${n}` });
      s.addText(String(n).replace(/\d/g, (d) => "٠١٢٣٤٥٦٧٨٩"[d]), { x: x + 0.2, y: y + 0.6, w: 0.7, h: 0.6, fontSize: 28, bold: true, color: C.accent2, isTextBox: true, objectName: `ov-num-${n}` });
      s.addText(l.title, { ...AR, x: x + 0.8, y: y + 0.6, w: ow - 0.95, h: 0.7, fontSize: 17, bold: true, color: r === 0 ? C.accent1 : C.background1, valign: "middle", objectName: `ov-title-${n}` });
      s.addText(l.en, { x: x + 0.15, y: y + 1.35, w: ow - 0.3, h: 0.4, fontSize: 11, color: r === 0 ? C.accent5 : C.background2, align: "right", isTextBox: true, objectName: `ov-en-${n}` });
    });
  });
  s.addNotes("استعرض مع الطلاب خريطة الأسبوعين لتوضيح ما ينتظرهم. بافتراض ٤ حصص أسبوعيًا، مدة الحصة ٤٥ دقيقة.");

  // ---------- Lessons ----------
  level.lessons.forEach((l, idx) => {
    const n = idx + 1;
    const nAr = String(n).replace(/\d/g, (d) => "٠١٢٣٤٥٦٧٨٩"[d]);
    const sec = `الدرس ${nAr}: ${l.title}`;
    pres.addSection({ title: sec });

    // Divider
    s = pres.addSlide({ masterName: "DARK", sectionTitle: sec });
    s.addShape(pres.shapes.OVAL, { x: W - M - 2.2, y: 0.7, w: 2.2, h: 2.2, fill: { color: C.accent2 }, line: { type: "none" }, objectName: "lesson-badge" });
    s.addText(nAr, { x: W - M - 2.2, y: 0.7, w: 2.2, h: 2.2, fontSize: 72, bold: true, color: C.background1, align: "center", valign: "middle", isTextBox: true, objectName: "lesson-num" });
    s.addText(`الأسبوع ${l.week === 1 ? "الأول" : "الثاني"} · الدرس ${nAr}`, { ...AR, x: M, y: 1.0, w: W - 2 * M - 2.6, h: 0.5, fontSize: 18, color: C.accent4, objectName: "lesson-kicker" });
    s.addText(l.title, { ...AR, x: M, y: 1.5, w: W - 2 * M - 2.6, h: 1.0, fontSize: 44, bold: true, color: C.background1, objectName: "lesson-title" });
    s.addText(l.en, { x: M, y: 2.45, w: W - 2 * M - 2.6, h: 0.45, fontSize: 16, color: C.background2, align: "right", isTextBox: true, objectName: "lesson-en" });
    s.addText("أهداف الدرس — في نهاية الدرس:", { ...AR, x: M, y: 3.6, w: W - 2 * M, h: 0.5, fontSize: 18, bold: true, color: C.accent4, objectName: "obj-head" });
    s.addText(
      l.objectives.map((o, i) => ({ text: o, options: { bullet: { code: "2714" }, breakLine: i < l.objectives.length - 1, paraSpaceAfter: 8 } })),
      { ...AR, x: M, y: 4.15, w: W - 2 * M, h: 2.4, fontSize: 22, color: C.background1, valign: "top", objectName: "objectives" }
    );
    s.addNotes(l.notes);

    // Vocab
    s = pres.addSlide({ masterName: "CONTENT", sectionTitle: sec });
    title(s, `مفردات الدرس: ${l.title}`);
    const cw = 2.8, cg = 0.31, ch = 2.45;
    l.vocab.forEach((v, i) => {
      const row = Math.floor(i / 4), col = i % 4;
      const x = W - M - cw - col * (cw + cg);
      const y = 1.5 + row * (ch + 0.3);
      s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w: cw, h: ch, rectRadius: 0.15, fill: { color: C.background2 }, line: { type: "none" }, objectName: `vocab-card-${i + 1}` });
      const isDigit = /^[٠-٩ ]+$/.test(v.e);
      s.addText(v.e, { x, y: y + 0.1, w: cw, h: 0.95, fontSize: isDigit ? 40 : 40, bold: isDigit, color: C.accent2, align: "center", valign: "middle", isTextBox: true, objectName: `vocab-pic-${i + 1}` });
      const len = v.ar.length;
      s.addText(v.ar, { ...AR, align: "center", x: x + 0.1, y: y + 1.05, w: cw - 0.2, h: 0.8, fontSize: len > 14 ? 20 : len > 9 ? 24 : 30, bold: true, color: C.accent1, valign: "middle", objectName: `vocab-ar-${i + 1}` });
      s.addText(v.en, { x: x + 0.1, y: y + 1.85, w: cw - 0.2, h: 0.4, fontSize: 12, color: C.accent5, align: "center", isTextBox: true, objectName: `vocab-en-${i + 1}` });
    });
    s.addNotes("النطق: المعلم يقرأ الكلمة ٣ مرات، ثم الصف كاملًا، ثم مجموعات، ثم أفراد. أخفِ الترجمة الإنجليزية في المراجعة واطلب المعنى من الصورة فقط. " + l.notes);

    // Practice
    s = pres.addSlide({ masterName: "CONTENT", sectionTitle: sec });
    title(s, idx === level.lessons.length - 1 ? "نتدرب ونقيّم" : "نتدرب معًا");
    const colW = 6.2;
    const rx = W - M - colW;
    s.addText(l.patterns[0][0].length <= 2 && !/[١-٩]/.test(l.patterns[0][0]) ? "حوار / نموذج" : idx === level.lessons.length - 1 ? "أسئلة التقييم القصير" : "نموذج وقاعدة", { ...AR, x: rx, y: 1.45, w: colW, h: 0.45, fontSize: 18, bold: true, color: C.accent2, margin: 0, objectName: "pat-head" });
    l.patterns.forEach((p, i) => {
      const y = 2.05 + i * 1.12;
      const alt = i % 2 === 1;
      s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: rx + (alt ? 0 : 0.5), y, w: colW - 0.5, h: 0.92, rectRadius: 0.3, fill: { color: alt ? C.accent3 : C.background2 }, line: { type: "none" }, objectName: `bubble-${i + 1}` });
      s.addShape(pres.shapes.OVAL, { x: rx + (alt ? colW - 1.25 : colW - 0.75), y: y + 0.11, w: 0.7, h: 0.7, fill: { color: alt ? C.background1 : C.accent1 }, line: { type: "none" }, objectName: `speaker-${i + 1}` });
      s.addText(p[0], { x: rx + (alt ? colW - 1.25 : colW - 0.75), y: y + 0.11, w: 0.7, h: 0.7, fontSize: p[0].length > 3 ? 11 : 16, bold: true, color: alt ? C.accent3 : C.background1, align: "center", valign: "middle", margin: 0, isTextBox: true, rtlMode: true, objectName: `speaker-t-${i + 1}` });
      s.addText(p[1], { ...AR, x: rx + (alt ? 0.15 : 0.65), y, w: colW - 1.55, h: 0.92, fontSize: p[1].length > 32 ? 17 : 20, bold: true, color: alt ? C.background1 : C.text1, valign: "middle", objectName: `bubble-t-${i + 1}` });
    });
    // Activity card
    const ax = M, aw = W - 2 * M - colW - 0.5;
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: ax, y: 1.45, w: aw, h: 5.25, rectRadius: 0.2, fill: { color: C.accent1 }, line: { type: "none" }, objectName: "act-card" });
    s.addText("🎲 نشاط", { ...AR, x: ax + 0.3, y: 1.7, w: aw - 0.6, h: 0.45, fontSize: 16, bold: true, color: C.accent4, objectName: "act-kicker" });
    s.addText(l.activity.title, { ...AR, x: ax + 0.3, y: 2.15, w: aw - 0.6, h: 0.75, fontSize: 30, bold: true, color: C.background1, objectName: "act-title" });
    l.activity.steps.forEach((st, i) => {
      const y = 3.15 + i * 1.12;
      s.addShape(pres.shapes.OVAL, { x: ax + aw - 0.95, y: y + 0.1, w: 0.6, h: 0.6, fill: { color: C.accent2 }, line: { type: "none" }, objectName: `step-dot-${i + 1}` });
      s.addText("١٢٣٤"[i], { x: ax + aw - 0.95, y: y + 0.1, w: 0.6, h: 0.6, fontSize: 18, bold: true, color: C.background1, align: "center", valign: "middle", margin: 0, isTextBox: true, objectName: `step-n-${i + 1}` });
      s.addText(st, { ...AR, x: ax + 0.3, y, w: aw - 1.4, h: 0.85, fontSize: 17, color: C.background1, valign: "middle", objectName: `step-t-${i + 1}` });
    });
    s.addNotes(`النشاط: ${l.activity.title}. ${l.activity.steps.join(" ← ")}. الوقت المقترح: ١٠–١٥ دقيقة. اختم الحصة بتذكرة خروج: كل طالب يقول أو يكتب جملة واحدة من الدرس.`);
  });

  // ---------- Closing ----------
  pres.addSection({ title: "الختام" });
  s = pres.addSlide({ masterName: "DARK", sectionTitle: "الختام" });
  s.addShape(pres.shapes.OVAL, { x: W - 4.5, y: 3.8, w: 6, h: 6, fill: { color: C.accent3, transparency: 60 }, line: { type: "none" }, objectName: "deco1" });
  s.addShape(pres.shapes.OVAL, { x: W / 2 - 1, y: 0.6, w: 2, h: 2, fill: { color: C.accent2 }, line: { type: "none" }, objectName: "star-circle" });
  s.addText("⭐", { x: W / 2 - 1, y: 0.6, w: 2, h: 2, fontSize: 54, align: "center", valign: "middle", isTextBox: true, objectName: "star" });
  s.addText("أحسنتم! أنتم رائعون", { placeholder: "title", rtlMode: true, align: "center", lang: "ar-SA" });
  s.addText("نلتقي في الأسبوع الثالث — إلى اللقاء!", { ...AR, align: "center", x: M, y: 3.8, w: W - 2 * M, h: 0.7, fontSize: 24, color: C.background2, objectName: "bye" });
  s.addNotes("احتفل بإنجاز الطلاب: لوحة نجوم أو شهادة صغيرة لكل طالب أكمل التقييم.");

  const fn = `${OUT}/${level.file}`;
  await pres.writeFile({ fileName: fn });
  await applyTheme(fn, THEME);
  console.log("wrote", fn);
}

(async () => {
  await build(DATA.level5);
  await build(DATA.level7);
})();
