/**
 * 3학년부 AI 에이전트 연수 · 안내와 신청
 *
 * 쓰는 법
 * 1) 새 구글 시트 → 확장 프로그램 → Apps Script
 * 2) 이 파일 내용을 Code.gs 에 붙여 넣고, 파일 추가(+) → HTML → 이름 "index" 로 index.html 내용을 붙여 넣기
 * 3) 배포 → 새 배포 → 유형: 웹 앱 → 실행: 나 / 액세스: 모든 사용자 → 배포 → 나온 주소(…/exec)를 카톡방에 공유
 * 고친 뒤에는 배포 → 배포 관리 → 연필 → 버전: 새 버전 → 배포 (주소는 그대로)
 *
 * 한 사람 = 한 줄. 이름 + 비밀번호 4자리로 내 신청을 다시 불러와 고칠 수 있습니다.
 * 비밀번호는 해시로만 저장합니다. B열을 비우면 그 사람의 비밀번호가 초기화됩니다.
 */
const SHEET_NAME = '신청';
const HEADERS = ['key', 'pin', '이름', '교과', '가능한 시간', '다른 가능 시간', '사용할 컴퓨터', '개인 Gmail', '만들어 보고 싶은 것', '처음 제출', '마지막 수정'];
const SLOTS = [
  { id: 'd28a', day: '12.28 (월)', label: '2~3교시', time: '9:10 – 10:40' },
  { id: 'd28b', day: '12.28 (월)', label: '5~6교시', time: '12:20 – 13:50' },
  { id: 'd28c', day: '12.28 (월)', label: '7~8교시', time: '14:00 – 15:30' },
  { id: 'd29a', day: '12.29 (화)', label: '1~2교시', time: '8:20 – 9:50' },
  { id: 'd29b', day: '12.29 (화)', label: '점심 뒤', time: '12:00 – 13:00' },
  { id: 'd30a', day: '12.30 (수)', label: '1~2교시', time: '8:20 – 9:50' },
  { id: 'd30b', day: '12.30 (수)', label: '3~4교시', time: '10:00 – 11:30' }
];
const PC_OPTIONS = ['내 노트북', '학교 PC', '아직 모름'];
const GMAIL_OPTIONS = ['있음', '없음', '모름'];
const LIMITS = { name: 20, subject: 20, other: 200, wish: 500 };
const MAX_FAILS = 5, LOCK_SECONDS = 600;

function doGet() {
  return HtmlService.createTemplateFromFile('index').evaluate()
    .setTitle('3학년부 AI 에이전트 연수 신청')
    .addMetaTag('viewport', 'width=device-width, initial-scale=1');
}

function sheet_() {
  const ss = SpreadsheetApp.getActiveSpreadsheet();
  let sh = ss.getSheetByName(SHEET_NAME);
  if (!sh) {
    sh = ss.insertSheet(SHEET_NAME);
    sh.getRange('A:K').setNumberFormat('@');
    sh.appendRow(HEADERS);
    sh.setFrozenRows(1);
    sh.hideColumns(1, 2);
  }
  return sh;
}

// 시트에서 수식으로 실행되지 않도록 = + - @ 로 시작하는 값 앞에 ' 를 붙임
function clean_(v, max) {
  let s = String(v == null ? '' : v).trim().slice(0, max);
  if (/^[=+\-@]/.test(s)) s = "'" + s;
  return s;
}
function unquote_(s) { s = String(s == null ? '' : s); return s.charAt(0) === "'" ? s.slice(1) : s; }
function key_(name) { return String(name || '').replace(/\s+/g, '').toLowerCase(); }
function hash_(key, pin) {
  const b = Utilities.computeDigest(Utilities.DigestAlgorithm.SHA_256, 'g3-2026:' + key + ':' + pin, Utilities.Charset.UTF_8);
  return Utilities.base64Encode(b);
}
function slotText_(ids) {
  return SLOTS.filter(s => (ids || []).indexOf(s.id) !== -1).map(s => s.day + ' ' + s.label).join(', ');
}
function slotIds_(text) {
  const t = String(text || '');
  return SLOTS.filter(s => t.indexOf(s.day + ' ' + s.label) !== -1).map(s => s.id);
}
function find_(sh, key) {
  const v = sh.getDataRange().getDisplayValues();
  for (let i = 1; i < v.length; i++) if (v[i][0] === key) return { index: i + 1, values: v[i] };
  return null;
}
function locked_(key) { return Number(CacheService.getScriptCache().get('fail:' + key) || 0) >= MAX_FAILS; }
function fail_(key) {
  const c = CacheService.getScriptCache();
  c.put('fail:' + key, String(Number(c.get('fail:' + key) || 0) + 1), LOCK_SECONDS);
}

/* ---------- 페이지에서 google.script.run 으로 부르는 함수 ---------- */

// 시간별 신청 인원 (이름은 내보내지 않음)
function getSummary() {
  const rows = sheet_().getDataRange().getDisplayValues().slice(1).filter(r => r[0]);
  const counts = {};
  SLOTS.forEach(s => counts[s.id] = 0);
  rows.forEach(r => slotIds_(r[4]).forEach(id => counts[id]++));
  return { total: rows.length, slots: SLOTS, counts: counts, pc: PC_OPTIONS, gmail: GMAIL_OPTIONS };
}

function loadMine(name, pin) {
  const key = key_(clean_(name, LIMITS.name));
  if (!key || !/^[0-9]{4}$/.test(String(pin))) return { ok: false, error: 'bad_input' };
  if (locked_(key)) return { ok: false, error: 'locked' };
  const f = find_(sheet_(), key);
  if (!f) return { ok: false, error: 'not_found' };
  if (f.values[1] && f.values[1] !== hash_(key, pin)) { fail_(key); return { ok: false, error: 'bad_pin' }; }
  const v = f.values;
  return { ok: true, row: { name: unquote_(v[2]), subject: unquote_(v[3]), slots: slotIds_(v[4]), other: unquote_(v[5]), pc: v[6], gmail: v[7], wish: unquote_(v[8]) } };
}

function saveMine(d) {
  d = d || {};
  const name = clean_(d.name, LIMITS.name);
  const pin = String(d.pin || '');
  const key = key_(name);
  if (!key || !/^[0-9]{4}$/.test(pin)) return { ok: false, error: 'bad_input' };
  if (locked_(key)) return { ok: false, error: 'locked' };
  const lock = LockService.getScriptLock();
  try {
    lock.waitLock(10000);
    const sh = sheet_();
    const f = find_(sh, key);
    const h = hash_(key, pin);
    if (f && f.values[1] && f.values[1] !== h) { fail_(key); return { ok: false, error: 'bad_pin' }; }
    const now = Utilities.formatDate(new Date(), 'Asia/Seoul', 'yyyy-MM-dd HH:mm');
    const row = [key, h, name, clean_(d.subject, LIMITS.subject), slotText_(d.slots), clean_(d.other, LIMITS.other),
      PC_OPTIONS.indexOf(d.pc) !== -1 ? d.pc : '', GMAIL_OPTIONS.indexOf(d.gmail) !== -1 ? d.gmail : '', clean_(d.wish, LIMITS.wish)];
    if (f) {
      sh.getRange(f.index, 1, 1, HEADERS.length).setValues([row.concat([f.values[9], now])]);
      return { ok: true, updated: true, summary: getSummary() };
    }
    sh.appendRow(row.concat([now, now]));
    return { ok: true, created: true, summary: getSummary() };
  } finally {
    lock.releaseLock();
  }
}
