import sys, os, copy, re, glob
import docx
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

AR = re.compile(r'[؀-ۿ]')

CONTENT = {
 1: {
  '5': {
   'topic': [('Topic 1: مدن عربية', 0), ('Arab Cities', 0)],
   'unit': [('Unit 3: مدن عالمية', 0), ('Global Cities', 0), ('العربية تجمعنا – المستوى الخامس', 1), ('Pages 8 – 17', 0), ('PowerPoint', 0)],
   'act': [('• قاموسي: بطاقات المفردات وحوار ثنائي.', 1), ('Vocabulary cards and pair dialogue.', 0),
           ('• الاستماع إلى أغنية عن القاهرة (الماسح الضوئي) ووصف المدينة.', 1), ('Listening to a song about Cairo (QR) and describing the city.', 0),
           ('• قراءة قصة (زاك) وإكمال مخطط القصة.', 1), ('Reading Zak’s story and completing a story map.', 0),
           ('• كتابة نص وصفي عن دبي بين الماضي والحاضر.', 1), ('Writing a descriptive text about Dubai, past and present.', 0),
           ('• تذكرة خروج على منصة Wordwall', 1), ('Exit ticket on Wordwall.', 0)],
   'li': [('Students will be able to:', 0),
          ('- أن يتعرف معاني مفردات الدرس ويوظفها في جمل مفيدة.', 1), ('Identify new vocabulary about Arab cities and use it in sentences.', 0),
          ('- أن يستمع إلى نص عن القاهرة ويحدد صفاتها ومعالمها.', 1), ('Listen to a text about Cairo and identify its features and landmarks.', 0),
          ('- أن يقرأ قصة ويحدد عناصرها.', 1), ('Read a story and identify its elements (characters, time, place, events).', 0),
          ('- أن يكتب نصًّا وصفيًّا عن دبي موظفًا الفعل الماضي والمضارع.', 1), ('Write a descriptive text about Dubai using past and present verbs.', 0)],
   'det': [('Bring your device.', 0), ('Bring your book and notebook.', 0),
           ('Homework: Research about Egypt (location, landmarks, people, climate) in 3 well-organized paragraphs on a neat white sheet.', 0)],
  },
  '7': {
   'topic': [('Topic 1: التخييم', 0), ('Camping', 0)],
   'unit': [('Unit 3: اهتمامات ناشئ', 0), ('Emerging Interests', 0), ('العربية تجمعنا – المستوى السابع', 1), ('Pages 8 – 17', 0), ('PowerPoint', 0)],
   'act': [('• قاموسي الخاص: مفردات التخييم وحوار ثنائي.', 1), ('My dictionary: camping vocabulary and pair dialogue.', 0),
           ('• الاستماع إلى إعلان عن المخيم المدرسي (الماسح الضوئي) ومناظرة: التخييم مع العائلة أم الأصدقاء؟', 1),
           ('Listening to a school-camp announcement (QR) and a debate: camping with family or friends?', 0),
           ('• قراءة منشور مخيم وتصميم منشور لمخيم شتوي في الإمارات.', 1), ('Reading a camp flyer and designing a flyer for a winter camp in the UAE.', 0),
           ('• كتابة نص من ثلاث فقرات عن تجربة تخييم موظفًا اسم الفاعل.', 1), ('Writing a three-paragraph text about a camping experience using the active participle.', 0),
           ('• تذكرة خروج على منصة Wordwall', 1), ('Exit ticket on Wordwall.', 0)],
   'li': [('Students will be able to:', 0),
          ('- أن يتعرف معاني مفردات التخييم ويوظفها في سياقات جديدة.', 1), ('Identify camping vocabulary and use it in new contexts.', 0),
          ('- أن يستمع إلى نص ويحدد نقاطه الرئيسة وتفاصيله.', 1), ('Listen to a text and identify its main points and details.', 0),
          ('- أن يقرأ منشورًا ويستخرج معلومات محددة منه.', 1), ('Read a flyer and find specific information.', 0),
          ('- أن يكتب نصًّا مترابطًا عن تجربته موظفًا اسم الفاعل.', 1), ('Write a coherent text about a personal experience using the active participle.', 0)],
   'det': [('Bring your device.', 0), ('Bring your book and notebook.', 0),
           ('Homework: Research camping (definition, types, benefits) in 3 coherent paragraphs on a neat white sheet.', 0)],
  },
 },
 2: {
  '5': {
   'topic': [('Topic 2: لندن', 0), ('London', 0)],
   'unit': [('Unit 3: مدن عالمية', 0), ('Global Cities', 0), ('العربية تجمعنا – المستوى الخامس', 1), ('Pages 18 – 27', 0), ('PowerPoint', 0)],
   'act': [('• قاموسي: مفردات الدرس في عجلة (عين لندن) وحوار ثنائي.', 1), ('Vocabulary on the “London Eye” wheel and pair dialogue.', 0),
           ('• الاستماع إلى نص عن لندن (الماسح الضوئي) ولعبة البطاقات المروحية.', 1), ('Listening to a text about London (QR) and a fan-cards game.', 0),
           ('• قراءة مقابلة السيد نور ومسابقة أدوات الاستفهام.', 1), ('Reading Mr. Nour’s interview and a question-words competition.', 0),
           ('• إعداد مقابلة مع شخصية ناجحة وتلخيصها.', 1), ('Preparing and summarizing an interview with a successful person.', 0),
           ('• تذكرة خروج على منصة Wordwall', 1), ('Exit ticket on Wordwall.', 0)],
   'li': [('Students will be able to:', 0),
          ('- أن يتعرف معاني مفردات الدرس ويوظفها في حوار قصير.', 1), ('Identify new vocabulary and use it in a short dialogue.', 0),
          ('- أن يستمع إلى نص عن لندن ويحدد أهم الحقائق عنها.', 1), ('Listen to a text about London and identify key facts.', 0),
          ('- أن يقرأ مقابلة ويحدد معلومات محددة منها.', 1), ('Read an interview and find specific information.', 0),
          ('- أن يكتب أسئلة متنوعة بأدوات استفهام مختلفة ويلخص مقابلة.', 1), ('Write varied questions using question words and summarize an interview.', 0)],
   'det': [('Bring your device.', 0), ('Bring your book and notebook.', 0)],
  },
  '7': {
   'topic': [('Topic 2: البيت الدافئ', 0), ('The Warm Home', 0)],
   'unit': [('Unit 3: اهتمامات ناشئ', 0), ('Emerging Interests', 0), ('العربية تجمعنا – المستوى السابع', 1), ('Pages 18 – 27', 0), ('PowerPoint', 0)],
   'act': [('• قاموسي الخاص: مفردات الأسرة والبيت وحوار ثنائي.', 1), ('My dictionary: family and home vocabulary and pair dialogue.', 0),
           ('• الاستماع إلى رسالة الناشئ (الماسح الضوئي) وتلخيصها وتوظيف العدد.', 1), ('Listening to a teen’s letter (QR), summarizing it and using numbers correctly.', 0),
           ('• قراءة نص (غرفة في بيت دافئ) وفهم الكناية والأقوال المشهورة.', 1), ('Reading “A Room in a Warm Home” and understanding metonymy and famous quotes.', 0),
           ('• كتابة رسالة إقناع إلى الوالدين.', 1), ('Writing a persuasive letter to parents.', 0),
           ('• تذكرة خروج على منصة Wordwall', 1), ('Exit ticket on Wordwall.', 0)],
   'li': [('Students will be able to:', 0),
          ('- أن يتعرف معاني مفردات الأسرة والبيت ويوظفها.', 1), ('Identify family and home vocabulary and use it.', 0),
          ('- أن يستمع إلى رسالة ويحدد هدفها وأفكارها الرئيسة.', 1), ('Listen to a letter and identify its purpose and main ideas.', 0),
          ('- أن يقرأ نصًّا ويستنتج المعنى غير المباشر (الكناية).', 1), ('Read a text and infer indirect meaning (metonymy).', 0),
          ('- أن يكتب رسالة شخصية مستخدمًا أساليب الإقناع.', 1), ('Write a personal letter using persuasive techniques.', 0)],
   'det': [('Bring your device.', 0), ('Bring your book and notebook.', 0)],
  },
 },
}

def uniq(row):
    out = []
    for c in row.cells:
        if not any(c._tc is o._tc for o in out): out.append(c)
    return out

def write(cell, lines, size=10, bold_first=False):
    tc = cell._tc
    for ch in list(tc):
        if ch.tag != qn('w:tcPr'): tc.remove(ch)
    for i, (t, ar) in enumerate(lines):
        p = OxmlElement('w:p'); pPr = OxmlElement('w:pPr')
        if ar: pPr.append(OxmlElement('w:bidi'))
        jc = OxmlElement('w:jc'); jc.set(qn('w:val'), 'right' if ar else 'left'); pPr.append(jc)
        p.append(pPr)
        r = OxmlElement('w:r'); rPr = OxmlElement('w:rPr')
        f = OxmlElement('w:rFonts')
        for a in ('w:ascii', 'w:hAnsi', 'w:cs', 'w:eastAsia'): f.set(qn(a), 'Arial')
        rPr.append(f)
        if bold_first and i == 0:
            rPr.append(OxmlElement('w:b')); rPr.append(OxmlElement('w:bCs'))
        for tag in ('w:sz', 'w:szCs'):
            e = OxmlElement(tag); e.set(qn('w:val'), str(size * 2)); rPr.append(e)
        if ar: rPr.append(OxmlElement('w:rtl'))
        r.append(rPr)
        te = OxmlElement('w:t'); te.set(qn('xml:space'), 'preserve'); te.text = t; r.append(te)
        p.append(r); tc.append(p)

def label(cell, lv):
    write(cell, [('ARABIC', 0), ('B', 0), (f'Level {lv}', 0)], size=11, bold_first=False)
    for r in cell._tc.iter(qn('w:rPr')):
        r.insert(1, OxmlElement('w:b'))

def fill_row(row, lv, C):
    cs = uniq(row)
    label(cs[0], lv)
    write(cs[1], C['topic'], bold_first=True)
    write(cs[2], C['unit'])
    write(cs[3], C['act'])
    if len(cs) >= 6:
        write(cs[4], C['li']); write(cs[5], C['det'])
    else:
        write(cs[4], C['li'] + [('', 0)] + C['det'])

def process(src, dst, week):
    d = docx.Document(src)
    tgt = None
    for t in d.tables:
        rows = [r for r in t.rows if r.cells[0].text.upper().startswith('ARABIC') and 'LEVEL' in r.cells[0].text.upper()]
        if rows: tgt = (t, rows); break
    t, rows = tgt
    lvl = lambda r: re.search(r'Level\s*(\d+)', r.cells[0].text, re.I).group(1)
    have = {lvl(r): r for r in rows}
    done = []
    for lv in ('5', '7'):
        if lv in have:
            fill_row(have[lv], lv, CONTENT[week][lv]); done.append(f'L{lv} filled')
    for lv in ('5', '7'):
        if lv not in have:
            other = have.get('7' if lv == '5' else '5')
            base = other if other is not None else rows[-1]
            new = copy.deepcopy(base._tr)
            if lv == '5' and other is not None: base._tr.addprevious(new)
            else: base._tr.addnext(new)
            from docx.table import _Row
            nr = _Row(new, t)
            fill_row(nr, lv, CONTENT[week][lv]); done.append(f'L{lv} row added')
    d.save(dst)
    return done

if __name__ == '__main__':
    week = int(sys.argv[1]); outdir = sys.argv[2]
    for src in sys.argv[3:]:
        name = re.sub(r'^[0-9a-f]{8}-', '', os.path.basename(src))
        print(name, process(src, os.path.join(outdir, name), week))
