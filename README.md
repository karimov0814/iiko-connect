# iiko Connect

Lokal inventarizatsiya importi. Ishga tushirish: `.venv/bin/python server.py`, keyin http://127.0.0.1:8765.
Python 3.10+ kerak. Birinchi sozlash: `python3 -m venv .venv`, keyin `.venv/bin/python -m pip install -r requirements.txt`. TLS uchun tizim sertifikat ombori ishlatiladi (truststore).

## Ishlash tartibi
1. Inventarizatsiya CSV faylini o‘qing. Kodlash va ajratgich avtomatik yoki qo‘lda tanlanadi.
2. Boshlanish qatori va artikul, nom, birlik, miqdor ustunlarini moslang.
3. Tekshiring. Bo‘sh miqdor nol emas; artikullardagi nollar saqlanadi. Xatosiz natija JSON eksport qilinadi.
4. Ixtiyoriy: eksport qilingan nomenklatura CSV bilan lokal solishtirish.
5. iikoChain login/parolini lokal oynada kiriting. «Ombor va nomenklaturani olish»ni bosing.
6. Ombor, sana-vaqt va noyob hujjat raqamini kiriting. «Hujjatni oldindan ko‘rish»ni bosing.
7. Mahsulotlar, miqdorlar, birliklar va XML’ni tekshiring. Tasdiq belgisini qo‘yib, yuborish tugmasini bosish haqiqiy iiko bazasida NEW hujjatini yaratadi. Avtomatik o‘tkazish (PROCESSED) qo‘llanmaydi.
8. Ish tugagach «Chiqish»ni bosing: API litsenziya sloti bo‘shatiladi.

Server manzili dastur ishga tushganda kiritiladi (faqat https). Tanlangan serverga ulanadi. Endpointlar va rasmiy manbalar: docs/IIKO_API.md.
Parol diskka yozilmaydi, iiko tokeni faqat lokal server xotirasida qoladi. Serverni to‘xtatishdan oldin «Chiqish»dan foydalaning. API huquqlari va litsenziya serverda mavjud bo‘lishi kerak.

## Qo‘llanadigan formatlar
CSV/TSV/TXT: UTF-8, UTF-8 BOM, UTF-16 BOM, Windows-1251/1252. Ajratgichlar: vergul, nuqtali vergul, tab, |. Limit: har fayl 10 MB / 50 000 qator. Minglik ajratgichsiz miqdor; kasr nuqta yoki vergul orqali tanlanadi. Excel XLSX lokal ravishda CSV’ga avtomatik aylantiriladi.

MOROZ namunasi: boshlanish qatori 6; artikul 2, nom 3, birlik 4, miqdor 5-ustun.

## Moslashtirish
Artikul aynan solishtiriladi: `001` va `1` boshqa kodlar. Birliklar avtomatik konvertatsiya qilinmaydi. Birlik bo‘sh/farqli bo‘lsa yoki bir nechta mahsulot mos tushsa yuborish bloklanadi. Faqat CSV’da mavjud mahsulotlar kiritiladi. Topilmagan mahsulotlar uchun CSV’ni tuzatish kerak. Faqat asosiy birlikdagi miqdorlar qo‘llanadi; quti/fasovka konvertatsiyasi yo‘q.

## Yuborish natijasi
HTTP 200 yetarli emas; XML `valid` qiymati tekshiriladi, javob ekranda ko‘rsatiladi. `reports/submissions.jsonl` yuborish urinishlarini saqlaydi. Shu hujjat raqami qayta yuborilmaydi, jumladan aloqa uzilganda. Noaniq natijada iikoChain’da hujjat mavjudligini tekshiring; raqamni shunchaki almashtirib qayta yubormang. Jurnalni o‘chirish himoyani yo‘qotadi.

## Tekshiruvlar
`.venv/bin/python -m unittest discover -s tests -v`
Avtomatik testlar sun’iy API javoblari bilan ishlaydi. Haqiqiy server mosligi foydalanuvchi kirgach tekshiriladi.

## Kirim va chiqim nakladnoylari
1. 1-bo‘limda hujjat turini tanlang va CSV faylni o‘qing.
2. Artikul, nom, birlik, miqdor bilan birga **QQSsiz birlik narxi**, **QQSli qator summasi**, **QQS foizi** ustunlarini tanlang. QQSsiz mahsulot uchun CSV’da 0 yozing. Miqdor noldan katta, asosiy birlikda bo‘lishi kerak. Chegirmali/qadoq narxlarini oldindan moslashtiring.
3. CSV’ni tekshiring, iiko’ga kiring va ombor/nomenklaturani oling.
4. 6-bo‘limda kontragentlarni oling: kirim uchun yetkazib beruvchi, chiqim uchun xaridor. Ombor, sana/vaqt, raqamni kiriting. Kirimda iiko standart hujjat vaqti ishlatiladi.
5. Oldindan ko‘rishda kontragent, mahsulotlar, summalar va XML’ni tekshiring. Faqat aniq tasdiqdan keyin NEW hujjat yuboriladi.

Nakladnoy importlari lokal testlarda tekshirildi; real serverda birinchi hujjat foydalanuvchi ko‘rigidan keyin yuboriladi. Yuborish natijasi noma’lum bo‘lsa iiko’da tekshirmasdan takrorlamang.

### Ixtiyoriy narx va QQS
Hujjat turi ostidagi **QQS qo‘llansin** belgisini olib tashlasangiz, QQS ustuni talab qilinmaydi va 0% yuboriladi. **Narx va summa 0 — narxsiz hujjat** rejimida narx/summa ustunlari ham kerak emas; iiko’ga aniq nol qiymatlar yuboriladi, tannarx avtomatik olinmaydi. CSV narxi ishlatilganda summa ustuni ixtiyoriy: tanlanmasa miqdor × narx + QQS bo‘yicha hisoblanadi. Tanlangan, ammo bo‘sh/xato ustunlar xato hisoblanadi.

## Windows .exe (oddiy foydalanuvchilar uchun)
Yig‘ish: Windows’da `build_exe.bat` ni ishga tushiring (yoki GitHub Actions: `.github/workflows/build-exe.yml`). Natija: `dist\iiko_connect.exe`.
Foydalanuvchi faqat `iiko_connect.exe` ni ikki marta bosadi: dastur brauzerda emas, o‘zining alohida «iiko Connect» oynasida ochiladi (Windows’dagi Microsoft Edge WebView2 orqali; Windows 10/11 da odatda o‘rnatilgan). Har kim o‘z iiko login/parolini kiritadi.
Oyna yopilishi bilan dastur iiko’dan o‘zi chiqadi (API litsenziya sloti bo‘shaydi) va to‘xtaydi. Baribir ish tugagach «Chiqish»ni bosish tavsiya etiladi.
WebView2 bo‘lmasa, dastur avvalgidek brauzerda ochiladi; u holda brauzer sahifasi yopilgach taxminan 2,5 daqiqada o‘zi to‘xtaydi. Oyna ma’lumotlari (til, ustun tanlovlari) `.exe` yonidagi `webview-data` papkasida saqlanadi.
Manbadan alohida oynada sinash: `pip install pywebview`, keyin `IIKO_WINDOW=1 .venv/bin/python server.py`.
Yuborish jurnali `.exe` yonidagi `reports\submissions.jsonl` da saqlanadi (papkaga yozib bo‘lmasa `%LOCALAPPDATA%\iiko_connect\reports`). Bir nechta kompyuterda ishlatilsa, har birining jurnali alohida bo‘ladi; bir xil hujjat raqamini boshqa kompyuterda yubormang.
`.exe` imzolanmagan: Windows SmartScreen ogohlantirishi mumkin («Qo‘shimcha ma’lumot» → «Baribir ishga tushirish»).

## Til / Язык
Dastur o‘zbek va rus tillarida ishlaydi. Til yuqoridagi «O‘zbekcha / Русский» tugmalari bilan almashtiriladi va eslab qolinadi. Tilni almashtirganda sahifa yangilanadi: iiko ulanishi saqlanadi, CSV faylni qayta o‘qish kerak bo‘ladi.
Программа работает на узбекском и русском языках. Язык переключается кнопками «O‘zbekcha / Русский» вверху и запоминается. При смене языка страница перезагружается: подключение к iiko сохраняется, CSV-файл нужно прочитать заново.

## V4 interfeys yangilanishi
Pinterest referensi asosida oq yon menyu, och kulrang ish maydoni, to‘q yashil holat kartasi va qora sarlavhali jadvallar qo‘shildi. V4 server/login → fayl → hujjat jarayoni va rus/o‘zbek tillari saqlandi. Yuqoridagi mahsulot/xato hisoblagichlari joriy CSV tekshiruvi natijasidan olinadi.

Tekshiruv (V4 paytida): 47 Python testi; alohida headless brauzerda sun’iy iiko javoblari bilan login, CSV o‘qish/tekshirish, bosqichlar, narx/QQS boshqaruvi hamda 320/390/768/1440 px o‘lchamlar. Haqiqiy iiko importi bu dizayn tekshiruvida bajarilmadi. Dizayn skrinshotlari reports/v4-*.png da.


## Excel → CSV
CSV fayl o‘rniga `.xlsx` tanlab «Faylni o‘qish»ni bosing. Bitta varaq bo‘lsa avtomatik olinadi; bir nechta bo‘lsa varaqni tanlab qayta o‘qing. Excel ma’lumotlari UTF-8 CSV’ga aylantiriladi va odatdagi moslashtirish/tekshirish jarayoniga uzatiladi. «CSV nusxasini yuklash» bilan natijani saqlash mumkin. Nomenklatura fayli uchun ham XLSX ishlaydi.

Matnli artikullar va `00000` kabi oddiy son formatidagi bosh nollar saqlanadi; sonlar minglik ajratgichsiz, kasr nuqta bilan yoziladi. Foiz kataklari foiz miqdoriga aylantiriladi (12% → 12). Formulalar bajarilmaydi: Excel’da oxirgi saqlangan natija olinadi va ekranda eslatiladi. Natijasi saqlanmagan formula yoki Excel xatosi importni to‘xtatadi — avval Excel’da qayta hisoblab saqlang. CSV faqat qiymatlarni oladi, ranglar/rasmlar/formulalar ko‘chirilmaydi. Eski `.xls` va parolli fayllarni avval oddiy `.xlsx` qilib saqlang.

Limit: yuklash 10 MB, ochilgan XLSX 50 MB, varaq 50 000 qator / 256 ustun / 1 000 000 katak, CSV natijasi 10 MB. iiko’ga yuborish hali ham alohida oldindan ko‘rish va foydalanuvchi tasdig‘ini talab qiladi.

## Settings: mahsulot min/max
Yon menyudagi Settings bo‘limida iiko nomenklaturasidan mahsulotni nom/artikul bo‘yicha topib tanlang. Birlik va nom serverdan olinadi. Minimal va maksimal miqdorni kiriting, «Saqlash / qo‘shish»ni bosing. Min ≥ 0 va Max ≥ Min bo‘lishi kerak. Jadvaldagi «Tahrirlash» formani to‘ldiradi; «O‘chirish» faqat lokal nazorat yozuvini olib tashlaydi, iiko mahsulotini o‘chirmaydi.

Sozlamalar `reports/product-settings.json` da, iiko server manzili bo‘yicha alohida saqlanadi. Oldindan ko‘rishda miqdor Min’dan kam yoki Max’dan ko‘p bo‘lsa alohida ogohlantirish ko‘rsatiladi, yuborish bloklanmaydi. Chegaraning aynan o‘zi ogohlantirish bermaydi. Settings o‘zgarsa tayyor draft bekor qilinadi: hujjatni qayta ko‘rish kerak.

Excel/CSV mahsulot nomi iiko nomiga aynan teng bo‘lishi kerak (katta-kichik harflar, bo‘shliqlar, vergul/nuqta ham hisobga olinadi). Artikul mos, lekin nom farq qilsa, tekshiruvdan keyin «N ta mahsulot nomi iiko bilan farq qiladi» oynasi chiqadi: Excel va iiko nomlari yonma-yon, farq qilgan joy sariq bilan, probellar · bilan ko‘rsatiladi. Foydalanuvchi tekshirib, qator bo‘yicha «iiko nomini qo‘yish» yoki «Barchasini iiko bilan bir xil qilish»ni bosadi; «Bekor qilish» bilan qaytariladi. Excel fayl o‘zgarmaydi: nom faqat shu hujjat uchun, faqat artikul bo‘yicha topilgan mahsulotning iiko nomiga almashtiriladi. Nom ustuni bo‘sh bo‘lsa taklif chiqmaydi. Yangi fayl yuklansa tuzatishlar tozalanadi. Birlik va artikul tekshiruvlari o‘zgarmagan. Settings’da yo‘q mahsulotlarga min/max ogohlantirishi qo‘llanmaydi.

## Noto‘g‘ri miqdorli qatorlarni o‘chirish
Belgi qo‘yilsa, miqdori bo‘sh, son emas yoki manfiy qatorlar hujjatga kirmaydi va ro‘yxati ko‘rsatiladi. Inventarizatsiyada miqdori 0 bo‘lgan qatorlar o‘chirilmaydi (0 qoldiq hisobga olinadi); kirim/chiqim nakladnoylarida 0 ham o‘chiriladi.

## Laym interfeys va qadamlar
Bosh sahifada Inventarizatsiya, Kirim yoki Chiqim tanlanadi. Ish oqimi alohida ekranlarga ajratilgan: Fayl → Tekshirish → Hujjat → Tasdiqlash. «Mahsulotlar va limitlar» yon menyuda alohida turadi. Import, Excel konvertatsiyasi, nom mosligi va min/max qoidalari saqlangan. Limit ogohlantirishlari sariq, nom mos kelmasligi qizg‘ish fon bilan ajratiladi.

Dizayn uz/ru tillarida 320, 390, 768 va 1440 px da avtomatik brauzer sinovidan o‘tkazildi. Sinovlar haqiqiy iiko so‘rovlarini sun’iy javoblar bilan almashtiradi; tasdiqlanmagan hujjat yuborish tugmasi faol emasligi tekshirilgan.

## Bitta sahifali import
Import endi alohida ekranlarga o‘tmaydi: Hujjatlar sahifasida 5 bo‘lim ketma-ket ko‘rinadi.
1. Hujjat turi va fayl: fayl muvaffaqiyatli o‘qilgach moslashtirish ochiladi.
2. Jadval va ustunlarni moslashtirish: katta ekranda jadval chapda, maydonlar o‘ngda; kichik ekranda jadval yuqorida. Jadval o‘z ichida suriladi.
3. Tekshiruv: CSV xatolari, iiko nom/birlik mosligi va min/max ogohlantirishlari. Nom/birlik xatosi keyingi bo‘limni bloklaydi, min/max ogohlantirishi bloklamaydi.
4. Hujjat ma’lumotlari: tekshiruv muvaffaqiyatli bo‘lgach ochiladi; ombor, sana, raqam va nakladnoy uchun kontragent to‘ldirilgach oldindan ko‘rish mumkin.
5. Tasdiqlash: hujjat tayyor bo‘lgach ochiladi; belgi qo‘yilmaguncha yuborish faol emas.

Oldingi ma’lumot o‘zgarsa, unga bog‘liq tekshiruv/draft/tasdiq bekor qilinadi. So‘rov davomida formalar vaqtincha qulflanadi, eskirgan javoblar qabul qilinmaydi. /iiko/check lokal API amali faqat xotiradagi iiko nomenklaturasi bilan solishtiradi, hujjat yaratmaydi. Mahsulotlar va limitlar alohida sozlamalar sahifasida qoladi.

## Yangilanishlar (avtomatik)
`.exe` har ochilganda GitHub’dagi oxirgi relizni (https://github.com/karimov0814/iiko-connect/releases) tekshiradi. Yangi versiya bo‘lsa, oyna tepasida «Yangi versiya bor» xabari chiqadi; «Yangilash» bosilsa dastur yangi `.exe` ni yuklab oladi, SHA-256 bilan tekshiradi, eski faylni almashtiradi va qayta ochiladi. Sozlamalar, jurnal va oyna ma’lumotlari `.exe` yonida qolgani uchun saqlanadi. Internet bo‘lmasa tekshiruv jimgina o‘tkazib yuboriladi.

Yangi versiya chiqarish: o‘zgarishlarni `main` ga yuklang va `src/version.py` dagi `VERSION` ni oshiring (masalan `1.0.0` → `1.1.0`). Buni GitHub sahifasida ham qilish mumkin: faylni ochib, qalam belgisini bosing, raqamni o‘zgartirib «Commit changes» qiling.
GitHub Actions testlarni o‘tkazadi, `.exe` ni yig‘adi va `v1.1.0` relizini `iiko_connect.exe` hamda `iiko_connect.exe.sha256` bilan joylaydi. Versiya har safar oldingisidan katta bo‘lishi kerak; shu raqamli reliz allaqachon bo‘lsa, qayta chiqarilmaydi.

Yangilanish faqat ochiq (Public) repo bilan ishlaydi: dastur relizni parolsiz yuklab oladi. Repo’da parol yoki token saqlamang.
