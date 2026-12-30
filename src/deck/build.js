// Builds Document-extraction-playbook.pptx. Run from the repo root: node src/deck/build.js
const pptxgen = require('pptxgenjs'), JSZip = require('jszip'), fs = require('fs');
const OUT = 'Document-extraction-playbook.pptx';
const THEME = { name: 'Document extraction playbook', dk1: '141A26', lt1: 'FFFFFF', dk2: '566072', lt2: 'F2F4F8',
  accent1: '0B5563', accent2: 'E8590C', accent3: '2F3A4F', accent4: 'A3ADBD', accent5: 'E2F0F3', accent6: 'FDEADF', hlink: '0B5563', folHlink: '566072' };
const p = new pptxgen(); p.layout = 'LAYOUT_WIDE'; p.title = 'The document extraction playbook'; p.author = 'Seyhun Akyürek'; p.company = ''; p.theme = { headFontFace: 'Arial', bodyFontFace: 'Arial' };
const C = p.SchemeColor, INK = C.text1, MUT = C.text2, BG = C.background1, SOFT = C.background2;
const AG = C.accent1, HU = C.accent2, SL = C.accent3, GR = C.accent4, AGS = C.accent5, HUS = C.accent6, S = p.shapes;

p.defineSlideMaster({ title: 'Cover', background: { color: AG }, objects: [
  { placeholder: { options: { name: 'title', type: 'title', x: .7, y: 1.5, w: 6.2, h: 2.6, fontSize: 38, bold: true, color: BG, align: 'left', valign: 'bottom', margin: 0 }, text: '' } },
  { placeholder: { options: { name: 'body', type: 'body', x: .7, y: 4.4, w: 5.4, h: 1.2, fontSize: 20, color: BG, align: 'left', valign: 'top', margin: 0 }, text: '' } }] });
p.defineSlideMaster({ title: 'Content', background: { color: BG }, slideNumber: { x: 12.13, y: 6.98, w: .6, h: .3, fontSize: 11, color: MUT, align: 'right' }, objects: [
  { placeholder: { options: { name: 'title', type: 'title', x: .6, y: .45, w: 12.13, h: 1, fontSize: 30, bold: true, color: INK, align: 'left', valign: 'top', margin: 0 }, text: '' } },
  { text: { text: 'The document extraction playbook', options: { x: .6, y: 6.98, w: 5, h: .3, fontSize: 11, color: MUT, margin: 0 } } }] });
p.defineSlideMaster({ title: 'Closing', background: { color: AG }, objects: [
  { placeholder: { options: { name: 'title', type: 'title', x: .7, y: .7, w: 11.9, h: 1.1, fontSize: 36, bold: true, color: BG, align: 'left', valign: 'top', margin: 0 }, text: '' } }] });

let sec = ''; const section = t => { sec = t; p.addSection({ title: t }); };
const slide = (title, notes, m = 'Content') => { const s = p.addSlide({ masterName: m, sectionTitle: sec }); s.addText(title, { placeholder: 'title' }); s.addNotes(notes); return s; };
const T = (s, t, x, y, w, h, o = {}) => s.addText(t, { isTextBox: true, x, y, w, h, fontSize: 16, color: INK, margin: 0, valign: 'top', align: 'left', ...o });
const box = (s, t, x, y, w, h, fill, line, o = {}) => s.addText(t, { shape: S.ROUNDED_RECTANGLE, rectRadius: .06, x, y, w, h, fill: { color: fill }, line: { color: line, width: 1.25 }, fontSize: 13, color: INK, align: 'center', valign: 'middle', margin: 4, ...o });
const seg = (s, x1, y1, x2, y2, arrow = true, color = MUT) => { // straight connector with the arrow at (x2, y2)
  const back = x2 < x1 || y2 < y1;
  s.addShape(S.LINE, { x: Math.min(x1, x2), y: Math.min(y1, y2), w: Math.abs(x2 - x1), h: Math.abs(y2 - y1), line: { color, width: 1.5, ...(arrow ? (back ? { beginArrowType: 'triangle' } : { endArrowType: 'triangle' }) : {}) } }); };
const gate = (s, t, cx, cy, r = .27) => { s.addShape(S.DIAMOND, { x: cx - r, y: cy - r, w: 2 * r, h: 2 * r, fill: { color: HU }, line: { color: HU, width: .5 } }); T(s, t, cx - .4, cy - .15, .8, .3, { fontSize: 12, bold: true, color: BG, align: 'center', valign: 'middle' }); };
const src = (s, t) => T(s, t, .6, 6.5, 12.1, .36, { fontSize: 11, color: MUT, valign: 'bottom' });
const table = (s, rows, x, y, w, colW, o = {}) => {
  const { rowH = .5, fs: f = 14, right = false } = o, n = { type: 'none' };
  s.addTable(rows.map((r, i) => r.map((c, j) => { const cell = typeof c === 'object' ? c : { text: c };
    return { text: cell.text, options: { bold: i === 0 || j === 0, fontSize: f, color: INK, valign: 'middle', align: right && j ? 'right' : 'left', margin: [3, 8, 3, 0].map(v => v / 72),
      border: [n, n, { type: 'solid', pt: i === 0 ? 1.5 : .75, color: i === 0 ? THEME.dk1 : 'D5DAE3' }, n], ...cell.options } }; })), { x, y, w, colW, rowH }); };
const axis = { catAxisLabelFontFace: '+mn-lt', valAxisLabelFontFace: '+mn-lt', dataLabelFontFace: '+mn-lt', legendFontFace: '+mn-lt', catAxisLabelFontSize: 14, valAxisLabelFontSize: 12, dataLabelFontSize: 13,
  catAxisLabelColor: INK, valAxisLabelColor: MUT, dataLabelColor: INK, legendColor: INK, legendFontSize: 13, catGridLine: { style: 'none' }, valGridLine: { color: 'E3E7EE', size: .75 }, valAxisLineShow: false };
const bullets = (s, items, x, y, w, h, o = {}) => T(s, items.map((t, i) => ({ text: t, options: { bullet: { indent: 14 }, breakLine: i < items.length - 1, paraSpaceAfter: 7 } })), x, y, w, h, o);
const head = (s, t, x, y, w = 5) => T(s, t, x, y, w, .4, { fontSize: 18, bold: true });

// ---------------------------------------------------------------- shared diagrams and charts
const A = JSON.parse(fs.readFileSync('src/content/methods.json', 'utf8')), K = 12.13 / 674;
const KIND = { q: [SOFT, GR], p: [BG, GR], m: [BG, INK], r: [AGS, AG], d: [HUS, HU], s: [AG, AG, BG], a: [SL, SL, BG] };
const rich = t => t.split(/(<b>.*?<\/b>|<br>)/).filter(Boolean).reduce((o, v) => { if (v === '<br>') o.at(-1).options.breakLine = true; else o.push({ text: v.replace(/<\/?b>/g, ''), options: { bold: v.startsWith('<b>') } }); return o; }, []);
const route = (s, pts, x0, y0, k, color, width, arrow, both) => pts.slice(1).forEach(([x2, y2], i) => { const [x1, y1] = pts[i], back = x2 < x1 || y2 < y1, end = arrow && i === pts.length - 2, start = both && i === 0;
  s.addShape(S.LINE, { x: x0 + Math.min(x1, x2) * k, y: y0 + Math.min(y1, y2) * k, w: Math.abs(x2 - x1) * k, h: Math.abs(y2 - y1) * k, line: { color, width, ...((back ? end : start) ? { beginArrowType: 'triangle' } : {}), ...((back ? start : end) ? { endArrowType: 'triangle' } : {}) } }); });
const diagram = (s, a, y0) => {
  a.nodes.filter(n => n[4] === 'g').forEach(([x, y, w, h]) => s.addShape(S.ROUNDED_RECTANGLE, { rectRadius: .08, x: .6 + x * K, y: y0 + y * K, w: w * K, h: h * K, fill: { color: BG }, line: { color: GR, width: 1.25, dashType: 'dash' } }));
  a.edges.forEach(e => { const both = typeof e.at(-1) === 'string'; route(s, both ? e.slice(0, -1) : e, .6, y0, K, MUT, 1.5, true, both); });
  a.nodes.filter(n => n[4] !== 'g').forEach(([x, y, w, h, k, t]) => { const [f, l, c = INK] = KIND[k]; box(s, rich(t), .6 + x * K, y0 + y * K, w * K, h * K, f, l, { fontSize: 14, color: c }); });
  a.labels.forEach(([x, y, t]) => T(s, t, .6 + x * K, y0 + (y - 12) * K, t.length * .098 + .15, .28, { fontSize: 13, color: MUT, valign: 'middle' })); };
const hex = { on: THEME.accent1, off: THEME.accent4 };
const barChart = (s, c, x, y, w, h, o = {}) => { const two = c.series.length > 1;
  s.addChart(p.charts.BAR, c.series.map((n, i) => ({ name: n, labels: c.labels, values: c.values[i] })), { x, y, w, h, barDir: 'bar', barGapWidthPct: 45, ...axis, chartColors: two ? [GR, AG] : c.labels.map((_, i) => c.hi.includes(i) ? hex.on : hex.off), catAxisOrientation: 'maxMin', valAxisHidden: true, valGridLine: { style: 'none' }, valAxisMinVal: 0, valAxisMaxVal: c.max, showValue: true, dataLabelPosition: 'outEnd', dataLabelFormatCode: `0.0"${c.unit}"`, showLegend: two, legendPos: 't', altText: c.title, ...o }); };

// ---------------------------------------------------------------- cover
section('Summary');
{ const s = slide('The document extraction playbook', 'Your system reads 99 percent of the fields correctly. But with 65 fields in a document, only about half of the documents come out with every field right. This deck is about knowing which field is wrong. The nine small diagrams are the nine methods. Orange marks a decision by a person. The companion PDF has pseudocode, evidence, failure tables, a worked example and sources.', 'Cover');
  s.addText('Nine ways to turn documents into data you can trust, and how each one fails', { placeholder: 'body' });
  A.forEach((a, i) => { const k = 1.62 / 674, x0 = 7.15 + i % 3 * 1.95, y0 = 1.55 + Math.floor(i / 3) * 1.6, dy = (.5 - a.h * k) / 2;
    a.edges.forEach(e => route(s, e, x0, y0 + dy, k, BG, 1, false));
    a.nodes.forEach(([x, y, w, h, t]) => { const c = t === 'd' ? HU : 'ra'.includes(t) ? BG : AG; s.addShape(S.ROUNDED_RECTANGLE, { rectRadius: .02, x: x0 + x * k, y: y0 + dy + y * k, w: w * k, h: h * k, fill: { color: c }, line: { color: t === 'd' ? HU : BG, width: 1.25 } }); });
    T(s, a.name, x0, y0 + .6, 1.9, .3, { fontSize: 12, bold: true, color: BG }); });
  T(s, 'December 2026', .7, 6.65, 4, .3, { fontSize: 14, color: BG }); }

{ const s = slide('A field can be wrong in four ways', 'Each kind of error needs a different check. Wrong place is the dangerous one: the value is real, it has the right format and it is printed on the page. In our invented example, 8 of 18 errors were of this kind, and all three errors that got past every check were too. Sort your own errors into these four groups before you build anything.');
  box(s, [{ text: 'Invoice date', options: { bold: true } }, { text: ': what can go wrong?' }], 4.4, 1.5, 4.53, .65, AG, AG, { color: BG, fontSize: 17 });
  s.addShape(S.LINE, { x: 6.665, y: 2.15, w: 0, h: .25, line: { color: MUT, width: 1.5 } }); s.addShape(S.LINE, { x: 2, y: 2.4, w: 9.33, h: 0, line: { color: MUT, width: 1.5 } });
  [['Wrong value', 'The date is on the page, but one digit was misread', 'q', 'Look for the value on the page, and test sums'], ['Wrong place', 'It is a real date, but it is the order date', 'd', 'Demand the label, and use your own lists'], ['Missing', 'The date is there, and the field came back empty', 'q', 'Mark required fields, and count rows'], ['Invented', 'There is no date, and one was returned anyway', 'q', 'Look for the value on the page, and allow “not found”']].forEach(([t, d, k, c], i) => { const x = .6 + i * 3.11, W = 2.8; seg(s, x + W / 2, 2.4, x + W / 2, 2.7);
    box(s, [{ text: t, options: { bold: true, fontSize: 18, breakLine: true } }, { text: d, options: { fontSize: 14 } }], x, 2.7, W, 1.5, KIND[k][0], KIND[k][1]); T(s, 'What catches it', x, 4.45, W, .3, { fontSize: 14, bold: true, color: AG }); T(s, c, x, 4.78, W, .7, { fontSize: 14 }); });
  T(s, 'The hardest to catch is a real value from the wrong place.', .6, 5.85, 12.1, .4, { fontSize: 18, bold: true });
  src(s, 'The four groups are this playbook’s own.'); }

{ const s = slide('Nine methods answer four questions', 'Pick one way to read the page, add the others where your documents need them, and never leave out the third question. If you can only do three, point to the source, check with code, and review single fields with a random sample.');
  [['How do you read the page?', 'Pick one to start', [1, 2, 3]], ['Is it long or mixed?', 'Make the job smaller', [4, 5]], ['Is it right?', 'Never skip this one', [6, 7, 8]], ['What about the rest?', 'A few fields, not all', [9]]].forEach(([q, d, L], i) => { const x = .6 + i * 3.11, W = 2.8;
    if (i < 3) seg(s, x + W, 2.1, x + 3.11, 2.1);
    box(s, [{ text: q, options: { bold: true, fontSize: 16, breakLine: true } }, { text: d, options: { fontSize: 14 } }], x, 1.6, W, 1, AG, AG, { color: BG });
    L.forEach((n, j) => box(s, `${n}. ${A[n - 1].name}`, x, 2.9 + j * .8, W, .62, BG, GR, { fontSize: 15 })); });
  T(s, 'In the diagrams', .6, 6.08, 1.8, .34, { fontSize: 14, bold: true, valign: 'middle' });
  [['An AI model', 'm'], ['Ordinary code', 'p'], ['A person decides', 'd'], ['Rules and evidence', 'r']].forEach(([t, k], i) => { const x = 2.7 + i * 2.35; s.addShape(S.ROUNDED_RECTANGLE, { rectRadius: .04, x, y: 6.15, w: .3, h: .2, fill: { color: KIND[k][0] }, line: { color: KIND[k][1], width: 1.25 } }); T(s, t, x + .42, 6.08, 1.9, .34, { fontSize: 14, valign: 'middle' }); }); }

// ---------------------------------------------------------------- choose
section('Choose');
{ const s = slide('Start from what people say about their documents', 'Each sentence in the left column points to a method. The question on the right usually finds the real problem faster than a new model does.');
  table(s, [['What people say', 'Start with', 'What to ask'], ['“It’s the same form every month”', '1. Text and rules', 'Why is a model reading it?'], ['“The scans are terrible”', '2. OCR, then extract', 'Can you read them yourself?'], ['“Every supplier has its own layout”', '3. Read the page image', 'What do we compare the answer with?'], ['“It all arrives in one big PDF”', '4. Sort and split first', 'Who finds out when a split is wrong?'], ['“The table came back too short”', '5. Section by section', 'How many rows should there be?'], ['“Where did it get this number?”', '6. Point to the source', 'Can code find the quote on the page?'], ['“The total doesn’t add up”', '7. Check with code', 'Which rules must always hold?'], ['“We can’t afford a mistake here”', '8. Read it twice', 'Do the two readers fail differently?'], ['“People still check everything”', '9. Review single fields', 'Which fields did they really correct?']], .6, 1.4, 12.13, [4.3, 3, 4.83], { rowH: .51, fs: 16 }); }

// ---------------------------------------------------------------- the nine
section('The nine methods');
A.forEach(a => { const s = slide(a.title, a.notes);
  T(s, `${a.n} of 9  ·  ${a.where}`, .6, .16, 6, .26, { fontSize: 12, bold: true, color: AG });
  diagram(s, a, 1.35 + (3.35 - a.h * K) / 2);
  head(s, 'Use it when', .6, 4.95, 4); bullets(s, a.use, .6, 5.36, 4.05, 1.1, { fontSize: 14 });
  head(s, 'Be careful when', 4.75, 4.95, 4); bullets(s, a.avoid, 4.75, 5.36, 3.85, 1.1, { fontSize: 14 });
  T(s, a.stat, 8.75, 4.86, 4, .55, { fontSize: 28, bold: true, color: AG, valign: 'middle' }); T(s, a.statText, 8.75, 5.45, 3.98, .95, { fontSize: 14 });
  src(s, (a.short.startsWith('Calculated') ? '' : 'Source: ') + a.short); });

// ---------------------------------------------------------------- combine
section('Combine and run');
{ const s = slide('Every method is good at something and blind to something', 'The first three read the page. The next two make the job small enough to do well. The last four tell you what to trust. The entries are this playbook’s judgment, not measurements.');
  table(s, [['', 'Cost', 'What you set up', 'Best for', 'How it usually fails'], ...A.map(a => [`${a.n}. ${a.name}`, a.cost, a.setup, a.best, a.weak])], .6, 1.4, 12.13, [2.85, 2.3, 2.3, 2.28, 2.4], { rowH: .51, fs: 13 });
  src(s, 'Typical cases, judged by this playbook. Not measurements.'); }

{ const s = slide('Many errors are questions that nobody answered', 'Which date? Which total? Write one line for each field. Then give ten documents to two colleagues and let them fill in the list separately. Where they disagree, the list is unclear, and no model can fix that.');
  table(s, [['Write down for each field', 'Example', 'What it prevents'], ['Name and meaning', 'The date the supplier issued it, not the order date', 'Wrong place'], ['Format, as printed', '“26 Mar 2026”. Code turns it into 2026-03-26', 'Silent changes'], ['May it be absent?', 'No for the invoice date, yes for the order number', 'Invented values'], ['The rule it must pass', 'Not after the due date', 'Wrong value'], ['How serious a mistake is', 'High for the bank account, low for the phone number', 'Reviewing the wrong things']], .6, 1.5, 12.13, [3.2, 5.73, 3.2], { rowH: .56, fs: 16 });
  T(s, 'Test the list on two people before you test it on a model.', .6, 5.5, 12.1, .4, { fontSize: 18, bold: true });
  src(s, 'This playbook’s recommendation.'); }

{ const s = slide('99% of fields right can mean half of the documents wrong', 'This table assumes that errors fall at random. Real errors often come in groups on a few bad documents, so the real share is often higher. To get 95 of 100 documents fully right with 65 fields, each field must be right 99.92 percent of the time. Reading alone will rarely get there. Checks and a short review can.');
  head(s, 'Documents with every field right', .6, 1.45, 7);
  table(s, [['Fields right', '10 fields', '20 fields', '40 fields', '65 fields'], ...[.95, .99, .995, .999].map(q => [`${+(q * 100).toFixed(1)}%`, ...[10, 20, 40, 65].map(n => `${Math.round(100 * q ** n)}%`)])], .6, 1.95, 7.3, [1.9, 1.35, 1.35, 1.35, 1.35], { rowH: .56, fs: 16, right: true });
  T(s, '99.92%', 8.4, 1.5, 4.4, .7, { fontSize: 38, bold: true, color: AG }); T(s, 'needed for each field, if 95 of 100 documents with 65 fields must be fully right', 8.4, 2.25, 4.3, 1, { color: MUT });
  head(s, 'Set the goal per field', 8.4, 3.55, 4.3); T(s, 'A wrong bank account and a wrong phone number should not share one average', 8.4, 4, 4.3, .8, { color: MUT });
  head(s, 'Test enough documents', .6, 5.1, 7); T(s, 'To show that one field is wrong less than 1% of the time, check 299 random documents and find no error in it. Count documents, not fields.', .6, 5.55, 7.3, .8, { color: MUT });
  src(s, 'Calculated by this playbook, as if errors fall at random. Test sizes: 95% confidence, one-sided.'); }

{ const s = slide('Together, three checks caught 15 of 18 errors', 'This is a real program in the repository, and it runs offline with Python. The invoices are invented and the errors were planted to show how the checks differ, so the counts say nothing about real documents. 96 percent of the fields were right, but only 26 of 40 invoices. The three errors that got past everything were real values from the wrong place, and both readings made the same mistake.');
  table(s, [['Check', 'Errors caught', 'Good fields sent', 'Invoices all right'], ['No check', '', '', '26 of 40'], ['Found on the page (6)', '8 of 18', '0', '32 of 40'], ['Rules in code (7)', '5 of 18', '10', '30 of 40'], ['Second reading (8)', '13 of 18', '8', '35 of 40'], ['All three together', '15 of 18', '18', '37 of 40']], .6, 1.5, 8.1, [2.7, 1.75, 1.85, 1.8], { rowH: .6, fs: 15, right: true });
  T(s, '33 of 480', 9.2, 1.5, 3.6, .7, { fontSize: 34, bold: true, color: AG }); T(s, 'fields go to a person, instead of all of them', 9.2, 2.25, 3.5, .8, { color: MUT });
  head(s, 'Try it', 9.2, 3.4, 3.5); T(s, 'It shows what each check catches, and lists the fields to review', 9.2, 3.85, 3.5, .8, { color: MUT });
  T(s, 'python3 src/example/extract_check.py', 9.2, 4.85, 3.7, .35, { fontSize: 11, bold: true, fontFace: 'Courier New' });
  T(s, 'All three missed errors were real values from the wrong place.', .6, 5.6, 12.1, .4, { fontSize: 18, bold: true });
  src(s, 'Invented invoices with planted errors. Invoices all right: after a person corrects the fields that were sent.'); }

{ const s = slide('Six weeks to one document type, with three decisions', 'Choose a type that arrives every day and has up to about 20 fields. People check every field until the errors that the checks miss stay within your limit. The plan is a recommendation, not a tested method.');
  [['Week 1', 'Field list', 'q'], ['Decision 1', 'Worth building?', 'd'], ['Weeks 2–3', 'Reader and checks', 'q'], ['Decision 2', 'Good enough to try?', 'd'], ['Weeks 4–5', 'People check all', 'q'], ['Decision 3', 'Review less?', 'd'], ['Week 6', 'Only doubtful fields', 'q']].forEach(([t, d, k], i) => { const x = .6 + i * 1.755, W = 1.6; if (i < 6) seg(s, x + W, 2.05, x + 1.755, 2.05); box(s, [{ text: t, options: { bold: true, fontSize: 14, breakLine: true } }, { text: d, options: { fontSize: 12 } }], x, 1.55, W, 1, KIND[k][0], KIND[k][1]); });
  table(s, [['Decision', 'The question', '“No” means'], ['1. Worth building?', 'Do two people agree, and does somebody use the fields?', 'Fix the list, or ask for digital files'], ['2. Good enough to try?', 'Do the checks find most of the errors?', 'Fix the largest kind of error first'], ['3. Review less?', 'Do missed errors stay within the limit for serious fields?', 'People keep checking those fields']], .6, 3.15, 12.13, [2.9, 5.3, 3.93], { rowH: .6, fs: 16 });
  src(s, 'This playbook’s recommendation. Six weeks is a planning figure, not a promise.'); }

{ const s = slide('Three things to do this week', 'None of these needs a new tool. Sorting the errors is the most useful: the largest group tells you what to build next.', 'Closing');
  [['Take 20 documents', 'Pick them at random from last month. Count how many have every field right'], ['Sort the errors', 'Wrong value, wrong place, missing or invented. The largest group comes first'], ['Write one rule', 'Choose a sum, a date or a list that would have caught an error you found']].forEach(([a, d], i) => { const x = .7 + i * 4.05; s.addShape(S.ROUNDED_RECTANGLE, { rectRadius: .06, x, y: 2.1, w: 3.75, h: 3.1, fill: { color: BG }, line: { color: BG, width: .5 } }); s.addText(String(i + 1), { shape: S.ROUNDED_RECTANGLE, rectRadius: .08, x: x + .3, y: 2.4, w: .55, h: .55, fill: { color: HU }, line: { color: HU, width: .5 }, fontSize: 16, bold: true, color: BG, align: 'center', valign: 'middle', margin: 0 }); T(s, a, x + .3, 3.2, 3.2, .4, { fontSize: 20, bold: true }); T(s, d, x + .3, 3.72, 3.15, 1.3, { fontSize: 16, color: MUT }); });
  T(s, 'Pseudocode, failure tables, checklist and all sources: Document-extraction-playbook.pdf', .7, 6.15, 11.9, .4, { fontSize: 16, color: BG }); }

{ const s = slide('Sources', 'Several of these are preprints, and some measure something close to field extraction, not the thing itself. They measure different things, so do not compare numbers across slides.');
  const X = 'https://arxiv.org/abs/', L = [['American Medical Directory Panel, 2026 (rules, two readers)', X + '2611.25218'], ['VAREX, 2026 (layout, PDF only)', X + '2603.15118'], ['OCR Hinders RAG, 2025 (reading errors)', X + '2412.02592'], ['Vision language models are blind, 2024', X + '2407.06581'], ['LLMs for Page Stream Segmentation, 2024', X + '2408.11981'], ['ExtractBench, 2026 (number of fields)', X + '2602.12247'], ['Verifiability in Generative Search, 2023', X + '2304.09848'], ['Correlated Errors in LLMs, 2025', X + '2506.07962'], ['Barchard and Pace, 2011 (checking by eye)', 'https://doi.org/10.1016/j.chb.2011.04.004']];
  L.forEach(([t, url], i) => T(s, [{ text: t, options: { bold: true, breakLine: true } }, { text: url.replace('https://', ''), options: { hyperlink: { url }, color: AG } }], .6 + Math.floor(i / 5) * 6.2, 1.4 + i % 5 * .84, 5.95, .6, { fontSize: 14 }));
  T(s, [{ text: 'The four kinds of error, the choice of methods, the plan and the field list are this playbook’s recommendations, not findings from these sources.', options: { breakLine: true } }, { text: 'This is an independent project, not affiliated with, sponsored by or endorsed by any organization or project named in it.', options: { bold: true } }], .6, 5.85, 12.1, .7, { fontSize: 13, color: MUT }); }

// ---------------------------------------------------------------- write
async function workbook(chartXml) {
  const pts = (x, tag) => [...((x.match(new RegExp(`<c:${tag}>[\\s\\S]*?</c:${tag}>`)) || [''])[0]).matchAll(/<c:pt idx="\d+">\s*<c:v>([^<]*)<\/c:v>/g)].map(m => m[1]);
  const series = chartXml.match(/<c:ser>[\s\S]*?<\/c:ser>/g), cats = pts(series[0], 'cat'), vals = series.map(x => pts(x, 'val'));
  const str = (ref, t) => `<c r="${ref}" t="inlineStr"><is><t>${t}</t></is></c>`, col = i => String.fromCharCode(66 + i);
  const rows = [str('A1', 'Category') + series.map((x, i) => str(col(i) + 1, pts(x, 'tx')[0])).join(''), ...cats.map((c, r) => str('A' + (r + 2), c) + vals.map((v, i) => `<c r="${col(i)}${r + 2}"><v>${v[r]}</v></c>`).join(''))];
  const H = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>', M = 'http://schemas.openxmlformats.org/spreadsheetml/2006/main', R = 'http://schemas.openxmlformats.org/officeDocument/2006/relationships', PR = 'http://schemas.openxmlformats.org/package/2006', CT = 'application/vnd.openxmlformats-officedocument.spreadsheetml', o = { createFolders: false }, w = new JSZip();
  w.file('[Content_Types].xml', `${H}<Types xmlns="${PR}/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Override PartName="/xl/workbook.xml" ContentType="${CT}.sheet.main+xml"/><Override PartName="/xl/worksheets/sheet1.xml" ContentType="${CT}.worksheet+xml"/><Override PartName="/xl/styles.xml" ContentType="${CT}.styles+xml"/></Types>`, o);
  w.file('_rels/.rels', `${H}<Relationships xmlns="${PR}/relationships"><Relationship Id="rId1" Type="${R}/officeDocument" Target="xl/workbook.xml"/></Relationships>`, o);
  w.file('xl/workbook.xml', `${H}<workbook xmlns="${M}" xmlns:r="${R}"><sheets><sheet name="Sheet1" sheetId="1" r:id="rId1"/></sheets></workbook>`, o);
  w.file('xl/_rels/workbook.xml.rels', `${H}<Relationships xmlns="${PR}/relationships"><Relationship Id="rId1" Type="${R}/worksheet" Target="worksheets/sheet1.xml"/><Relationship Id="rId2" Type="${R}/styles" Target="styles.xml"/></Relationships>`, o);
  w.file('xl/styles.xml', `${H}<styleSheet xmlns="${M}"><fonts count="1"><font><sz val="11"/><name val="Arial"/></font></fonts><fills count="2"><fill><patternFill patternType="none"/></fill><fill><patternFill patternType="gray125"/></fill></fills><borders count="1"><border/></borders><cellStyleXfs count="1"><xf/></cellStyleXfs><cellXfs count="1"><xf xfId="0"/></cellXfs></styleSheet>`, o);
  w.file('xl/worksheets/sheet1.xml', `${H}<worksheet xmlns="${M}"><sheetData>${rows.map((r, i) => `<row r="${i + 1}">${r}</row>`).join('')}</sheetData></worksheet>`, o);
  return w.generateAsync({ type: 'nodebuffer', compression: 'DEFLATE' });
}

(async () => {
  await p.writeFile({ fileName: OUT });
  const z = await JSZip.loadAsync(fs.readFileSync(OUT)); // pptxgenjs cannot write theme colors, so set them here
  for (const f of Object.keys(z.files).filter(f => /^ppt\/theme\/theme\d+\.xml$/.test(f))) {
    let x = await z.file(f).async('string'); const { name, ...cols } = THEME;
    x = x.replace(/<a:clrScheme[\s\S]*?<\/a:clrScheme>/, `<a:clrScheme name="${name}">` + ['dk1', 'lt1', 'dk2', 'lt2', 'accent1', 'accent2', 'accent3', 'accent4', 'accent5', 'accent6', 'hlink', 'folHlink'].map(k => `<a:${k}><a:srgbClr val="${cols[k]}"/></a:${k}>`).join('') + '</a:clrScheme>');
    z.file(f, x); }
  const dropFolders = zip => Object.keys(zip.files).filter(f => zip.files[f].dir).forEach(f => { delete zip.files[f]; });
  // pptxgenjs points bar and line charts at a third axis that it never declares
  for (const f of Object.keys(z.files).filter(f => /^ppt\/charts\/chart\d+\.xml$/.test(f))) {
    const x = await z.file(f).async('string'), known = new Set([...x.matchAll(/<c:(?:cat|val|ser|date)Ax>\s*<c:axId val="(\d+)"/g)].map(m => m[1]));
    // Keynote rejects the workbook pptxgenjs embeds and then draws no chart, so write a minimal one from the same data
    const rel = await z.file(f.replace('charts/', 'charts/_rels/') + '.rels').async('string');
    z.file('ppt/embeddings/' + rel.match(/embeddings\/([^"]+\.xlsx)/)[1], await workbook(x));
    z.file(f, x.replace(/<c:axId val="(\d+)"\/>/g, (m, id) => known.has(id) ? m : '')); }
  // pptxgenjs can give two shapes on a slide the same id
  for (const f of Object.keys(z.files).filter(f => /^ppt\/slides\/slide\d+\.xml$/.test(f))) {
    let n = 0; z.file(f, (await z.file(f).async('string')).replace(/(<p:cNvPr id=")\d+"/g, (m, a) => `${a}${++n}"`)); }
  dropFolders(z);
  fs.writeFileSync(OUT, await z.generateAsync({ type: 'nodebuffer', compression: 'DEFLATE' })); console.log('wrote', OUT);
})();
