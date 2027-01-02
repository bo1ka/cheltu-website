#!/usr/bin/env python3
"""Builds en/index.html from index.html.

Run from the repo root after changing the Romanian page:

    python3 scripts/build_en.py

Every Romanian string below must be found in index.html. If the Romanian
text changed, the script stops and names the string, so the English page
never silently keeps stale or untranslated copy.
"""
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "index.html"
OUT = ROOT / "en" / "index.html"

# (romanian, english, expected count). Count None = one or more.
PAIRS = [
    # ---------- head ----------
    ('<html lang="ro">', '<html lang="en">', 1),
    ('Cheltu: scanează bonuri, urmărește cheltuieli', 'Cheltu: scan receipts, track spending', 3),
    ('Fotografiezi bonul, iar Cheltu citește magazinul, produsele și totalul direct pe telefon. Fără cont.',
     'Photograph a receipt and Cheltu reads the store, items and total right on your phone. No account needed.', 2),
    ('<meta property="og:locale" content="ro_RO">',
     '<meta property="og:locale" content="en_US">\n    <meta property="og:locale:alternate" content="ro_RO">', 1),
    ('<meta property="og:url" content="https://cheltu.ro/">', '<meta property="og:url" content="https://cheltu.ro/en/">', 1),
    ('<link rel="canonical" href="https://cheltu.ro/">', '<link rel="canonical" href="https://cheltu.ro/en/">', 1),
    ('content="Fără cont. Fără email. Fără parolă. Scanezi bonurile direct pe telefon."',
     'content="No account. No email. No password. Scan receipts right on your phone."', 1),
    ('href="favicon.ico"', 'href="../favicon.ico"', 1),
    ('href="favicon-32x32.png"', 'href="../favicon-32x32.png"', 1),
    ('href="favicon-16x16.png"', 'href="../favicon-16x16.png"', 1),
    ('href="apple-touch-icon.png"', 'href="../apple-touch-icon.png"', 1),

    ('href="assets/fonts/fonts.css"', 'href="../assets/fonts/fonts.css"', 1),

    # ---------- nav ----------
    ('aria-label="Principal"', 'aria-label="Main"', 1),
    ('<a href="#features">Funcții</a>', '<a href="#features">Features</a>', 1),
    ('<a href="#retrospectiva">Retrospectiva</a>', '<a href="#retrospectiva">Month in review</a>', 1),
    ('<a href="#whats-new">Noutăți</a>', '<a href="#whats-new">What\'s new</a>', 1),
    ('<a href="#faq">Întrebări</a>', '<a href="#faq">FAQ</a>', 1),
    ('<a href="#support">Suport</a>', '<a href="#support">Support</a>', 1),
    ('<a class="lang" href="en/" hreflang="en" lang="en" aria-label="English version">EN</a>',
     '<a class="lang" href="../" hreflang="ro" lang="ro" aria-label="Versiunea în română">RO</a>', 1),
    ('ct=web-cheltu-ro&amp;mt=8">Descarcă</a>', 'ct=web-cheltu-ro-en&amp;mt=8">Download</a>', 1),

    # ---------- hero ----------
    ('aria-label="Ce poți face cu Cheltu"', 'aria-label="What you can do with Cheltu"', 1),
    ('>Cheltuieli</button>', '>Spending</button>', 1),
    ('>Decont</button>', '>Expense reports</button>', 1),
    ('Oprește schimbarea automată', 'Pause automatic rotation', 2),
    ('Pornește schimbarea automată', 'Start automatic rotation', 1),
    ('<h2>Ai bonuri de decontat?</h2>', '<h2>Need an expense report?</h2>', 1),
    ('Cu <strong class="brand">Cheltu Pro</strong> alegi suma deductibilă pentru fiecare bon. Exporți decontul în PDF sau CSV, gata de trimis la contabilitate.',
     'With <strong class="brand">Cheltu Pro</strong>, choose how much to claim for each receipt. Export your expense report as a PDF or CSV, ready to send to accounting.', 1),
    ('<h1>Știi exact pe ce se duc banii tăi?</h1>', '<h1>Do you know exactly where your money goes?</h1>', 1),
    ('Fotografiezi bonul, iar <strong class="brand">Cheltu</strong> scoate singur magazinul, produsele și totalul. Vezi cheltuielile pe categorii și ții bugetul lunii sub control, direct pe telefon.',
     'Take a photo of a receipt and <strong class="brand">Cheltu</strong> reads the store, the items and the total for you. See your spending by category and keep the month\'s budget under control, right on your phone.', 1),
    ('ct=web-cheltu-ro&amp;mt=8">\n                            <img src="assets/app-store-ro.svg" alt="Descarcă din App Store"',
     'ct=web-cheltu-ro-en&amp;mt=8">\n                            <img src="../assets/app-store-en.svg" alt="Download on the App Store"', 1),
    ('<span class="nocont">Fără cont</span>', '<span class="nocont">No account</span>', 1),
    ('<b>5,0</b> pe App Store', '<b>5.0</b> on the App Store', 1),
    ('<b class="count" data-count="6000">6.000+</b> bonuri scanate', '<b class="count" data-count="6000">6,000+</b> receipts scanned', 1),
    ('aria-label="Animație: Cheltu scanează un bon de la Five Coffee Roasters, îl salvează, arată bugetul și analizele pe săptămână, lună și an, apoi Retrospectiva lunii, suma deductibilă pe un bon de carburant și exportul pentru decont."',
     'aria-label="Animation: Cheltu scans a receipt from Five Coffee Roasters, saves it, shows the budget and the analytics by week, month and year, then the month in review, the deductible share of a fuel receipt and the export for expense reports."', 1),
    ('src="assets/hero-animation.html?v=5" title="Cheltu: scanezi, salvezi, analizezi, exporți"',
     'src="../assets/hero-animation-en.html?v=3" title="Cheltu: scan, save, analyze, export"', 1),

    # ---------- features ----------
    ('<h2>După scanare, restul vine de la sine.</h2>', '<h2>After the scan, the rest takes care of itself.</h2>', 1),
    ('Nu scrii nimic de mână. Fiecare bon ajunge singur în listă, în buget și în grafice.',
     'You type nothing by hand. Every receipt lands in your list, your budget and your charts on its own.', 1),
    ('src="assets/screen-acasa-v2.webp" alt="Ecranul Acasă din Cheltu, cu bugetul lunar, raportul săptămânal și bonurile de azi"',
     'src="../assets/screen-home-en.webp" alt="The Cheltu Home screen, with the monthly budget, the weekly report and today\'s receipts"', 1),
    ('<h3>Toate bonurile, la un loc</h3>', '<h3>All your receipts in one place</h3>', 1),
    ('Fiecare bon are magazin, dată, produse și total. Bugetul lunii și raportul săptămânal se actualizează singure.',
     'Every receipt has its store, date, items and total. The monthly budget and the weekly report update on their own.', 1),
    ('src="assets/screen-analize-v2.webp" alt="Ecranul Analize din Cheltu, cu totalul lunii, graficul pe săptămâni și categoriile"',
     'src="../assets/screen-analytics-en.webp" alt="The Cheltu Analytics screen, with the month\'s total, the weekly chart and the categories"', 1),
    ('<h3>Vezi pe ce se duc banii</h3>', '<h3>See where the money goes</h3>', 1),
    ('Grafice pe săptămână, lună și an, împărțite pe categorii și comparate cu perioada dinainte.',
     'Charts by week, month and year, split by category and compared with the period before.', 1),
    ('src="assets/screen-export-v2.webp" alt="Ecranul de export din Cheltu, cu intervalul de date și rezumatul bonurilor de exportat"',
     'src="../assets/screen-export-en.webp" alt="The Cheltu export screen, with the date range and a summary of the receipts to export"', 1),
    ('<h3>Gata de decont <span class="tag">Pro</span></h3>', '<h3>Ready to export <span class="tag">Pro</span></h3>', 1),
    ('Exporți bonurile în CSV sau PDF, cu CIF și TVA pe fiecare cotă: câte unul, pe un interval sau pe toate odată.',
     'Export receipts as CSV or PDF, with the seller\'s tax ID and VAT per rate: one at a time, for a date range, or all at once.', 1),
    ('<h3>Buget lunar cu alerte</h3>', '<h3>Monthly budget with alerts</h3>', 1),
    ('Setezi un buget în lei și primești o alertă la 80%, 90% și 100% din el. Poți corecta și bugetele din lunile trecute.',
     'Set a monthly budget and get an alert at 80%, 90% and 100% of it. You can also correct the budgets of past months.', 1),
    ('<h3>TVA pe bon</h3>', '<h3>VAT on every receipt</h3>', 1),
    ('Cheltu citește TVA-ul de pe bonurile din România, pe fiecare cotă, și îl păstrează în exportul PDF și CSV.',
     'Cheltu reads the VAT on Romanian receipts, for each rate, and keeps it in the PDF and CSV export.', 1),
    ('<h3>Prețurile produselor tale <span class="tag">Pro</span></h3>', '<h3>Prices of the things you buy <span class="tag">Pro</span></h3>', 1),
    ('Vezi cum se schimbă în timp prețul produselor pe care le cumperi des.',
     'See how the price of the products you buy often changes over time.', 1),
    ('<h3>Notificări locale</h3>', '<h3>Local notifications</h3>', 1),
    ('Memento de scanare, alertă la cheltuieli neobișnuite și memento de export la final de lună. Totul se întâmplă pe telefon.',
     'A reminder to scan, an alert for unusual spending and an export reminder at month end. It all happens on your phone.', 1),
    ('<h3>Lei, euro și trei limbi</h3>', '<h3>Lei, euro and three languages</h3>', 1),
    ('Aplicația e în română, engleză și italiană. Moneda e recunoscută automat, iar bonurile din Italia sunt citite la fel.',
     'The app is in Romanian, English and Italian. The currency is detected automatically, and receipts from Italy are read the same way.', 1),
    ('<h3>Scanare în rafală</h3>', '<h3>Burst scanning</h3>', 1),
    ('Cheltu face mai multe cadre ale aceluiași bon și păstrează textul citit cel mai bine.',
     'Cheltu takes several frames of the same receipt and keeps the text it read best.', 1),
    ('<h3>Widget pe ecranul principal</h3>', '<h3>Home Screen widget</h3>', 1),
    ('Bugetul lunii, la vedere, fără să deschizi aplicația.', 'The month\'s budget at a glance, without opening the app.', 1),
    ('<h3>Backup cu Cheltu Pro</h3>', '<h3>Backups with Cheltu Pro</h3>', 1),
    ('Creezi manual o copie de rezervă pe iPhone sau în iCloud. Alegi dacă incluzi imaginile bonurilor.',
     'Create a backup manually on your iPhone or in iCloud. You choose whether to include receipt images.', 1),

    # ---------- month in review ----------
    ('<h2>La final de lună, primești povestea ei.</h2>', '<h2>At the end of the month, you get its story.</h2>', 1),
    ('Retrospectiva lunii îți arată în câteva ecrane cât ai cheltuit, unde ai fost cel mai des și ce ai cumpărat cel mai mult. E gratuită și se calculează pe telefonul tău, din bonurile scanate.',
     'Month in review shows you in a few screens how much you spent, where you went most often and what you bought most. It\'s free and it\'s worked out on your phone, from the receipts you scanned.', 1),
    ('aria-label="Patru ecrane din Retrospectiva lunii, cu date demonstrative: total cheltuit, vizite față de bani, ritualul tău și cel mai cumpărat produs."',
     'aria-label="Four screens from Month in review, with demo data: total spent, visits versus money, your ritual and the most bought product."', 1),
    ('<span>Octombrie</span>', '<span>October</span>', 4),
    ('<p class="kicker">TOTAL CHELTUIT</p>', '<p class="kicker">TOTAL SPENT</p>', 1),
    ('<p class="big">3.240,50 RON</p>', '<p class="big">3,240.50 RON</p>', 1),
    ('Cu 8% mai puțin decât luna trecută', '8% less than last month', 1),
    ('<p class="kicker">VIZITE VS BANI</p>', '<p class="kicker">VISITS VS MONEY</p>', 1),
    ('<p class="sub">9 vizite</p>', '<p class="sub">9 visits</p>', 1),
    ('<p class="mid">dar banii s-au dus la</p>', '<p class="mid">but the money went to</p>', 1),
    ('<p class="sub">1.120,00 RON</p>', '<p class="sub">1,120.00 RON</p>', 1),
    ('<p class="kicker">RITUALUL TĂU</p>', '<p class="kicker">YOUR RITUAL</p>', 1),
    ('<p class="sub">8 vizite, cam la 4 zile</p>', '<p class="sub">8 visits, about every 4 days</p>', 1),
    ('<p class="kicker">CEL MAI CUMPĂRAT</p>', '<p class="kicker">MOST BOUGHT</p>', 1),
    ('<p class="big">Lapte 3,5% 1L</p>', '<p class="big">Milk 3.5% 1L</p>', 1),
    ('<p class="sub">de 9 ori luna asta</p>', '<p class="sub">9 times this month</p>', 1),
    ('<b>Nu aștepți o lună întreagă.</b> După primele 5 bonuri vezi „Prima săptămână în cifre”: cât ai cheltuit și pe ce. Retrospectiva apare apoi pentru fiecare lună cu cel puțin 5 bonuri.',
     '<b>You don\'t wait a whole month.</b> After your first 5 receipts you see "Your first week in numbers": how much you spent and on what. Month in review then appears for every month with at least 5 receipts.', 1),

    # ---------- no account ----------
    ('<span>Fără cont.</span><span>Fără email.</span><span>Fără parolă.</span>',
     '<span>No account.</span><span>No email.</span><span>No password.</span>', 1),
    ('Cheltu citește bonurile direct pe telefon, chiar și fără internet. Tu alegi dacă faci un backup, exporți date sau ne trimiți un bon pentru verificare.',
     'Cheltu reads receipts on your phone, even offline. You choose whether to back them up, export your data or send us a receipt for review.', 1),
    ('Gata în 2 secunde, fără înregistrare</li>', 'Ready in 2 seconds, no sign-up</li>', 1),
    ('Bonuri salvate pe telefon</li>', 'Receipts saved on your phone</li>', 1),
    ('Analize de cheltuieli calculate local</li>', 'Spending insights calculated on your device</li>', 1),
    ('Backup doar dacă vrei tu</li>', 'Backup only if you want it</li>', 1),

    # ---------- pricing ----------
    ('<h2>Începe gratuit. Treci la Pro când ai nevoie.</h2>', '<h2>Start free. Go Pro when you need it.</h2>', 1),
    ('Scanarea rămâne nelimitată și gratuită. Cu Pro ai acces la istoricul complet, poți crea copii de rezervă pe iPhone sau în iCloud și poți exporta bonuri.',
     'Scanning stays unlimited and free. Pro adds full history, backups on iPhone or in iCloud, and receipt exports.', 1),
    ('<h3>Gratuit</h3>', '<h3>Free</h3>', 1),
    ('<p class="for">Pentru totdeauna</p>', '<p class="for">Forever</p>', 1),
    ('<li>Scanări nelimitate de bonuri</li>', '<li>Unlimited receipt scans</li>', 1),
    ('<li>Buget lunar și urmărirea cheltuielilor</li>', '<li>Monthly budget and spending tracking</li>', 1),
    ('<li>Grafice săptămânale de cheltuieli</li>', '<li>Weekly spending charts</li>', 1),
    ('<li>Retrospectiva lunii și „Prima săptămână în cifre”</li>', '<li>Month in review and "Your first week in numbers"</li>', 1),
    ('<li>Ultimele 4 săptămâni de analize, mereu la vedere</li>', '<li>The last 4 weeks of analytics, always visible</li>', 1),
    ('<li>Scanare fără internet</li>', '<li>Offline scanning</li>', 1),
    ('<li>Fără cont. Bonuri salvate local</li>', '<li>No account. Receipts saved locally</li>', 1),
    ('<li class="no">Istoric nelimitat de analize</li>', '<li class="no">Unlimited analytics history</li>', 1),
    ('<li class="no">Tendințe lunare și anuale</li>', '<li class="no">Monthly and yearly trends</li>', 1),
    ('<li class="no">Evoluția prețurilor la produse</li>', '<li class="no">Product price history</li>', 1),
    ('<li class="no">Backup pe iPhone sau în iCloud</li>', '<li class="no">Backups on iPhone or in iCloud</li>', 1),
    ('<li class="no">Export de bonuri</li>', '<li class="no">Receipt export</li>', 1),
    ('<span>TOTAL</span><span>0,00 RON</span>', '<span>TOTAL</span><span>0.00 RON</span>', 1),
    ('<p class="for">Pentru cine ține evidența lună de lună</p>', '<p class="for">For those who keep track month after month</p>', 1),
    ('<li>Tot ce e în versiunea gratuită</li>', '<li>Everything in the free version</li>', 1),
    ('<li>Istoric nelimitat de analize</li>', '<li>Unlimited analytics history</li>', 1),
    ('<li>Tendințe lunare și anuale</li>', '<li>Monthly and yearly trends</li>', 1),
    ('<li>Evoluția prețurilor la produsele tale</li>', '<li>Price history for the products you buy</li>', 1),
    ('<li>Backup pe iPhone sau în iCloud</li>', '<li>Backups on iPhone or in iCloud</li>', 1),
    ('<li>Export de bonuri: individual, pe un interval de timp sau pe toate odată</li>',
     '<li>Receipt export: one at a time, for a date range, or all at once</li>', 1),
    ('<span>TOTAL</span><span>9,99 RON / lună</span>', '<span>TOTAL</span><span>9.99 RON / month</span>', 1),
    ('<p class="alt">sau 59,99 RON / an</p>', '<p class="alt">or 59.99 RON / year</p>', 1),
    ('<p class="trial">Poți primi o perioadă de probă gratuită dacă ești eligibil.</p>',
     '<p class="trial">A free trial may be available if you’re eligible.</p>', 1),
    ('<p class="billing">Prețuri pentru România. Verifică prețul, perioada de facturare și eventualele oferte în App Store înainte de cumpărare.</p>',
     '<p class="billing">Prices shown for Romania. The App Store shows your price, billing period and any offer before purchase.</p>', 1),
    ('<p class="billing">După probă, plătești prețul planului ales. Abonamentul se reînnoiește automat. Ca să eviți plata, anulează din Configurări → numele tău → Abonamente cu cel puțin 24 de ore înainte de sfârșitul perioadei de probă sau de facturare.</p>',
     '<p class="billing">After any trial, you pay the plan price. Your subscription renews automatically. To avoid a charge, cancel in Settings → your name → Subscriptions at least 24 hours before the trial or billing period ends.</p>', 1),

    # ---------- what's new ----------
    ('<h2>Noutăți</h2>', '<h2>What\'s new</h2>', 2),
    ('<p>Ultima versiune din App Store.</p>', '<p>The latest version on the App Store.</p>', 1),
    ('<p>Ultimele actualizări și îmbunătățiri aduse aplicației.</p>', '<p>The latest updates and improvements to the app.</p>', 1),
    ('<span class="update-date">Octombrie 2026</span>', '<span class="update-date">October 2026</span>', 1),
    ('<li>Prima săptămână în cifre: după 5 bonuri vezi cât ai cheltuit și pe ce.</li>',
     '<li>Your first week in numbers: after 5 receipts you see how much you spent and on what.</li>', 1),
    ('<li>Abonamentul anual apare acum primul și costă mai puțin decât 12 plăți lunare.</li>',
     '<li>The yearly plan is now listed first and costs less than 12 monthly payments.</li>', 1),
    ('<span class="update-date">Iunie 2026</span>', '<span class="update-date">June 2026</span>', 1),
    ('<li>Detectare automată a monedei și setarea unei monede implicite</li>', '<li>Automatic currency detection and a default currency setting</li>', 1),
    ('<li>Suport pentru bonuri internaționale (extragere produse și total)</li>', '<li>Support for international receipts (items and total)</li>', 1),
    ('<li>Bară de navigare reproiectată, cu buton dedicat de scanare</li>', '<li>Redesigned tab bar with a dedicated scan button</li>', 1),
    ('<li>Buton rapid „+” pentru adăugarea bonurilor din lista de bonuri</li>', '<li>A quick "+" button for adding receipts from the receipts list</li>', 1),
    ('<li>Editare directă pe ecranul bonului scanat</li>', '<li>Edit directly on the scanned receipt screen</li>', 1),
    ('<li>Zoom îmbunătățit pe imaginea bonului</li>', '<li>Better zoom on the receipt image</li>', 1),
    ('<li>Recunoaștere mai precisă a produselor și stabilitate îmbunătățită</li>', '<li>More accurate item recognition and improved stability</li>', 1),
    ('<span class="update-date">Aprilie 2026</span>', '<span class="update-date">April 2026</span>', 1),
    ('<li>Istoric buget lunar cu editare retroactivă</li>', '<li>Monthly budget history, with edits to past months</li>', 1),
    ('<li>Actualizare automată a categoriei după scanare</li>', '<li>Automatic category update after scanning</li>', 1),
    ('<li>Notificări locale (reminder-e pentru scanare și buget)</li>', '<li>Local notifications (scan and budget reminders)</li>', 1),
    ('<li>Export bonuri pe interval de date</li>', '<li>Receipt export for a date range</li>', 1),
    ('<li>Scanare în rafală (burst) pentru o precizie mai bună în extragerea textului</li>', '<li>Burst scanning for more accurate text reading</li>', 1),
    ('<span class="update-date">Martie 2026</span>', '<span class="update-date">March 2026</span>', 1),
    ('<li>Lansare oficială Cheltu</li>', '<li>Official launch of Cheltu</li>', 1),
    ('<li>Scanare bonuri cu recunoaștere automată a comerciantului, produselor și totalului</li>',
     '<li>Receipt scanning with automatic recognition of the merchant, items and total</li>', 1),
    ('<li>Analize săptămânale, lunare și anuale</li>', '<li>Weekly, monthly and yearly analytics</li>', 1),
    ('<li>Buget lunar cu urmărire în timp real</li>', '<li>Monthly budget tracked in real time</li>', 1),
    ('<li>Widget pe ecranul principal</li>', '<li>Home Screen widget</li>', 1),
    ('<li>Export și backup pe iPhone sau în iCloud (Pro)</li>', '<li>Exports and backups on iPhone or in iCloud (Pro)</li>', 1),

    # ---------- faq ----------
    ('<h2>Întrebări frecvente</h2>', '<h2>Frequently asked questions</h2>', 1),
    ('<summary>Am nevoie de un cont?</summary>', '<summary>Do I need an account?</summary>', 1),
    ('<p>Nu. Cheltu funcționează fără cont, fără email și fără parolă. Instalezi și începi imediat.</p>',
     '<p>No. Cheltu works with no account, no email and no password. Install it and start right away.</p>', 1),
    ('<summary>Unde sunt stocate datele mele?</summary>', '<summary>Where is my data stored?</summary>', 1),
    ('<p>Cheltu salvează gratuit bonurile pe iPhone. Cu Cheltu Pro, poți crea manual o copie de rezervă pe iPhone sau în iCloud. <a href="#privacy">Politica de confidențialitate</a> explică ce date de utilizare și diagnostic trimite aplicația.</p>',
     '<p>Cheltu saves receipts on your iPhone for free. With Cheltu Pro, you can manually create a backup on your iPhone or in iCloud. Our <a href="#privacy">privacy policy</a> explains what usage and diagnostic data the app sends.</p>', 1),
    ('<summary>Ce se întâmplă dacă șterg aplicația?</summary>', '<summary>What happens if I delete the app?</summary>', 1),
    ('<p>Dacă ștergi aplicația, pierzi datele salvate doar în Cheltu. Înainte de ștergere, salvează o copie de rezervă în afara aplicației.</p>',
     '<p>If you delete the app, you lose data stored only in Cheltu. Save a backup outside the app before deleting it.</p>', 1),
    ('<summary>Ce primesc cu Cheltu Pro?</summary>', '<summary>What do I get with Cheltu Pro?</summary>', 1),
    ('<p>Cheltu Pro include analize extinse (lunare și anuale), backup pe iPhone sau în iCloud și export de date. Analizele săptămânale și bugetul lunar sunt gratuite.</p>',
     '<p>Cheltu Pro includes extended analytics (monthly and yearly), backups on iPhone or in iCloud, and data export. Weekly analytics and the monthly budget are free.</p>', 1),
    ('<summary>Funcționează fără internet?</summary>', '<summary>Does it work without internet?</summary>', 1),
    ('<p>Da. Poți scana bonuri, urmări bugetul și analiza cheltuielile fără internet. Ai nevoie de conexiune pentru funcții precum căutarea după codul de bare, backupul în iCloud și gestionarea abonamentului.</p>',
     '<p>Yes. You can scan receipts, track your budget and review spending offline. Features such as barcode lookups, iCloud backup and subscription management need an internet connection.</p>', 1),
    ('<summary>Cum îmi recuperez datele?</summary>', '<summary>How do I get my data back?</summary>', 1),
    ('<p>Cu Cheltu Pro, poți crea manual o copie de rezervă pe iPhone sau în iCloud. După reinstalare, poți restaura datele incluse în copia pe care ai păstrat-o.</p>',
     '<p>With Cheltu Pro, you can manually create a backup on your iPhone or in iCloud. After reinstalling, you can restore the data included in the backup you kept.</p>', 1),
    ('<summary>Pot exporta bonurile scanate?</summary>', '<summary>Can I export my scanned receipts?</summary>', 1),
    ('<p>Da. Cu Cheltu Pro, poți exporta bonurile scanate în format CSV sau PDF. Exportul se poate face din Setări → Export Date pentru toate bonurile, sau direct de pe un bon deschis. Fișierele pot fi partajate prin AirDrop, Messages, WhatsApp, Notes, email, sau le poți copia, printa și salva în Fișiere.</p>',
     '<p>Yes. With Cheltu Pro you can export scanned receipts as CSV or PDF, from Settings → Export Data for all receipts, or straight from an open receipt. You can share the files through AirDrop, Messages, WhatsApp, Notes or email, or copy, print and save them to Files.</p>', 1),

    # ---------- support ----------
    ('<h2>Suport</h2>', '<h2>Support</h2>', 1),
    ('<p>Ai o întrebare sau o sugestie? Scrie-ne.</p>', '<p>Have a question or a suggestion? Write to us.</p>', 1),
    ('<p>Răspundem de obicei în 24-48 de ore.</p>', '<p>We usually reply within 24 to 48 hours.</p>', 1),

    # ---------- legal + footer ----------
    # Match the default policy language to the page even before JavaScript runs.
    ('lang="ro">\n            <h2>', 'lang="ro" hidden>\n            <h2>', 2),
    ('lang="en" hidden>\n            <h2>', 'lang="en">\n            <h2>', 2),
    ('class="terms-lang-content" lang="ro">', 'class="terms-lang-content" lang="ro" hidden>', 2),
    ('class="terms-lang-content" lang="en" hidden>', 'class="terms-lang-content" lang="en">', 2),
    ('class="terms-lang-btn active" data-lang="ro" aria-pressed="true"',
     'class="terms-lang-btn" data-lang="ro" aria-pressed="false"', 2),
    ('class="terms-lang-btn" data-lang="en" aria-pressed="false"',
     'class="terms-lang-btn active" data-lang="en" aria-pressed="true"', 2),
    ('<p>&copy; 2026 Cheltu. Toate drepturile rezervate.</p>', '<p>&copy; 2026 Cheltu. All rights reserved.</p>', 1),
    ('                <a href="aplicatie-cheltuieli/">Evidența cheltuielilor</a>\n', '', 1),
    ('aria-label="Subsol"', 'aria-label="Footer"', 1),
    ('<a href="#privacy">Confidențialitate</a>', '<a href="#privacy">Privacy</a>', 1),
    ('<a href="#terms">Termeni</a>', '<a href="#terms">Terms</a>', 1),

    # ---------- scripts ----------
    ("var fmt = function(n) { return String(n).replace(/\\B(?=(\\d{3})+(?!\\d))/g, '.'); };",
     "var fmt = function(n) { return String(n).replace(/\\B(?=(\\d{3})+(?!\\d))/g, ','); };", 1),
    ('country=ro&lang=ro_ro', 'country=ro&lang=en_us', 1),
    ('.toLocaleDateString("ro-RO", { month: "long", year: "numeric" });', '.toLocaleDateString("en-US", { month: "long", year: "numeric" });', 1),
]

# The hero animation, in the app's own English wording. The paper receipt,
# the merchant names and the number formats stay as they are in Romania.
HERO_SRC = ROOT / "assets" / "hero-animation.html"
HERO_OUT = ROOT / "assets" / "hero-animation-en.html"
HERO_PAIRS = [
    ('lang="ro"', 'lang="en"', 1),
    ('<title>Cheltu: scanezi, salvezi, analizezi, exporți</title>', '<title>Cheltu: scan, save, analyze, export</title>', 1),
    ('Noiembrie', 'November', None),
    ('>CATEGORIA LUNII<', '>CATEGORY OF THE MONTH<', 1),
    ('>Cumpărături<', '>Groceries<', 1),
    ('48% din tot ce ai cheltuit', '48% of everything you spent', 1),
    ('>RITUALUL TĂU<', '>YOUR RITUAL<', 1),
    ('7 vizite, cam la 4 zile', '7 visits, about every 4 days', 1),
    ('>Export date<', '>Export Data<', 1),
    ('>Interval de date<', '>Date Range<', 1),
    ('<span>De la</span>', '<span>From</span>', 1),
    ('>1 nov. 2026<', '>Nov 1, 2026<', 1),
    ('<span>Până la</span>', '<span>To</span>', 1),
    ('>30 nov. 2026<', '>Nov 30, 2026<', 1),
    ('>Monedă</div>', '>Currency</div>', 1),
    ('<span>Monedă</span>', '<span>Currency</span>', 1),
    ('>Toate monedele ', '>All Currencies ', 1),
    ('Sumele nu sunt niciodată convertite dintr-o monedă în alta.', 'Amounts are never converted between currencies.', 1),
    ('>Rezumat export<', '>Export Summary<', 1),
    ('>Bonuri în interval<', '>Receipts in Range<', 1),
    ('Exportă 42 de bonuri', 'Export 42 Receipts', 2),
    ('Exportă bonurile ca CSV (foaie de calcul) sau PDF (cu imagini)', 'Export your receipts as CSV (spreadsheet) or PDF (with images)', 1),
    ('>TOTAL CHELTUIT<', '>TOTAL SPENT<', 1),
    ('Cu 12% mai puțin decât luna trecută', '12% less than last month', 1),
    ('<div class="nav">Analize</div>', '<div class="nav">Analytics</div>', 1),
    ('<span>Săptămână</span><span>Lună</span><span>An</span>', '<span>Week</span><span>Month</span><span>Year</span>', 1),
    ('<span>Buget lunar</span>', '<span>Monthly Budget</span>', 1),
    ('>Raport săptămânal<', '>Weekly Report<', 1),
    ('>Bonuri</span>', '>Receipts</span>', 1),
    ('>Medie</span>', '>Average</span>', 1),
    ('>Magazin favorit</span>', '>Top Store</span>', 1),
    ('<span>Bonurile de azi</span>', "<span>Today's Receipts</span>", 1),
    ('>29 nov. 2026<', '>Nov 29, 2026<', 2),
    ('<div class="nav">Rezultate scanare</div>', '<div class="nav">Scan Results</div>', 1),
    ('<b>Comerciant:</b>', '<b>Merchant:</b>', 2),
    ('<b>Data:</b>', '<b>Date:</b>', 2),
    ('<b>Ora:</b>', '<b>Time:</b>', 2),
    ('<b>CIF:</b>', '<b>Tax ID:</b>', 2),
    ('<b>Categorie:</b>', '<b>Category:</b>', 2),
    ('>Restaurante</span>', '>Dining</span>', 1),
    ('<b>Monedă:</b>', '<b>Currency:</b>', 2),
    ('<b>TVA</b>', '<b>VAT</b>', 2),
    ('<b>Articole:</b>', '<b>Items:</b>', 2),
    ('>2 articol(e)<', '>2 item(s)<', 1),
    ('>Notițe</b>', '>Notes</b>', 2),
    ('>Nici o notița încă<', '>No notes yet<', 2),
    ('>Total deductibil (RON)<', '>Deductible total (RON)<', 1),
    ('>Detalii bon<', '>Receipt Details<', 1),
    ('>1 dec. 2026<', '>Dec 1, 2026<', 1),
    ('>Transport</span>', '>Transportation</span>', 1),
    ('>Deductibil</b>', '>Deductible</b>', 1),
    ('>Integral · ', '>Full · ', 1),
    ('>Integral<', '>Full<', 1),
    ('>Altă valoare<', '>Other value<', 1),
    ('>Sumă deductibilă<', '>Deductible amount<', 1),
    ('>1 articol(e)<', '>1 item(s)<', 1),
    ('>Gata</div>', '>Done</div>', 1),
    ("full:'Integral',edit:'Editează bonul',save:'Salvează bonul',saved:'Salvat'",
     "full:'Full',edit:'Edit Receipt',save:'Save receipt',saved:'Saved'", 1),
    ('<em>7</em> Deductibil pe bon', '<em>7</em> Deduct a share', 1),
    ('>Poziționează bonul în cadru<', '>Position receipt in frame<', 1),
    ('>Se citește bonul…<', '>Reading receipt…<', 1),
    ('<p>Scanează. Salvează. Simplu.</p>', '<p>Scan. Save. Simple.</p>', 1),
    ("[['home','Acasă'],['list','Bonuri'],['cam','Scanare'],['chart','Analize'],['gear','Setări']]",
     "[['home','Home'],['list','Receipts'],['cam','Scan'],['chart','Analytics'],['gear','Settings']]", 1),
    ("'#5cc463','Bonuri',b)", "'#5cc463','Receipts',b)", 1),
    ("'Medie',c+' RON'", "'Average',c+' RON'", 1),
    ("'Magazin favorit','Kaufland'", "'Top Store','Kaufland'", 1),
    ("'Cumpărături']", "'Groceries']", 1),
    ("'Restaurante']", "'Dining']", 1),
    ("'Transport']", "'Transportation']", 1),
    ("'Altele']", "'Other']", 1),
    ('>Categorii</b>', '>Categories</b>', 1),
    ('>Cheltuieli</b>', '>Spending</b>', 2),
    ("listCard('Magazin favorit',", "listCard('Top Store',", 1),
    ("listCard('Produse favorite','Cele mai des cumpărate · '", "listCard('Top Products','Bought most often · '", 1),
    ("['S1','S2','S3','S4','S5']", "['W1','W2','W3','W4','W5']", 1),
    ("['ian.','feb.','mar.','apr.','mai','iun.','iul.','aug.','sept.','oct.','nov.','dec.']",
     "['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec']", 1),
    ("['lun.',", "['Mon',", 1),
    ("['mar.','LIDL", "['Tue','LIDL", 1),
    ("['mie.',", "['Wed',", 1),
    ("['joi',", "['Thu',", 1),
    ("['vin.',", "['Fri',", 1),
    ("['sâm.',", "['Sat',", 1),
    ("['dum.',", "['Sun',", 1),
    ('<em>1</em> Scanezi bonul', '<em>1</em> Scan a receipt', 1),
    ('<em>2</em> Citit pe telefon', '<em>2</em> Read on device', 1),
    ('<em>3</em> Salvezi', '<em>3</em> Save', 1),
    ('<em>4</em> Buget la zi', '<em>4</em> Budget on track', 1),
    ('<em>5</em> Vezi analizele', '<em>5</em> See analytics', 1),
    ('<em>6</em> Retrospectiva lunii', '<em>6</em> Month in review', 1),
    ('<em>8</em> Gata de decont', '<em>8</em> Ready to export', 1),
    ("' RON rămas'", "' RON remaining'", 1),
    (" Bon salvat':'Salvează bonul'", " Receipt saved':'Save Receipt'", 1),
    ("'Se pregătește exportul…'", "'Preparing export…'", 1),
]


def translate(html, pairs, name):
    problems = []
    for ro, en, count in pairs:
        found = html.count(ro)
        if found == 0 or (count is not None and found != count):
            problems.append(f"expected {count}, found {found}: {ro[:90]!r}")
            continue
        html = html.replace(ro, en)
    if problems:
        print(f"build_en: {name} changed. Update the pairs in scripts/build_en.py:\n")
        print("\n".join("  - " + p for p in problems))
        sys.exit(1)
    return html


def build_hero():
    html = translate(HERO_SRC.read_text(encoding="utf-8"), HERO_PAIRS, "the Romanian hero animation")
    left = sorted({m.group(0) for m in re.finditer(r"[^<>'\"\n]{0,24}[ăâîșțĂÂÎȘȚ][^<>'\"\n]{0,24}", html)})
    if left:
        print("build_en: untranslated Romanian text left in the English hero animation:\n")
        print("\n".join("  - " + x.strip() for x in left))
        sys.exit(1)
    HERO_OUT.write_text(html, encoding="utf-8")
    print(f"build_en: wrote {HERO_OUT.relative_to(ROOT)} ({len(html):,} bytes)")


# Romanian letters that must not survive outside the legal sections
# (which keep their own RO / EN / IT versions) and the language switch.
RO_CHARS = re.compile(r"[ăâîșțĂÂÎȘȚ]")


def main():
    build_hero()
    html = translate(SRC.read_text(encoding="utf-8"), PAIRS, "the Romanian page")

    start = html.index('<div class="legal">')
    end = html.index("<footer>")
    outside = html[:start] + html[end:]
    leftovers = []
    for n, line in enumerate(outside.split("\n"), 1):
        stripped = line.strip()
        if RO_CHARS.search(line) and 'class="lang"' not in line and not stripped.startswith(("<!--", "//", "/*", "*")):
            leftovers.append(f"  - {stripped[:110]}")
    if leftovers:
        print("build_en: untranslated Romanian text left in the English page:\n")
        print("\n".join(leftovers))
        sys.exit(1)

    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(html, encoding="utf-8")
    print(f"build_en: wrote {OUT.relative_to(ROOT)} ({len(html):,} bytes)")


if __name__ == "__main__":
    main()
