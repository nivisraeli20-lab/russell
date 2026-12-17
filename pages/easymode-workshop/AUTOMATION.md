# Purchase automation and accounts – workshop 25.12.26
State as of 17.12.26. Re-check before relying on anything here.

## Accounts (which email is where)
- nivisraeli20@gmail.com: the account for this workshop (Gmail, Drive, Sheets connectors; Sumit purchase emails; Tally→Sheets).
- nivelicoach@gmail.com: Niv's separate account for future English work. Do NOT use it for this workshop.
- Make account: niveli.coach@gmail.com. Org 9742945, team 3768003, eu1, Free plan (1,000 ops, 2 scenarios).
- Never ask for API keys or passwords in chat. Niv enters them himself in Make, Netlify secret is on the environment.

## Payment systems
- Sumit (Starter, ₪228/mo): the purchase email has only name, amount, product and card digits, with no email or phone. Webhook/triggers need the Growth upgrade (~₪1,000). Niv was advised not to pay. Invoices: "טיילור ובניו בע"מ".
- Grow: payment page https://pay.grow.link/NzkzMDM~8d6a3af99ae34cfc05d269fcebf68088-NDQwODEzMg
  - Field "קישור לעדכון מערכות מידע (שרת)" = notify URL → https://hook.eu1.make.com/jkh1lxh5jldmo2x85wsg1dg79w90fanj
  - Verified 5.12: Grow sends fullName, payerPhone, payerEmail, sum, productData[].name ("כרטיס יחיד - …"), transactionId, transactionToken.
  - Invoice entity on Grow = "הייי בע"מ" (different from Sumit's). Flagged to check with accountant.
  - Transaction description had a stray "?" at the end: "סדנת ״איך להיות מעושר״?".
- The live page linked to Sumit until sold out; never switched to Grow.
- OPEN: Niv must close both payment pages (sold out).

## Make
- Webhook 4240776 "Grow – רכישת כרטיס סדנה 25.12" (gateway-webhook).
- Scenario 9001823 "סדנה 25.12 – רכישה ב-Grow": webhook only, INACTIVE. 1 test payload sits in the queue.
- No connections yet besides Make AI. Planned: Gmail (nivisraeli20), Google Sheets (nivisraeli20), Rav Messer (rav-messer v3, module subscribeNewUser), optional Grow (approveTransaction).
- Planned flow (not built): Grow payment → approveTransaction → Gmail thank-you email from nivisraeli20 → Rav Messer list "סדנה איך להיות מעושר" → row in participants sheet with wa.me link → notify Niv.
- WhatsApp: one-tap wa.me links from Niv's personal phone only. No unofficial automation of his number (ban risk).

## Rav Messer (classic)
- List created by Niv: "סדנה איך להיות מעושר". API keys not yet entered in Make.
- Legal question for a lawyer (not advice): consent needed before marketing to buyers (spam law); opt-in checkbox on payment page?

## Drafts approved in principle (not sent anywhere yet)
Email subject: {שם}, נתראה ביום שישי 25.12
Email body:
היי {שם},
תודה שנרשמת לסדנה "איך להיות מעושר".
נרשמת כי משהו בך יודע שיש גרסה שלך שחיה על EASY MODE: שמשיגה את מה שהיא רוצה בלי לחץ, בלי מלחמה ובלי מרדף. בסדנה נתחיל לחבר אותך אליה.
📅 יום שישי, 25.12.26, בשעה 9:00 בבוקר
📍 מיי קמפוס, רחוב הלח"י 21, בני ברק
רכשת כרטיס זוגי? תעביר את המייל הזה למי שמגיע איתך.
אם עוד לא מילאת את השאלון הקצר, [הוא כאן]. הוא עוזר לי להתאים את הסדנה אליך.
שאלות? פשוט תענה למייל הזה.
מחכה לראות אותך,
ניב

WhatsApp thanks: היי {שם}, ניב כאן 🙂 ראיתי שנרשמת לסדנה "איך להיות מעושר", איזה כיף! שמרתי לך מקום. יום שישי 25.12 ב-9:00, מיי קמפוס בני ברק. אם יש שאלה, אני פה.
WhatsApp reminder (24.12): היי {שם}, מחר זה קורה! 9:00 במיי קמפוס, הלח"י 21 בני ברק. ניווט: {קישור Waze}. מחכה לראות אותך 🙏 ניב

## Existing sheets (nivisraeli20 Drive)
- Participants (made by Niv): "רשימת משתתפים - סדנת איך להיות מעושר" 1PqMMGlGOqc5oRcO47eTILAjJkthEQLCJwUyvS9fkq50 (not read by Russell yet).
- Waitlist (Tally → Sheets): 1ds0mGMO73R87qq4cnG4uA81WMMi4jQZKvTlUYoYpOCI. Phones stored as 9725…, time likely UTC. Delete the test row "בדיקה" before mailing.

## Open items
1. Close Sumit and Grow payment pages.
2. Reminders to buyers before 25.12 (Niv wanted private reminders, not a group) – not built.
3. Analytics (Umami labels in the page, no script) – postponed.
4. Domain – not bought.
5. Questions for accountant: which entity invoices (טיילור ובניו / הייי / טיילור אדס).
