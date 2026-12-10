/**
 * R Dynamic Plus — Meta Lead Ads → Google Sheet + Gmail (free, replaces the Zapier workflow)
 *
 * Every 5 minutes: pulls new leads from every lead form on the Facebook page,
 * adds a row to the "Meta" tab and sends the same Arabic lead email as before.
 *
 * Setup (once):
 *   1. Open the sheet "R DYNAMIC CAR - by T Leads - MET" → Extensions → Apps Script.
 *   2. Paste this whole file, save.
 *   3. Project Settings → Script properties → add:  META_PAGE_TOKEN = <page access token>
 *   4. Run  setup()  once and approve the permissions.
 *   Done. testConnection() checks the token without sending anything.
 */

// ---------- Settings ----------
const PAGE_ID = '992190777586770';            // Rent a car in dubai-تأجير سيارات
const GRAPH_VERSION = 'v23.0';                // update here if Meta says the version is too old
const SPREADSHEET_ID = '1BqITJmhmfGt91x1z5JaH2b1Q2qfWFgviT9Hhg5Wbra4';
const SHEET_GID = 32145978;                   // "Meta" tab
const NOTIFY_TO = 'rdynamicplus@gmail.com';
const FROM_NAME = 'R Dynamic Plus Leads';
// First run picks up everything after this moment (the last lead Zapier delivered was 2026-12-07 19:12 UTC).
const BACKFILL_FROM = '2026-12-07T19:13:00Z';
const TZ = 'Asia/Dubai';

// ---------- Entry points ----------

/** Run once: creates the 5-minute trigger and does a first check. */
function setup() {
  ScriptApp.getProjectTriggers()
    .filter(t => t.getHandlerFunction() === 'checkNewLeads')
    .forEach(t => ScriptApp.deleteTrigger(t));
  ScriptApp.newTrigger('checkNewLeads').timeBased().everyMinutes(5).create();
  checkNewLeads();
}

/** Checks the token and lists the page's lead forms. Sends nothing. */
function testConnection() {
  const forms = getForms_();
  Logger.log('OK — %s lead forms found:\n%s', forms.length, forms.map(f => `${f.name} (${f.status})`).join('\n'));
}

/** Runs every 5 minutes. */
function checkNewLeads() {
  const lock = LockService.getScriptLock();
  if (!lock.tryLock(30000)) return;
  try {
    const props = PropertiesService.getScriptProperties();
    const since = Number(props.getProperty('LAST_TS') || Math.floor(Date.parse(BACKFILL_FROM) / 1000));
    const seen = new Set(JSON.parse(props.getProperty('SEEN_IDS') || '[]'));

    let leads = [];
    for (const form of getForms_()) {
      leads = leads.concat(getLeads_(form.id, since - 60)); // 60s overlap; duplicates are skipped by id
    }
    leads = leads.filter(l => !seen.has(l.id));
    leads.sort((a, b) => Date.parse(a.created_time) - Date.parse(b.created_time));

    const sheet = getSheet_();
    let maxTs = since;
    for (const raw of leads) {
      const lead = mapLead_(raw);
      sheet.appendRow([
        lead.signupDate, lead.phone ? "'" + lead.phone : '', lead.name, lead.email,
        lead.arrival, lead.period, lead.car, '', '', '', lead.note, 'New',
      ]);
      const mail = buildEmail_(lead);
      MailApp.sendEmail({ to: NOTIFY_TO, subject: mail.subject, htmlBody: mail.html, name: FROM_NAME });
      seen.add(raw.id);
      maxTs = Math.max(maxTs, Math.floor(Date.parse(raw.created_time) / 1000));
    }

    props.setProperty('LAST_TS', String(maxTs));
    props.setProperty('SEEN_IDS', JSON.stringify(Array.from(seen).slice(-500)));
    props.deleteProperty('LAST_ERROR_MAIL');
  } catch (e) {
    notifyError_(e);
    throw e;
  } finally {
    lock.releaseLock();
  }
}

// ---------- Meta Graph API ----------

function graph_(pathOrUrl, params) {
  const token = PropertiesService.getScriptProperties().getProperty('META_PAGE_TOKEN');
  if (!token) throw new Error('META_PAGE_TOKEN is missing in Script properties.');
  let url = pathOrUrl;
  if (!/^https:/.test(url)) {
    const q = Object.entries(Object.assign({}, params, { access_token: token }))
      .map(([k, v]) => `${k}=${encodeURIComponent(v)}`).join('&');
    url = `https://graph.facebook.com/${GRAPH_VERSION}/${pathOrUrl}?${q}`;
  }
  const res = UrlFetchApp.fetch(url, { muteHttpExceptions: true });
  const body = JSON.parse(res.getContentText());
  if (res.getResponseCode() !== 200 || body.error) {
    throw new Error(`Meta API ${res.getResponseCode()}: ${body.error ? body.error.message : res.getContentText()}`);
  }
  return body;
}

function getForms_() {
  let page = graph_(`${PAGE_ID}/leadgen_forms`, { fields: 'id,name,status', limit: 100 });
  let forms = page.data || [];
  while (page.paging && page.paging.next) {
    page = graph_(page.paging.next);
    forms = forms.concat(page.data || []);
  }
  return forms;
}

function getLeads_(formId, sinceTs) {
  let page = graph_(`${formId}/leads`, {
    fields: 'id,created_time,field_data,platform,campaign_name,ad_name',
    filtering: JSON.stringify([{ field: 'time_created', operator: 'GREATER_THAN', value: sinceTs }]),
    limit: 100,
  });
  let leads = page.data || [];
  while (page.paging && page.paging.next) {
    page = graph_(page.paging.next);
    leads = leads.concat(page.data || []);
  }
  return leads;
}

// ---------- Mapping (same rules as the Zapier workflow) ----------

const CATEGORIES_ = [
  ['email', /e-?mail|بريد|ايميل|إيميل/i],
  ['phone', /phone|mobile|whats|رقم|جوال|هاتف|موبايل|واتس/i],
  ['name', /^full_?name$|^name$|first_?name|last_?name|الاسم|اسم/i],
  ['period', /period|duration|how_?long|days|weeks|months|مدة|مده|ايام|أيام|فترة/i],
  ['car', /car|vehicle|model|سيار|موديل|نوع/i],
  ['arrival', /arriv|date|when|start|pick|وصول|تاريخ|متى|استلام/i],
];

const pretty_ = s => String(s).replace(/[_?]+/g, ' ').replace(/\s+/g, ' ').trim();
// Meta returns choice answers as keys like "range_rover_/_bentley"; make them readable ("Range Rover / Bentley").
const prettyValue_ = v => /^[a-z0-9_\-–/.]+$/.test(v) && !v.includes('@') && !/^\d+$/.test(v)
  ? pretty_(v).replace(/(^|[\s\-/])([a-z])/g, (m, sep, c) => sep + c.toUpperCase()) : v;

function mapLead_(raw) {
  const lead = { name: '', phone: '', email: '', arrival: '', period: '', car: '', extras: [] };
  const firstLast = [];
  for (const f of raw.field_data || []) {
    const key = f.name || '';
    const value = prettyValue_((f.values || []).join(', ').trim());
    if (!value) continue;
    const cat = CATEGORIES_.find(([, re]) => re.test(key));
    if (cat) {
      if (cat[0] === 'name' && /first|last/i.test(key)) { firstLast.push(value); continue; }
      if (!lead[cat[0]]) { lead[cat[0]] = value; continue; }
    }
    lead.extras.push([pretty_(key), value]);
  }
  if (!lead.name && firstLast.length) lead.name = firstLast.join(' ');

  const p = String(raw.platform || '').toLowerCase();
  lead.source = [p.startsWith('ig') ? 'Instagram' : p.startsWith('fb') ? 'Facebook' : 'Meta',
    raw.campaign_name, raw.ad_name].filter(Boolean).join(' · ');
  lead.note = lead.extras.map(([k, v]) => `${k}: ${v}`).concat(`Source: ${lead.source}`).join(' | ');
  lead.signupDate = Utilities.formatDate(new Date(raw.created_time), TZ, 'yyyy-MM-dd HH:mm');
  return lead;
}

// ---------- Email (same design as before) ----------

const esc_ = s => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');

function greeting_(lead) {
  const first = (lead.name.trim().split(/\s+/)[0] || '').trim();
  return [
    `Hello ${first || 'there'},`, '',
    'Thank you for choosing R Dynamic Plus Luxury Car Rental! 🚗',
    `We have received your enquiry${lead.car ? ` for the ${lead.car}` : ''}, and it will be our pleasure to assist you.`, '',
    'Our team is now preparing the available options and our best rates based on your request, and we will share them with you shortly.', '',
    'Kind regards,', 'R Dynamic Plus Team',
  ].join('\n');
}

function buildEmail_(lead) {
  const sheetUrl = `https://docs.google.com/spreadsheets/d/${SPREADSHEET_ID}/edit#gid=${SHEET_GID}`;
  const digits = lead.phone.replace(/\D/g, '');
  const waUrl = digits ? `https://wa.me/${digits}?text=${encodeURIComponent(greeting_(lead))}` : '';
  const rows = [
    ['الاسم', lead.name], ['الجوال', lead.phone], ['الإيميل', lead.email],
    ['تاريخ الوصول', lead.arrival], ['مدة الإيجار', lead.period], ['نوع السيارة', lead.car],
    ...lead.extras, ['المصدر', lead.source], ['وقت التسجيل', `${lead.signupDate} (دبي)`],
  ].filter(([, v]) => v);
  const table = rows.map(([k, v]) =>
    `<tr><td style="padding:9px 12px;color:#6b7280;white-space:nowrap;border-bottom:1px solid #eee;">${esc_(k)}</td>` +
    `<td style="padding:9px 12px;color:#111827;font-weight:600;border-bottom:1px solid #eee;">${esc_(v)}</td></tr>`).join('');
  const waBtn = waUrl ? `<a href="${esc_(waUrl)}" style="display:inline-block;background:#25d366;color:#ffffff;text-decoration:none;padding:12px 22px;border-radius:999px;font-weight:700;margin:4px;">💬 راسل الزبون على الواتساب</a>` : '';
  const sheetBtn = `<a href="${esc_(sheetUrl)}" style="display:inline-block;background:#111827;color:#f1d58c;text-decoration:none;padding:12px 22px;border-radius:999px;font-weight:700;margin:4px;">📊 افتح الشيت</a>`;
  const who = lead.name || lead.phone || lead.email;
  const html = `<!doctype html><html lang="ar" dir="rtl"><body style="margin:0;padding:0;background:#f4f4f5;">
<div dir="rtl" style="max-width:560px;margin:0 auto;padding:20px 12px;font-family:Tahoma,Arial,sans-serif;">
  <div style="background:#1877f2;color:#ffffff;padding:18px 20px;border-radius:14px 14px 0 0;">
    <div style="font-size:13px;color:#dbe7ff;">R Dynamic Plus · Meta Lead Ads</div>
    <div style="font-size:20px;font-weight:700;margin-top:4px;">📘 Lead جديد من ميتا: ${esc_(who)}</div>
  </div>
  <div style="background:#ffffff;padding:8px 8px 18px;border-radius:0 0 14px 14px;">
    <table role="presentation" style="width:100%;border-collapse:collapse;font-size:14px;">${table}</table>
    <div style="text-align:center;margin-top:18px;">${waBtn}${sheetBtn}</div>
  </div>
  <div style="text-align:center;color:#9ca3af;font-size:11px;margin-top:10px;">انبعت تلقائياً من Google Apps Script</div>
</div></body></html>`;
  return { subject: `📘 Lead ميتا: ${who}${lead.car ? ` · ${lead.car}` : ''}`, html };
}

// ---------- Helpers ----------

function getSheet_() {
  const sheet = SpreadsheetApp.openById(SPREADSHEET_ID).getSheets().find(s => s.getSheetId() === SHEET_GID);
  if (!sheet) throw new Error(`Tab with gid ${SHEET_GID} not found.`);
  return sheet;
}

/** Emails the error at most once every 6 hours, so a broken token doesn't go unnoticed. */
function notifyError_(e) {
  const props = PropertiesService.getScriptProperties();
  const last = Number(props.getProperty('LAST_ERROR_MAIL') || 0);
  if (Date.now() - last < 6 * 3600 * 1000) return;
  props.setProperty('LAST_ERROR_MAIL', String(Date.now()));
  MailApp.sendEmail(NOTIFY_TO, '⚠️ سكربت الليدات وقف – Meta Leads Script error',
    `السكربت ما قدر يسحب الليدات من ميتا.\n\nError: ${e && e.message ? e.message : e}\n\n` +
    'إذا الخطأ عن التوكن (token / session / OAuth) لازم تطلع توكن جديد وتحطه في Script properties.');
}
