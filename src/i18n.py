"""Russian translation of the interface and of server messages.

Uzbek is the source language: every text in the code is Uzbek, and for Russian
the page and the API answers are translated here by whole phrases.
"""
import re

LANGS = ('uz', 'ru')

# Interface: page markup and texts built by the page script (longest phrases win).
PAGE = {
    'IIKO CONNECT / ISH MAYDONI': 'IIKO CONNECT / РАБОЧАЯ ОБЛАСТЬ',
    'Import bosqichlari': 'Этапы импорта',
    '${matchedResult.matched} / ${matchedResult.total} mahsulot artikul va birlik bo‘yicha mos. Nomlar ham aynan bir xil bo‘lishi kerak. Bu hali iiko’ga yuborishga tayyor hujjat emas.': '${matchedResult.matched} / ${matchedResult.total} товаров совпадают по артикулу и единице. Наименования также должны точно совпадать. Это ещё не готовый к отправке в iiko документ.',
    'Yangi versiya bor: v': 'Доступна новая версия: v',
    ' (hozirgi v': ' (текущая v',
    'Yangilash': 'Обновить',
    'Keyinroq': 'Позже',
    'Yuklanmoqda…': 'Загрузка…',
    'Yangilandi. Dastur qayta ochilmoqda…': 'Обновлено. Программа перезапускается…',
    'Qayta urinish': 'Повторить',
    'Yangilash uchun yangi iiko_connect.exe ni oling.': 'Для обновления получите новый iiko_connect.exe.',
    'Miqdori bo‘sh, son emas yoki manfiy bo‘lgan qatorlarni o‘chirish (0 bo‘lganlar qoldiriladi)': 'Удалить строки, где количество пустое, не число или отрицательное (строки с 0 остаются)',
    'Mos · iiko nomi qo‘yildi': 'Совпадает · подставлено наименование iiko',
    'ta mahsulot nomi iiko bilan farq qiladi': 'наименований отличаются от iiko',
    'Farq qilgan joy sariq bilan belgilangan, probellar · bilan ko‘rsatilgan. Tekshirib chiqing: mahsulot to‘g‘ri bo‘lsa, nomni iiko’dagi bilan bir xil qiling. Excel faylingiz o‘zgarmaydi.': 'Отличия выделены жёлтым, пробелы показаны как ·. Проверьте: если товар верный, приведите наименование к iiko. Ваш Excel-файл не изменится.',
    'Excel’dagi nom': 'Наименование в Excel',
    'iiko’dagi nom': 'Наименование в iiko',
    'iiko nomini qo‘yish': 'Подставить из iiko',
    'Barchasini iiko bilan bir xil qilish': 'Привести все к iiko',
    'ta nom iiko’dagi nomga almashtirildi.': 'наименований заменено на наименования iiko.',
    'Bekor qilish': 'Отменить',
    'Farq shu yerda': 'Отличие здесь',
    'Bu yerda belgi yetishmaydi': 'Здесь не хватает символа',
    'Qatorlarni o‘chirish': 'Исключение строк',
    'Fayl sozlamalari': 'Настройки файла',
    'Batafsil tekshiruv': 'Подробная проверка',
    'iiko javobi': 'Ответ iiko',
    'Yopish': 'Закрыть',
    'Yordam': 'Помощь',
    'Fayl → Ustunlar → Tekshiruv → Hujjat → Tasdiqlash': 'Файл → Столбцы → Проверка → Документ → Подтверждение',
    'Ombor va sanani tanlang. Hujjat iiko’da': 'Выберите склад и дату. Документ в iiko создается',

    'iiko tomonidan beriladi': 'Присваивается iiko',
    'Fayldagi jadval': 'Таблица из файла',
    'Fayl o‘qilgach jadval shu yerda ko‘rinadi.': 'После чтения файла таблица появится здесь.',
    'Tayyor': 'Готово',
    'Faol': 'Доступно',
    'Oldingi bo‘limni tugating': 'Завершите предыдущий раздел',
    'Ma’lumot o‘zgardi. Qayta tekshiring.': 'Данные изменились. Повторите проверку.',
    'Nomlar va birliklar iiko bilan mos. Hujjat ma’lumotlarini kiriting.': 'Названия и единицы совпадают с iiko. Заполните данные документа.',

    'Bosh sahifa': 'Главная',
    'Hujjatlar': 'Документы',
    'Mahsulotlar va limitlar': 'Товары и лимиты',
    'Ish maydoni': 'Рабочая область',
    'OMBOR BOSHQARUVI': 'УПРАВЛЕНИЕ СКЛАДОМ',
    'Bugun nimadan boshlaymiz?': 'С чего начнём сегодня?',
    'Hujjat turini tanlang. Qolganini bosqichma-bosqich bajaramiz.': 'Выберите тип документа. Дальше пройдём по шагам.',
    'Haqiqiy qoldiqni kiriting va hisob bilan solishtiring.': 'Введите фактические остатки и сравните с учётом.',
    'Omborga kelgan mahsulotlarni ro‘yxatga oling.': 'Оформите поступление товаров на склад.',
    'Ombordan chiqqan mahsulotlarni rasmiylashtiring.': 'Оформите отпуск товаров со склада.',
    'Kirim': 'Приход',
    'Chiqim': 'Расход',
    'Hujjat tayyorlash': 'Подготовить документ',
    'Mahsulot nomlari, birliklar va min/max miqdorlarini boshqaring.': 'Управляйте наименованиями, единицами и лимитами товаров.',
    'Jarayon qanday ishlaydi?': 'Как это работает?',
    'Fayl yuklash': 'Загрузка файла',
    'Tasdiqlash': 'Подтверждение',
    'Excel va CSV qo‘llanadi': 'Поддерживаются Excel и CSV',
    '← Bosh sahifa': '← На главную',
    '← Faylga qaytish': '← К файлу',
    '← Tekshiruvga qaytish': '← К проверке',
    'Davom etish →': 'Продолжить →',
    'Hujjatni tekshiring va tasdiqlang': 'Проверьте и подтвердите документ',
    'iiko ulangan': 'iiko подключён',
    'Ulanmagan': 'Не подключено',
    'Avval faylni o‘qing.': 'Сначала прочитайте файл.',

    'Settings': 'Настройки',
    'Settings — mahsulot min/max': 'Настройки — мин/макс товаров',
    'Bu lokal nazorat ro‘yxati. Qo‘shish va o‘chirish iiko nomenklaturasini o‘zgartirmaydi. Min/max asosiy birlikda belgilanadi; chegaradan tashqarida ogohlantirish chiqadi, yuborish bloklanmaydi.': 'Это локальный список контроля. Добавление и удаление не изменяют номенклатуру iiko. Мин/макс задаются в основной единице; выход за пределы вызывает предупреждение, но не блокирует отправку.',
    'Excel va iiko mahsulot nomlari aynan bir xil bo‘lishi shart. Nom farqi hujjat tayyorlashni bloklaydi.': 'Наименования товаров в Excel и iiko должны точно совпадать. Отличие блокирует подготовку документа.',
    'Mahsulot qidirish': 'Поиск товара',
    'Nom yoki artikul': 'Наименование или артикул',
    'iiko mahsuloti': 'Товар iiko',
    'Mahsulotni tanlang': 'Выберите товар',
    'Minimal miqdor': 'Минимальное количество',
    'Maksimal miqdor': 'Максимальное количество',
    'Saqlash / qo‘shish': 'Сохранить / добавить',
    'Formani tozalash': 'Очистить форму',
    'Ro‘yxatni yangilash': 'Обновить список',
    'Min/max mahsulotlar': 'Мин/макс товаров',
    'Hali mahsulot qo‘shilmagan. iiko ro‘yxatidan tanlab min/max kiriting.': 'Товары ещё не добавлены. Выберите товар iiko и укажите мин/макс.',
    'Nom iiko bilan bir xil emas': 'Наименование не совпадает с iiko',
    'Ogohlantirish': 'Предупреждение',
    'ta min/max ogohlantirishi': 'предупреждений мин/макс',
    'Nomlar ham aynan bir xil bo‘lishi kerak.': 'Наименования также должны точно совпадать.',
    'Amallar': 'Действия',
    'Tahrirlash': 'Изменить',
    'O‘chirish': 'Удалить',
    'Mahsulot lokal sozlamalar ro‘yxatidan o‘chirildi.': 'Товар удалён из локальных настроек.',
    'Min/max sozlamalari shu iiko serveri uchun saqlanadi.': 'Настройки мин/макс сохраняются для этого сервера iiko.',
    'Min/max saqlandi. Hujjatni qayta oldindan ko‘ring.': 'Мин/макс сохранены. Подготовьте предпросмотр документа заново.',
    'Sozlamalar faylini o‘qib bo‘lmadi. Zaxira nusxasini tekshiring.': 'Не удалось прочитать файл настроек. Проверьте резервную копию.',
    'iiko ro‘yxatidan nomi va birligi bor mahsulotni tanlang.': 'Выберите товар с наименованием и единицей из списка iiko.',
    'Min/max uchun 0 yoki musbat son kiriting.': 'Для мин/макс введите ноль или положительное число.',
    'Minimal miqdor maksimal miqdordan katta bo‘lmasin.': 'Минимальное количество не должно превышать максимальное.',
    'Sozlamalardagi birlik o‘zgargan. Min/maxni qayta saqlang.': 'Единица в настройках изменилась. Сохраните мин/макс заново.',
    'Miqdor minimumdan kam': 'Количество ниже минимума',
    'Miqdor maksimumdan ko‘p': 'Количество выше максимума',

    'CSV yoki Excel fayl': 'Файл CSV или Excel',
    'Nomenklatura CSV / Excel': 'Номенклатура CSV / Excel',
    'Excel varag‘i': 'Лист Excel',
    'CSV nusxasini yuklash': 'Скачать копию CSV',
    'CSV yoki Excel faylni tanlang.': 'Выберите файл CSV или Excel.',
    'Nomenklatura CSV yoki Excel faylini tanlang.': 'Выберите файл номенклатуры CSV или Excel.',
    'Varaqni tanlang': 'Выберите лист',
    'Excel varag‘ini tanlang va faylni qayta o‘qing.': 'Выберите лист Excel и прочитайте файл ещё раз.',
    'Eski XLS formatini Excel’da XLSX qilib saqlang.': 'Сохраните старый файл XLS в формате XLSX через Excel.',
    'Formulalarning Excel’da saqlangan natijalari ishlatildi.': 'Использованы результаты формул, сохранённые в Excel.',
    'Faylni o‘qib bo‘lmadi.': 'Не удалось прочитать файл.',
    'Fayl o‘zgardi. Qayta o‘qing.': 'Файл изменился. Прочитайте его заново.',

    'ISH MAYDONI': 'РАБОЧАЯ ОБЛАСТЬ',
    'Ombor hujjatlarini tayyorlash': 'Подготовка складских документов',
    'Import holati': 'Состояние импорта',
    'Mahsulotlar soni': 'Количество товаров',
    'CSV tekshiruvi bo‘yicha': 'По результатам проверки CSV',
    'Xatoli qatorlar': 'Строки с ошибками',
    'Hujjat holati': 'Состояние документа',
    'Tayyorlanmagan': 'Не подготовлен',
    'Yuborishdan oldin tekshiring': 'Проверьте перед отправкой',
    'Ombor ishlari.': 'Складские операции.',
    'Bir joyda.': 'В одном месте.',
    'Faylni yuklang. Mahsulotlarni tekshiring. Hujjatni iiko’ga yuboring.': 'Загрузите файл. Проверьте товары. Отправьте документ в iiko.',
    'Nakladnoy': 'Накладные',
    'Xatolarni tuzating': 'Исправьте ошибки',
    'Ko‘rib chiqishga tayyor': 'Готов к проверке',
    'Natijani tekshiring': 'Проверьте результат',

    'iiko Connect · CSV import': 'iiko Connect · импорт CSV',
    'Asosiy qismga o‘tish': 'Перейти к основной части',
    'CSV fayldan iiko hujjatigacha': 'От CSV-файла до документа iiko',
    'Chiqish': 'Выйти',
    'Til': 'Язык',
    'Fayl': 'Файл',
    'Hujjat': 'Документ',
    'iiko serverini kiriting': 'Укажите сервер iiko',
    'Kompaniyangizning iiko manzili. Masalan: kompaniya.iiko.it': 'Адрес iiko вашей компании. Например: kompaniya.iiko.it',
    'Server manzili': 'Адрес сервера',
    'https://kompaniya.iiko.it': 'https://kompaniya.iiko.it',
    'Davom etish': 'Продолжить',
    'iiko profilingizga kiring': 'Войдите в профиль iiko',
    'Login va parolingizni kiriting. Kirgach ombor va mahsulotlar o‘zi yuklanadi.': 'Введите логин и пароль. После входа склады и товары загрузятся автоматически.',
    'iiko’ga kirish': 'Вход в iiko',
    'o‘zgartirish': 'изменить',
    '. Login va parol faqat shu serverga yuboriladi, diskka yozilmaydi.': '. Логин и пароль отправляются только на этот сервер и не сохраняются на диск.',
    'iiko login': 'Логин iiko',
    'Parol': 'Пароль',
    'Kirish': 'Войти',
    'Ma’lumotlarni qayta yuklash': 'Загрузить данные заново',
    '1) Hujjat turini tanlang. 2) CSV faylni tanlab «Faylni o‘qish»ni bosing. 3) Ustunlarni ko‘rsating va «Tekshirish»ni bosing.':
        '1) Выберите тип документа. 2) Выберите CSV-файл и нажмите «Прочитать файл». 3) Укажите столбцы и нажмите «Проверить».',
    'Hujjat turi va CSV fayl': 'Тип документа и CSV-файл',
    'CSV import': 'Импорт CSV',
    'Hujjat turi': 'Тип документа',
    'Inventarizatsiya': 'Инвентаризация',
    'Kirim nakladnoy': 'Приходная накладная',
    'Chiqim nakladnoy': 'Расходная накладная',
    'QQS qo‘llansin': 'Применять НДС',
    'Narxlar': 'Цены',
    'Narxni CSV’dan olish': 'Брать цену из CSV',
    'Narx va summa 0 — narxsiz hujjat': 'Цена и сумма 0 — документ без цен',
    'QQS o‘chirilsa 0% yuboriladi. Summa ustuni ixtiyoriy: tanlanmasa narx va miqdordan hisoblanadi.':
        'Если НДС отключён, отправляется 0%. Столбец суммы необязателен: если не выбран, сумма считается из цены и количества.',
    'CSV fayl': 'CSV-файл',
    'Kodlash': 'Кодировка',
    'Avtomatik': 'Автоматически',
    'Ajratgich': 'Разделитель',
    'Nuqtali vergul ;': 'Точка с запятой ;',
    'Vergul ,': 'Запятая ,',
    'Tab': 'Табуляция',
    'Vertikal chiziq |': 'Вертикальная черта |',
    'Faylni o‘qish': 'Прочитать файл',
    'Ma’lumotlar jadvali': 'Таблица данных',
    'Ustunlarni ko‘rsating': 'Укажите столбцы',
    'Jadvalga qarab birinchi mahsulot qatori raqamini va har bir ustun nimaligini tanlang. Sarlavha qatorlarini o‘tkazib yuboring.':
        'По таблице выберите номер первой строки с товаром и назначение каждого столбца. Строки заголовков пропустите.',
    'Birinchi mahsulot qatori': 'Первая строка с товаром',
    'Kasr belgisi': 'Десятичный разделитель',
    'Nuqta: 1.25': 'Точка: 1.25',
    'Vergul: 1,25': 'Запятая: 1,25',
    'Artikul': 'Артикул',
    'Mahsulot nomi': 'Наименование товара',
    'Birlik': 'Ед. изм.',
    'Miqdor': 'Количество',
    'QQSsiz birlik narxi': 'Цена за единицу без НДС',
    'Qator summasi (ixtiyoriy)': 'Сумма строки (необязательно)',
    'QQS foizi (masalan, 0 yoki 12)': 'Ставка НДС (например, 0 или 12)',
    'Miqdori bo‘sh, son emas, 0 yoki manfiy bo‘lgan qatorlarni o‘chirish': 'Удалить строки, где количество пустое, не число, 0 или отрицательное',
    'Belgi qo‘yilsa, bunday qatorlar hujjatga kirmaydi; ro‘yxati tekshiruv natijasida ko‘rsatiladi.':
        'Если отмечено, такие строки не попадут в документ; их список будет показан в результатах проверки.',
    'Tekshirish': 'Проверить',
    'Tekshiruv natijasi': 'Результат проверки',
    'Hali fayl tekshirilmagan.': 'Файл ещё не проверен.',
    'O‘chirilgan qatorlar': 'Удалённые строки',
    'Tekshirilgan JSON ni yuklash': 'Скачать проверенный JSON',
    'Qo‘shimcha: fayl bilan solishtirish (shart emas)': 'Дополнительно: сверка с файлом (необязательно)',
    'Eksport qilingan nomenklatura CSV bilan solishtirish': 'Сверка с выгруженной номенклатурой CSV',
    'iiko’dan eksport qilingan nomenklatura CSV faylini tanlang. Bu bosqich lokal fayllarni artikul bo‘yicha solishtiradi.':
        'Выберите CSV-файл номенклатуры, выгруженный из iiko. Этот шаг сверяет локальные файлы по артикулу.',
    'Nomenklatura CSV': 'Номенклатура CSV',
    'Nomenklaturani o‘qish': 'Прочитать номенклатуру',
    'Nom': 'Наименование',
    'Moslashtirish': 'Сопоставить',
    'Moslashtirish hisobotini yuklash': 'Скачать отчёт сопоставления',
    'Keyingi: hujjat →': 'Далее: документ →',
    'Ma’lumotlarni kiriting, «Oldindan ko‘rish»ni bosing, tekshirib tasdiqlang va yuboring.':
        'Заполните данные, нажмите «Предпросмотр», проверьте, подтвердите и отправьте.',
    'Hujjat ma’lumotlari': 'Данные документа',
    'Ombor, sana va hujjat raqamini kiriting, «Oldindan ko‘rish»ni bosing va natijani tekshiring. Hujjat iiko’da':
        'Укажите склад, дату и номер документа, нажмите «Предпросмотр» и проверьте результат. Документ создаётся в iiko в статусе',
    'o‘tkazilmagan (NEW)': 'непроведённый (NEW)',
    ' holatda yaratiladi.': '.',
    'Server:': 'Сервер:',
    'Ombor': 'Склад',
    'Avval omborlarni oling': 'Сначала загрузите склады',
    'Sana va vaqt (iiko mahalliy vaqti)': 'Дата и время (местное время iiko)',
    'Hujjat raqami': 'Номер документа',
    'Izoh': 'Комментарий',
    'Kirim sanasi iiko’dagi standart hujjat vaqti bilan yoziladi. Chiqim uchun kiritilgan vaqt ishlatiladi. Narx — asosiy birlik uchun QQSsiz narx; summa — QQS bilan, chegirmasiz. Barcha pullar iiko hisob valyutasida.':
        'Дата прихода записывается со стандартным временем документа iiko. Для расхода используется введённое время. Цена — цена без НДС за базовую единицу; сумма — с НДС, без скидки. Все суммы в учётной валюте iiko.',
    'Kontragentlarni olish': 'Загрузить контрагентов',
    'Kontragent': 'Контрагент',
    'Avval kontragentlarni oling': 'Сначала загрузите контрагентов',
    'Kirim: yetkazib beruvchi hujjat raqami (ixtiyoriy)': 'Приход: номер документа поставщика (необязательно)',
    'Hujjatni oldindan ko‘rish': 'Предпросмотр документа',
    'Yuboriladigan XML': 'Отправляемый XML',
    'Hujjat turi, ombor, sana, kontragent, mahsulotlar va summalarni tekshirdim. Haqiqiy iiko bazasida shu hujjat yaratilishini tasdiqlayman.':
        'Я проверил тип документа, склад, дату, контрагента, товары и суммы. Подтверждаю создание этого документа в рабочей базе iiko.',
    'iiko’da hujjat yaratish': 'Создать документ в iiko',
    '← Orqaga': '← Назад',
    'Kutilmoqda…': 'Подождите…',
    # texts built by the page script
    'Qayta tekshirish kerak.': 'Нужна повторная проверка.',
    'CSV faylni tanlang.': 'Выберите CSV-файл.',
    'Fayl 10 MB dan katta.': 'Файл больше 10 МБ.',
    '${p.rows.length} qator · ${p.columns} ustun · ${p.encoding} · ajratgich ${JSON.stringify(p.delimiter)}. Dastlabki 100 qator ko‘rsatilgan.':
        'Строк: ${p.rows.length} · столбцов: ${p.columns} · ${p.encoding} · разделитель ${JSON.stringify(p.delimiter)}. Показаны первые 100 строк.',
    'Qator': 'Строка',
    'Ustun ${i+1}': 'Столбец ${i+1}',
    'Tanlanmagan': 'Не выбрано',
    '${result.products.length} mahsulot · ${result.errorRows} xatoli qator': 'Товаров: ${result.products.length} · строк с ошибками: ${result.errorRows}',
    ' · ${sk.length} qator o‘chirildi': ' · удалено строк: ${sk.length}',
    'CSV tekshiruvi o‘tdi.': 'Проверка CSV пройдена.',
    'Xatolarni manba faylda tuzatib qayta yuklang.': 'Исправьте ошибки в исходном файле и загрузите его снова.',
    'Fayl satri': 'Строка файла',
    'QQSsiz narx': 'Цена без НДС',
    'QQSli summa': 'Сумма с НДС',
    'QQS %': 'НДС %',
    'Tekshiruv': 'Проверка',
    'O‘chirilgan qatorlar: ${sk.length} ta (ko‘rish uchun bosing)': 'Удалённые строки: ${sk.length} (нажмите, чтобы посмотреть)',
    'Sabab': 'Причина',
    'Faylni qayta o‘qing.': 'Прочитайте файл заново.',
    'Nomenklatura CSV faylini tanlang.': 'Выберите CSV-файл номенклатуры.',
    '${p.rows.length} qator · ${p.encoding}. Dastlabki 30 qator.': 'Строк: ${p.rows.length} · ${p.encoding}. Показаны первые 30 строк.',
    'Avval inventarizatsiya CSV tekshiruvidagi xatolarni tuzating.': 'Сначала исправьте ошибки проверки CSV.',
    'Mos': 'Совпадает',
    'Artikul topilmadi': 'Артикул не найден',
    'Artikul bir nechta mahsulotda': 'Артикул у нескольких товаров',
    'Birlikni tekshirish kerak': 'Проверьте единицу измерения',
    'CSV xatosi': 'Ошибка CSV',
    '${matchedResult.matched} / ${matchedResult.total} mahsulot artikul va birlik bo‘yicha mos. Bu hali iiko’ga yuborishga tayyor hujjat emas.':
        '${matchedResult.matched} / ${matchedResult.total} товаров совпадают по артикулу и единице. Это ещё не готовый к отправке в iiko документ.',
    'CSV nomi': 'Наименование в CSV',
    'Nomenklatura nomi': 'Наименование в номенклатуре',
    'CSV birlik': 'Ед. в CSV',
    'Nomenklatura birlik': 'Ед. в номенклатуре',
    'Holat': 'Статус',
    'Nomenklaturani qayta o‘qing.': 'Прочитайте номенклатуру заново.',
    'Ulandi. Ma’lumotlar yuklanmoqda…': 'Подключено. Загрузка данных…',
    'Ulanish yopildi.': 'Соединение закрыто.',
    'Omborni tanlang': 'Выберите склад',
    '${r.products} mahsulot, ${r.stores.length} ombor olindi.': 'Загружено: товаров — ${r.products}, складов — ${r.stores.length}.',
    'Avval CSV faylni xatosiz tekshiring.': 'Сначала проверьте CSV-файл без ошибок.',
    'Topilmadi': 'Не найден',
    'Bir nechta moslik': 'Несколько совпадений',
    'Birlik farqi yoki bo‘sh': 'Единица отличается или пуста',
    'iiko nomi': 'Наименование в iiko',
    'iiko birlik': 'Ед. в iiko',
    'Moslashtirishdagi xatolarni tuzating. Hujjat tayyorlanmadi.': 'Исправьте ошибки сопоставления. Документ не подготовлен.',
    ' (iiko standart vaqti)': ' (стандартное время iiko)',
    ' mahsulot. ': ' товаров. ',
    "'Kontragent: '": "'Контрагент: '",
    "' · Jami: '": "' · Итого: '",
    'Faqat CSV’dagi mahsulotlar kiritiladi.': 'В документ попадут только товары из CSV.',
    ' iiko ogohlantirish qaytardi.': ' iiko вернул предупреждение.',
    ' Natijani iiko’da tekshirmasdan qayta yubormang.': ' Не отправляйте повторно, не проверив результат в iiko.',
    'Kontragentni tanlang': 'Выберите контрагента',
    "${r.parties.length} kontragent olindi. ${$('documentType').value==='incoming'?'Yetkazib beruvchini':'Xaridorni'} tanlang.":
        "Загружено контрагентов: ${r.parties.length}. Выберите ${$('documentType').value==='incoming'?'поставщика':'покупателя'}.",
    'QQS CSV’dan olinadi. ': 'НДС берётся из CSV. ',
    'QQS o‘chirilgan: 0% yuboriladi. ': 'НДС отключён: отправляется 0%. ',
    'Narx va jami summa iiko’ga 0 qilib yuboriladi.': 'Цена и итоговая сумма отправляются в iiko как 0.',
    'Summa ustuni ixtiyoriy: tanlanmasa miqdor × narx + QQS hisoblanadi.': 'Столбец суммы необязателен: если не выбран, считается количество × цена + НДС.',
    'Avval iiko’ga kiring.': 'Сначала войдите в iiko.',
    'Avval faylni o‘qing, ustunlarni ko‘rsating va «Tekshirish»ni bosing. Xato bo‘lmasligi kerak.':
        'Сначала прочитайте файл, укажите столбцы и нажмите «Проверить». Ошибок быть не должно.',
}

# Messages from the server (errors, row checks, results).
MESSAGES = {
    'Yangilanish manzili ishonchli emas.': 'Адрес обновления не является доверенным.',
    'Yangilanish nazorat yig‘indisi (SHA-256) topilmadi.': 'Контрольная сумма обновления (SHA-256) не найдена.',
    'Yangilanish fayli juda katta.': 'Файл обновления слишком большой.',
    'Yuklangan fayl buzilgan (SHA-256 mos emas). Keyinroq qayta urinib ko‘ring.': 'Загруженный файл повреждён (SHA-256 не совпадает). Попробуйте позже.',
    'Avtomatik yangilanish faqat Windows .exe dasturida ishlaydi.': 'Автообновление работает только в Windows-программе .exe.',
    'Yangi versiya topilmadi. Dasturni qayta oching.': 'Новая версия не найдена. Перезапустите программу.',
    'Yangilanishni yuklab bo‘lmadi. Internetni tekshirib, qayta urinib ko‘ring.': 'Не удалось загрузить обновление. Проверьте интернет и повторите.',
    'Nom tuzatishlari noto‘g‘ri.': 'Неверные исправления наименований.',
    'Sozlamalar faylini o‘qib bo‘lmadi. Zaxira nusxasini tekshiring.': 'Не удалось прочитать файл настроек. Проверьте резервную копию.',
    'iiko ro‘yxatidan nomi va birligi bor mahsulotni tanlang.': 'Выберите товар с наименованием и единицей из списка iiko.',
    'Min/max uchun 0 yoki musbat son kiriting.': 'Для мин/макс введите ноль или положительное число.',
    'Minimal miqdor maksimal miqdordan katta bo‘lmasin.': 'Минимальное количество не должно превышать максимальное.',
    'Sozlamalardagi birlik o‘zgargan. Min/maxni qayta saqlang.': 'Единица в настройках изменилась. Сохраните мин/макс заново.',
    'Miqdor minimumdan kam': 'Количество ниже минимума',
    'Miqdor maksimumdan ko‘p': 'Количество выше максимума',

    'Excel faylining ochilgan hajmi juda katta.': 'Распакованный файл Excel слишком большой.',
    'Excel XLSX faylini tanlang.': 'Выберите файл Excel XLSX.',
    'Excel XLSX fayli buzilgan yoki parol bilan himoyalangan.': 'Файл Excel XLSX повреждён или защищён паролем.',
    'Excel faylida varaq topilmadi.': 'В файле Excel не найден лист.',
    'Excel varag‘ini tanlang.': 'Выберите лист Excel.',
    'Excel limiti: 50 000 qator va 256 ustun.': 'Лимит Excel: 50 000 строк и 256 столбцов.',
    'Excel varag‘ida kataklar juda ko‘p.': 'На листе Excel слишком много ячеек.',
    'CSV natijasi 10 MB dan katta.': 'Полученный CSV превышает 10 МБ.',
    'Excel XLSX faylini o‘qib bo‘lmadi.': 'Не удалось прочитать файл Excel XLSX.',
    'Excel soni noto‘g‘ri.': 'Некорректное число в Excel.',

    # importer
    'Fayl 10 MB dan katta.': 'Файл больше 10 МБ.',
    'Kodlashni qo‘lda tanlang.': 'Выберите кодировку вручную.',
    'Noma’lum kodlash.': 'Неизвестная кодировка.',
    'Matn CSV emas yoki kodlash noto‘g‘ri.': 'Это не CSV или кодировка неверна.',
    'Noma’lum ajratgich.': 'Неизвестный разделитель.',
    'Ko‘pi bilan 50 000 qator.': 'Не более 50 000 строк.',
    'CSV sintaksisi:': 'Синтаксис CSV:',
    'Miqdor bo‘sh — nol emas': 'Количество пустое — это не ноль',
    'Miqdor bo‘sh': 'Количество пустое',
    'Miqdor son emas': 'Количество не число',
    'Miqdor manfiy': 'Количество отрицательное',
    'Miqdor 0': 'Количество 0',
    'Noma’lum hujjat turi.': 'Неизвестный тип документа.',
    'Kasr belgisi noto‘g‘ri.': 'Неверный десятичный разделитель.',
    'Narx yoki QQS sozlamasi noto‘g‘ri.': 'Неверная настройка цены или НДС.',
    'Narx ustunini tanlang yoki “Narx va summa 0” rejimini yoqing.': 'Выберите столбец цены или включите режим «Цена и сумма 0».',
    'QQS ustunini tanlang yoki forma boshida QQSni o‘chiring.': 'Выберите столбец НДС или отключите НДС в начале формы.',
    'Boshlanish qatori noto‘g‘ri.': 'Неверная начальная строка.',
    'Miqdor va artikul yoki nom ustunini tanlang.': 'Выберите столбец количества и столбец артикула или наименования.',
    'Har bir maydon uchun alohida, mavjud ustunni tanlang.': 'Для каждого поля выберите отдельный существующий столбец.',
    'Qatorda ustun yetishmaydi': 'В строке не хватает столбцов',
    'Artikul yoki nom bo‘sh': 'Артикул или наименование пусты',
    'Miqdor noto‘g‘ri; minglik ajratgichsiz musbat son yoki 0 kiriting': 'Неверное количество; укажите положительное число или 0 без разделителя тысяч',
    'Narx va summa 0 rejimi tanlangan': 'Выбран режим «Цена и сумма 0»',
    'QQSsiz narx noto‘g‘ri yoki bo‘sh': 'Цена без НДС неверна или пуста',
    'QQSli summa noto‘g‘ri yoki bo‘sh': 'Сумма с НДС неверна или пуста',
    'QQS foizi noto‘g‘ri yoki bo‘sh': 'Ставка НДС неверна или пуста',
    'Nakladnoy miqdori noldan katta bo‘lishi kerak': 'Количество в накладной должно быть больше нуля',
    'QQS 0–100 oralig‘ida bo‘lishi kerak': 'НДС должен быть от 0 до 100',
    'Summa miqdor × QQSsiz narx + QQS ga teng emas (2 kasr)': 'Сумма не равна количество × цена без НДС + НДС (2 знака)',
    'Takroriy mahsulot, oldingi qator:': 'Повтор товара, предыдущая строка:',
    'Nom yoki birlikni nomenklatura bilan tekshiring': 'Сверьте наименование или единицу с номенклатурой',
    # matching
    'Nomenklatura uchun artikul va nom ustunlari kerak.': 'Для номенклатуры нужны столбцы артикула и наименования.',
    'Nomenklatura ustunlari noto‘g‘ri.': 'Неверные столбцы номенклатуры.',
    'Nomenklatura boshlanish qatori noto‘g‘ri.': 'Неверная начальная строка номенклатуры.',
    'Nomenklatura bo‘sh.': 'Номенклатура пуста.',
    'Lokal nomenklatura bilan solishtirish; server ID va API hali tekshirilmagan.': 'Сверка с локальной номенклатурой; ID сервера и API ещё не проверены.',
    # iiko
    'Yuborish jurnali uchun yozish mumkin bo‘lgan papka topilmadi.': 'Не найдена доступная для записи папка для журнала отправок.',
    'XML DTD qabul qilinmaydi.': 'XML DTD не принимается.',
    'XML bo‘lmagan yoki buzilgan': 'не XML или повреждённый',
    'Javob formatini tekshirish kerak.': 'Нужно проверить формат ответа.',
    'Avval server manzilini kiriting.': 'Сначала укажите адрес сервера.',
    'So‘rovda form va XML birga bo‘lishi mumkin emas.': 'В запросе не может быть одновременно form и XML.',
    'iiko javobi juda katta.': 'Ответ iiko слишком большой.',
    'Login/parol yoki sessiyani tekshiring.': 'Проверьте логин/пароль или сессию.',
    'API huquqlari yoki litsenziyani tekshiring.': 'Проверьте права API или лицензию.',
    'Server so‘rov usulini qabul qilmadi.': 'Сервер не принял метод запроса.',
    'Server so‘rovni bajarishda xato qaytardi.': 'Сервер вернул ошибку при выполнении запроса.',
    'iiko so‘rovni qabul qilmadi.': 'iiko не принял запрос.',
    'Server javobi:': 'Ответ сервера:',
    'yashirildi': 'скрыто',
    'TLS sertifikat tekshiruvi muvaffaqiyatsiz. Kompyuterning ishonchli sertifikatlarini tekshiring.': 'Проверка TLS-сертификата не прошла. Проверьте доверенные сертификаты компьютера.',
    'iiko server manzili DNS orqali topilmadi. Internet/VPN ulanishini tekshiring.': 'Адрес сервера iiko не найден через DNS. Проверьте интернет/VPN.',
    'iiko serveridan javob kutish vaqti tugadi.': 'Истекло время ожидания ответа от сервера iiko.',
    'iiko bilan tarmoq ulanishi o‘rnatilmadi.': 'Не удалось установить сетевое соединение с iiko.',
    'Qayta yuborishdan oldin hujjatni iiko’da tekshiring.': 'Перед повторной отправкой проверьте документ в iiko.',
    'Avval mavjud ulanishdan chiqing.': 'Сначала выйдите из текущего подключения.',
    'Server manzilini kiriting.': 'Укажите адрес сервера.',
    'Server manzili noto‘g‘ri. Masalan: https://kompaniya.iiko.it': 'Неверный адрес сервера. Например: https://kompaniya.iiko.it',
    'Login va parol kerak.': 'Нужны логин и пароль.',
    'iiko token formati kutilganidek emas.': 'Формат токена iiko не соответствует ожидаемому.',
    'Avval iiko’ga kiring.': 'Сначала войдите в iiko.',
    'Nomenklatura javobi kutilgan ro‘yxat formatida emas.': 'Ответ номенклатуры не в ожидаемом формате списка.',
    'Omborlar topilmadi yoki javob formati farq qiladi.': 'Склады не найдены или формат ответа отличается.',
    'Nakladnoy turini tanlang.': 'Выберите тип накладной.',
    'Avval iiko ma’lumotlarini oling.': 'Сначала загрузите данные iiko.',
    'Omborni tanlang.': 'Выберите склад.',
    'Hujjat sanasi va vaqtini kiriting.': 'Укажите дату и время документа.',
    'Hujjat raqami: 1–30 ta lotin harfi, son, - yoki _.': 'Номер документа: 1–30 латинских букв, цифр, - или _.',
    'Kontragentlarni oling va tanlang.': 'Загрузите и выберите контрагента.',
    'Hujjatni ko‘rib, yuborishni tasdiqlang.': 'Просмотрите документ и подтвердите отправку.',
    'Hujjatni qayta tayyorlang.': 'Подготовьте документ заново.',
    'Bu hujjat bilan yuborish urinishi bor. iiko’da natijani tekshiring; avtomatik takror yuborilmaydi.': 'С этим номером уже была попытка отправки. Проверьте результат в iiko; автоматически повторно не отправляется.',
    'Kutilmagan iiko javobi. Hujjatni iiko’da tekshiring.': 'Неожиданный ответ iiko. Проверьте документ в iiko.',
    'Hujjat iiko’da yaratildi (NEW).': 'Документ создан в iiko (NEW).',
    'iiko hujjatni rad etdi. XML javobini tekshiring.': 'iiko отклонил документ. Проверьте XML-ответ.',
    # server
    'Origin rad etildi': 'Origin отклонён',
    'So‘rov hajmi noto‘g‘ri': 'Неверный размер запроса',
    'Sahifani yangilang.': 'Обновите страницу.',
    'Noma’lum amal.': 'Неизвестное действие.',
}

# Messages with numbers or names inside.
PATTERNS = [
    (re.compile(r'Excel formulasi hisoblanmagan: (.+?)\. Excel’da qayta hisoblab saqlang\.'), r'Формула Excel не рассчитана: \1. Пересчитайте и сохраните файл в Excel.'),
    (re.compile(r'Excel katagida xato: (.+?)\.'), r'Ошибка в ячейке Excel: \1.'),

    (re.compile(r'iiko XML o‘rniga (.+?) javob qaytardi\.'), r'iiko вернул ответ \1 вместо XML.'),
    (re.compile(r'Nomenklatura (\d+)-satrida artikul yoki nom yo‘q\.'), r'В строке \1 номенклатуры нет артикула или наименования.'),
    (re.compile(r'(?<![\w‘’])bo‘sh(?![\w‘’])'), 'пустой'),
]

_WORD = r'[\w‘’]'


def _compile(table):
    keys = sorted(table, key=len, reverse=True)
    parts = []
    for k in keys:
        p = re.escape(k)
        if re.match(_WORD, k[0]): p = '(?<!' + _WORD + ')' + p
        if re.match(_WORD, k[-1]): p = p + '(?!' + _WORD + ')'
        parts.append(p)
    rx = re.compile('|'.join(parts))
    return lambda text: rx.sub(lambda m: table[m.group(0)], text)


_page = _compile(PAGE)
_messages = _compile(MESSAGES)


def page(html, lang):
    if lang != 'ru':
        return html
    # Translate everything except the style block, which holds no texts.
    start, end = html.find('<style>'), html.find('</style>')
    return _page(html[:start]) + html[start:end] + _page(html[end:])


def message(text, lang):
    if lang != 'ru' or not isinstance(text, str):
        return text
    text = _messages(text)
    for rx, repl in PATTERNS:
        text = rx.sub(repl, text)
    return text


TEXT_KEYS = ('error', 'errors', 'warnings', 'reason', 'message', 'note')


def result(obj, lang):
    """Translate the message fields of an API answer, leaving data (names, XML) as is."""
    if lang != 'ru':
        return obj
    if isinstance(obj, list):
        return [result(v, lang) for v in obj]
    if not isinstance(obj, dict):
        return obj
    out = {}
    for k, v in obj.items():
        if k in TEXT_KEYS:
            out[k] = [message(x, lang) for x in v] if isinstance(v, list) else message(v, lang)
        else:
            out[k] = result(v, lang)
    return out
