/**
 * Kidav and Kidakkal family tree - backend for the website.
 * Reads and writes the "People" tab of the live data Google Sheet.
 * Anyone can view. Adding, editing or deleting needs the family password.
 */
const SHEET_ID = '1TRgOkWft1Ag-0_UcU-t_ykjKAtV7BCAqa9_AIT59D_c';
const FAMILY_PASSWORD = 'CHANGE-ME';   // change this to set a new password
const MAX_CELL = 49000;                  // Google Sheets allows 50,000 characters a cell

function doGet(e) {
  try {
    return out_({ title: getTitle_(), people: readPeople_() });
  } catch (err) {
    return out_({ error: String(err.message || err) });
  }
}

function doPost(e) {
  let req;
  try { req = JSON.parse(e.postData.contents); } catch (err) { return out_({ error: 'Bad request' }); }
  if (req.action === 'check') return out_({ ok: req.key === FAMILY_PASSWORD });
  if (req.key !== FAMILY_PASSWORD) return out_({ error: 'Wrong family password' });
  const lock = LockService.getScriptLock();
  lock.waitLock(20000);
  try {
    if (req.action === 'save') savePerson_(req.person);
    else if (req.action === 'delete') deletePerson_(String(req.id || ''));
    else if (req.action === 'title') setTitle_(String(req.title || '').slice(0, 120));
    else return out_({ error: 'Unknown action' });
    SpreadsheetApp.flush();
    return out_({ ok: true, title: getTitle_(), people: readPeople_() });
  } catch (err) {
    return out_({ error: String(err.message || err) });
  } finally {
    lock.releaseLock();
  }
}

/* ---------- helpers ---------- */
function sheet_() { return SpreadsheetApp.openById(SHEET_ID).getSheetByName('People'); }

function headers_(sh) {
  return sh.getRange(1, 1, 1, sh.getLastColumn()).getValues()[0].map(String);
}

function readPeople_() {
  const sh = sheet_();
  const last = sh.getLastRow();
  if (last < 2) return [];
  const h = headers_(sh);
  return sh.getRange(2, 1, last - 1, h.length).getDisplayValues()
    .filter(r => r[0])
    .map(r => { const o = {}; h.forEach((k, i) => { if (r[i] !== '') o[k] = r[i]; }); return o; });
}

function findRow_(sh, id) {
  const last = sh.getLastRow();
  if (last < 2) return -1;
  const ids = sh.getRange(2, 1, last - 1, 1).getDisplayValues();
  for (let i = 0; i < ids.length; i++) if (ids[i][0] === id) return i + 2;
  return -1;
}

function savePerson_(p) {
  if (!p || !p.id || !String(p.name || '').trim()) throw new Error('A name is needed');
  const sh = sheet_();
  const h = headers_(sh);
  const people = readPeople_();
  if (p.parent) {
    // stop a person being made the child of their own descendant
    let x = p.parent, seen = {};
    while (x && !seen[x]) {
      if (x === p.id) throw new Error('A person cannot be the child of their own descendant');
      seen[x] = true;
      const par = people.find(q => q.id === x);
      x = par ? par.parent : '';
    }
  }
  const row = h.map(k => {
    let v = p[k] == null ? '' : String(p[k]);
    if (v.length > MAX_CELL) v = (k === 'photo' || k === 'spousePhoto') ? '' : v.slice(0, MAX_CELL);
    return v;
  });
  let r = findRow_(sh, String(p.id));
  if (r < 0) r = sh.getLastRow() + 1;
  const range = sh.getRange(r, 1, 1, h.length);
  range.setNumberFormat('@');
  range.setValues([row]);
}

function deletePerson_(id) {
  const sh = sheet_();
  if (readPeople_().some(q => q.parent === id)) throw new Error('Remove their children first');
  const r = findRow_(sh, id);
  if (r > 0) sh.deleteRow(r);
}

function getTitle_() {
  const s = SpreadsheetApp.openById(SHEET_ID).getSheetByName('Settings');
  return s ? String(s.getRange('B1').getDisplayValue() || '') : '';
}

function setTitle_(t) {
  if (!t) return;
  SpreadsheetApp.openById(SHEET_ID).getSheetByName('Settings').getRange('B1').setValue(t);
}

function out_(obj) {
  return ContentService.createTextOutput(JSON.stringify(obj)).setMimeType(ContentService.MimeType.JSON);
}
