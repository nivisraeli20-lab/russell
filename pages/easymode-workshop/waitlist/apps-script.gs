// רשימת המתנה: מקבל את הטופס מהדף ומוסיף שורה לגיליון.
function doPost(e) {
  var p = e.parameter || {};
  if (p.website) return reply_();                       // שדה מלכודת לבוטים
  if (!p.name || !p.phone || !p.email) return reply_();
  var lock = LockService.getScriptLock();
  lock.waitLock(10000);
  try {
    var sheet = SpreadsheetApp.getActiveSpreadsheet().getSheets()[0];
    sheet.appendRow([
      new Date(),
      clean_(p.name),
      "'" + String(p.phone).slice(0, 30),                // שומר את ה-0 בהתחלה
      clean_(p.email),
      p.consent ? 'כן' : 'לא',
      clean_(p.source)
    ]);
  } finally {
    lock.releaseLock();
  }
  return reply_();
}

function clean_(v) {
  v = String(v || '').slice(0, 200);
  return /^[=+\-@]/.test(v) ? "'" + v : v;              // מונע נוסחאות זדוניות בגיליון
}

function reply_() {
  return ContentService.createTextOutput('{"ok":true}').setMimeType(ContentService.MimeType.JSON);
}
