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
    ('Fotografiezi bonul, iar Cheltu scoate singur magazinul, produsele și totalul. Fără cont. Bonurile rămân pe telefonul tău.',
     'Take a photo of a receipt and Cheltu reads the store, the items and the total for you. No account. Your receipts stay on your phone.', 2),
    ('<meta property="og:locale" content="ro_RO">',
     '<meta property="og:locale" content="en_US">\n    <meta property="og:locale:alternate" content="ro_RO">', 1),
    ('<meta property="og:url" content="https://cheltu.ro/">', '<meta property="og:url" content="https://cheltu.ro/en/">', 1),
    ('<link rel="canonical" href="https://cheltu.ro/">', '<link rel="canonical" href="https://cheltu.ro/en/">', 1),
    ('content="Fără cont. Fără email. Fără parolă. Bonurile rămân pe telefonul tău."',
     'content="No account. No email. No password. Your receipts stay on your phone."', 1),
    ('href="favicon.ico"', 'href="../favicon.ico"', 1),
    ('href="favicon-32x32.png"', 'href="../favicon-32x32.png"', 1),
    ('href="favicon-16x16.png"', 'href="../favicon-16x16.png"', 1),
    ('href="apple-touch-icon.png"', 'href="../apple-touch-icon.png"', 1),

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
    ('<h1>Știi exact pe ce se duc banii tăi?</h1>', '<h1>Do you know exactly where your money goes?</h1>', 1),
    ('Fotografiezi bonul, iar <strong class="brand">Cheltu</strong> scoate singur magazinul, produsele și totalul. Vezi cheltuielile pe categorii și ții bugetul lunii sub control, direct pe telefon.',
     'Take a photo of a receipt and <strong class="brand">Cheltu</strong> reads the store, the items and the total for you. See your spending by category and keep the month\'s budget under control, right on your phone.', 1),
    ('ct=web-cheltu-ro&amp;mt=8">\n                            <img src="https://toolbox.marketingtools.apple.com/api/v2/badges/download-on-the-app-store/black/ro-ro" alt="Descarcă din App Store"',
     'ct=web-cheltu-ro-en&amp;mt=8">\n                            <img src="https://toolbox.marketingtools.apple.com/api/v2/badges/download-on-the-app-store/black/en-us" alt="Download on the App Store"', 1),
    ('<span class="nocont">Fără cont</span>', '<span class="nocont">No account</span>', 1),
    ('<b>5,0</b> pe App Store', '<b>5.0</b> on the App Store', 1),
    ('<b class="count" data-count="6000">6.000+</b> bonuri scanate', '<b class="count" data-count="6000">6,000+</b> receipts scanned', 1),
    ('aria-label="Animație: Cheltu scanează un bon de la Five Coffee Roasters, îl salvează, arată bugetul și analizele pe săptămână, lună și an, apoi Retrospectiva lunii și exportul pentru decont."',
     'aria-label="Animation: Cheltu scans a receipt from Five Coffee Roasters, saves it, shows the budget and the analytics by week, month and year, then the month in review and the export for expense reports."', 1),
    ('src="assets/hero-animation.html?v=3" title="Cheltu: scanezi, salvezi, analizezi, exporți"',
     'src="../assets/hero-animation-en.html?v=1" title="Cheltu: scan, save, analyze, export"', 1),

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
    ('<h3>Backup local</h3>', '<h3>Local backup</h3>', 1),
    ('Îți salvezi datele într-un fișier pe telefon, gratuit. Backup în iCloud ai cu Cheltu Pro.',
     'Save your data to a file on your phone, for free. iCloud backup comes with Cheltu Pro.', 1),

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
    ('Cheltu citește bonurile direct pe telefon și funcționează fără internet. Bonurile tale rămân la tine: nu le vedem, nu le vindem, nu le trimitem nicăieri.',
     'Cheltu reads receipts right on your phone and works without internet. Your receipts stay with you: we don\'t see them, we don\'t sell them, we don\'t send them anywhere.', 1),
    ('Gata în 2 secunde, fără înregistrare</li>', 'Ready in 2 seconds, no sign-up</li>', 1),
    ('Datele rămân pe telefonul tău</li>', 'Your data stays on your phone</li>', 1),
    ('Nimeni nu vede cheltuielile tale</li>', 'Nobody sees your spending</li>', 1),
    ('Backup doar dacă vrei tu</li>', 'Backup only if you want it</li>', 1),

    # ---------- pricing ----------
    ('<h2>Începe gratuit. Treci la Pro când ai nevoie.</h2>', '<h2>Start free. Go Pro when you need it.</h2>', 1),
    ('Scanarea rămâne nelimitată și gratuită. Pro adaugă istoricul complet, backup în iCloud și exportul, cu 7 zile de probă gratuită.',
     'Scanning stays unlimited and free. Pro adds the full history, iCloud backup and export, with a 7-day free trial.', 1),
    ('<h3>Gratuit</h3>', '<h3>Free</h3>', 1),
    ('<p class="for">Pentru totdeauna</p>', '<p class="for">Forever</p>', 1),
    ('<li>Scanări nelimitate de bonuri</li>', '<li>Unlimited receipt scans</li>', 1),
    ('<li>Buget lunar și urmărirea cheltuielilor</li>', '<li>Monthly budget and spending tracking</li>', 1),
    ('<li>Grafice săptămânale de cheltuieli</li>', '<li>Weekly spending charts</li>', 1),
    ('<li>Retrospectiva lunii și „Prima săptămână în cifre”</li>', '<li>Month in review and "Your first week in numbers"</li>', 1),
    ('<li>Ultimele 4 săptămâni de analize, mereu la vedere</li>', '<li>The last 4 weeks of analytics, always visible</li>', 1),
    ('<li>Backup local inclus</li>', '<li>Local backup included</li>', 1),
    ('<li>Fără cont. Datele rămân pe dispozitiv</li>', '<li>No account. Data stays on your device</li>', 1),
    ('<li class="no">Istoric nelimitat de analize</li>', '<li class="no">Unlimited analytics history</li>', 1),
    ('<li class="no">Tendințe lunare și anuale</li>', '<li class="no">Monthly and yearly trends</li>', 1),
    ('<li class="no">Evoluția prețurilor la produse</li>', '<li class="no">Product price history</li>', 1),
    ('<li class="no">Backup iCloud</li>', '<li class="no">iCloud backup</li>', 1),
    ('<li class="no">Export de bonuri</li>', '<li class="no">Receipt export</li>', 1),
    ('<span>TOTAL</span><span>0,00 RON</span>', '<span>TOTAL</span><span>0.00 RON</span>', 1),
    ('<p class="for">Pentru cine ține evidența lună de lună</p>', '<p class="for">For those who keep track month after month</p>', 1),
    ('<li>Tot ce e în versiunea gratuită</li>', '<li>Everything in the free version</li>', 1),
    ('<li>Istoric nelimitat de analize</li>', '<li>Unlimited analytics history</li>', 1),
    ('<li>Tendințe lunare și anuale</li>', '<li>Monthly and yearly trends</li>', 1),
    ('<li>Evoluția prețurilor la produsele tale</li>', '<li>Price history for the products you buy</li>', 1),
    ('<li>Backup iCloud</li>', '<li>iCloud backup</li>', 1),
    ('<li>Export de bonuri: individual, pe un interval de timp sau pe toate odată</li>',
     '<li>Receipt export: one at a time, for a date range, or all at once</li>', 1),
    ('<span>TOTAL</span><span>9,99 RON / lună</span>', '<span>TOTAL</span><span>9.99 RON / month</span>', 1),
    ('<p class="alt">sau 59,99 RON / an (6 luni gratis)</p>', '<p class="alt">or 59.99 RON / year (6 months free)</p>', 1),
    ('<p class="trial">Primele 7 zile sunt gratuite, la ambele variante.</p>',
     '<p class="trial">The first 7 days are free on both plans. Prices shown for Romania.</p>', 1),

    # ---------- what's new ----------
    ('<h2>Noutăți</h2>', '<h2>What\'s new</h2>', 2),
    ('<p>Ultima versiune din App Store.</p>', '<p>The latest version on the App Store.</p>', 1),
    ('<p>Ultimele actualizări și îmbunătățiri aduse aplicației.</p>', '<p>The latest updates and improvements to the app.</p>', 1),
    ('<span class="update-date">Octombrie 2026</span>', '<span class="update-date">October 2026</span>', 1),
    ('<li>Prima săptămână în cifre: după 5 bonuri vezi cât ai cheltuit și pe ce.</li>',
     '<li>Your first week in numbers: after 5 receipts you see how much you spent and on what.</li>', 1),
    ('<li>Abonamentul anual este acum prima opțiune, cu luni gratis față de plata lunară.</li>',
     '<li>The yearly subscription is now the first option, with free months compared to paying monthly.</li>', 1),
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
    ('<li>Export date și backup iCloud (Pro)</li>', '<li>Data export and iCloud backup (Pro)</li>', 1),

    # ---------- faq ----------
    ('<h2>Întrebări frecvente</h2>', '<h2>Frequently asked questions</h2>', 1),
    ('<summary>Am nevoie de un cont?</summary>', '<summary>Do I need an account?</summary>', 1),
    ('<p>Nu. Cheltu funcționează fără cont, fără email și fără parolă. Instalezi și începi imediat.</p>',
     '<p>No. Cheltu works with no account, no email and no password. Install it and start right away.</p>', 1),
    ('<summary>Unde sunt stocate datele mele?</summary>', '<summary>Where is my data stored?</summary>', 1),
    ('<p>Bonurile și cheltuielile tale sunt stocate exclusiv pe telefonul tău. Cheltu nu are servere pentru datele tale și nu îți poate vedea bonurile. Folosim doar statistici anonime de utilizare și rapoarte de erori, fără conținutul bonurilor. Tu deții controlul total.</p>',
     '<p>Your receipts and spending are stored only on your phone. Cheltu has no servers for your data and cannot see your receipts. We only use anonymous usage statistics and crash reports, without the content of your receipts. You are in full control.</p>', 1),
    ('<summary>Ce se întâmplă dacă șterg aplicația?</summary>', '<summary>What happens if I delete the app?</summary>', 1),
    ('<p>Dacă ștergi aplicația fără backup, datele se pierd. Cu Cheltu Pro, poți salva un backup în iCloud și îl poți restaura oricând la reinstalare.</p>',
     '<p>If you delete the app without a backup, the data is lost. With Cheltu Pro you can save a backup to iCloud and restore it whenever you reinstall.</p>', 1),
    ('<summary>Ce primesc cu Cheltu Pro?</summary>', '<summary>What do I get with Cheltu Pro?</summary>', 1),
    ('<p>Cheltu Pro include analize extinse (lunare și anuale), backup iCloud și export de date. Analizele săptămânale și bugetul lunar sunt gratuite.</p>',
     '<p>Cheltu Pro includes extended analytics (monthly and yearly), iCloud backup and data export. Weekly analytics and the monthly budget are free.</p>', 1),
    ('<summary>Funcționează fără internet?</summary>', '<summary>Does it work without internet?</summary>', 1),
    ('<p>Da. Scanarea bonurilor, bugetul și analizele funcționează complet offline. Internetul este necesar doar pentru căutarea produselor după cod de bare și pentru backup pe iCloud.</p>',
     '<p>Yes. Receipt scanning, the budget and the analytics work fully offline. Internet is only needed for looking up products by barcode and for iCloud backup.</p>', 1),
    ('<summary>Cum îmi recuperez datele?</summary>', '<summary>How do I get my data back?</summary>', 1),
    ('<p>Poți crea un backup local direct pe telefon, fără abonament. Cu Cheltu Pro, ai și opțiunea de backup în iCloud. La reinstalare, restaurezi din backup și toate datele revin.</p>',
     '<p>You can create a local backup right on your phone, with no subscription. With Cheltu Pro you also have iCloud backup. When you reinstall, restore from the backup and all your data comes back.</p>', 1),
    ('<summary>Pot exporta bonurile scanate?</summary>', '<summary>Can I export my scanned receipts?</summary>', 1),
    ('<p>Da. Cu Cheltu Pro, poți exporta bonurile scanate în format CSV sau PDF. Exportul se poate face din Setări → Export Date pentru toate bonurile, sau direct de pe un bon deschis. Fișierele pot fi partajate prin AirDrop, Messages, WhatsApp, Notes, email, sau le poți copia, printa și salva în Fișiere.</p>',
     '<p>Yes. With Cheltu Pro you can export scanned receipts as CSV or PDF, from Settings → Export Data for all receipts, or straight from an open receipt. You can share the files through AirDrop, Messages, WhatsApp, Notes or email, or copy, print and save them to Files.</p>', 1),

    # ---------- support ----------
    ('<h2>Suport</h2>', '<h2>Support</h2>', 1),
    ('<p>Ai o întrebare sau o sugestie? Scrie-ne.</p>', '<p>Have a question or a suggestion? Write to us.</p>', 1),
    ('<p>Răspundem de obicei în 24-48 de ore.</p>', '<p>We usually reply within 24 to 48 hours.</p>', 1),

    # ---------- legal + footer ----------
    ('<h2>Politica de Confidențialitate <span style="font-size: 16px; font-weight: 400; color: var(--text-secondary);">/ Privacy Policy</span></h2>',
     '<h2>Privacy Policy</h2>', 1),
    ('<p class="updated">Ultima actualizare / Last updated: Noiembrie / November 2026</p>', '<p class="updated">Last updated: November 2026</p>', 1),
    ('<h2>Termeni și Condiții <span style="font-size: 16px; font-weight: 400; color: var(--text-secondary);">/ Terms & Conditions</span></h2>',
     '<h2>Terms &amp; Conditions</h2>', 1),
    ('<p class="updated">Ultima actualizare / Last updated: Martie / March 2026</p>', '<p class="updated">Last updated: March 2026</p>', 1),
    ('<p>&copy; 2026 Cheltu. Toate drepturile rezervate.</p>', '<p>&copy; 2026 Cheltu. All rights reserved.</p>', 1),
    ('aria-label="Subsol"', 'aria-label="Footer"', 1),
    ('<a href="#privacy">Confidențialitate</a>', '<a href="#privacy">Privacy</a>', 1),
    ('<a href="#terms">Termeni</a>', '<a href="#terms">Terms</a>', 1),

    # ---------- scripts ----------
    ("var fmt = function(n) { return String(n).replace(/\\B(?=(\\d{3})+(?!\\d))/g, '.'); };",
     "var fmt = function(n) { return String(n).replace(/\\B(?=(\\d{3})+(?!\\d))/g, ','); };", 1),
    ("var lang = new URLSearchParams(window.location.search).get('lang');",
     "var lang = new URLSearchParams(window.location.search).get('lang') || 'en';", 1),
    ('pages open in the app\'s language. Default stays Romanian.', 'pages open in the app\'s language. Default on this page is English.', 1),
    ('country=ro&lang=ro_ro&t=', 'country=ro&lang=en_us&t=', 1),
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
    ('<b>Comerciant:</b>', '<b>Merchant:</b>', 1),
    ('<b>Data:</b>', '<b>Date:</b>', 1),
    ('<b>Ora:</b>', '<b>Time:</b>', 1),
    ('<b>CIF:</b>', '<b>Tax ID:</b>', 1),
    ('<b>Categorie:</b>', '<b>Category:</b>', 1),
    ('>Restaurante</span>', '>Dining</span>', 1),
    ('<b>Monedă:</b>', '<b>Currency:</b>', 1),
    ('<b>TVA</b>', '<b>VAT</b>', 1),
    ('<b>Articole:</b>', '<b>Items:</b>', 1),
    ('>2 articol(e)<', '>2 item(s)<', 1),
    ('>Notițe</b>', '>Notes</b>', 1),
    ('>Nici o notița încă<', '>No notes yet<', 1),
    ('>Poziționează bonul în cadru<', '>Position receipt in frame<', 1),
    ('>Se citește bonul…<', '>Reading receipt…<', 1),
    ('<p>Scanează. Salvează. Simplu.</p>', '<p>Scan. Save. Simple.</p>', 1),
    ('>Lună și An: Cheltu Pro<', '>Month &amp; Year: Cheltu Pro<', 1),
    ('>Cheltu Pro · 7 zile gratuit<', '>Cheltu Pro · 7 days free<', 1),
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
    ('<em>7</em> Gata de decont', '<em>7</em> Ready to export', 1),
    ('.trk{width:76px;', '.ic+span{flex:1 1 0;min-width:0;white-space:nowrap}.ic+span+.trk{flex:0 0 60px;width:60px;margin-left:0}.trk{width:76px;', 1),
    ('<b style="width:82px;text-align:right;font-size:11px;white-space:nowrap">${r[2]} RON</b>', '<b style="flex:0 0 80px;text-align:right;font-size:11px;white-space:nowrap">${r[2]} RON</b>', 1),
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
