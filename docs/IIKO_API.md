# Tasdiqlangan iikoServer API — 2026-11-12
Rasmiy sahifalar brauzerda o‘qildi (sayt JavaScript talab qiladi).

- https://ru.iiko.help/articles/#!api-documentations/avtorizatsiya
  POST /resto/api/auth?login=...&pass=SHA1(password). Matn token; key cookie orqali uzatiladi. GET /resto/api/logout. Kirish litsenziya slotini egallaydi.
- https://ru.iiko.help/articles/#!api-documentations/elementy-nomenklatury
  GET /resto/api/v2/entities/products/list?includeDeleted=false. JSON ro‘yxat; id, num (artikul), name, mainUnit, deleted, type. B_EN huquqi talab qilinadi.
- https://ru.iiko.help/articles/#!api-documentations/korporatsii
  GET /resto/api/corporation/stores. XML corporateItemDto; omborlar.
- https://ru.iiko.help/articles/#!api-documentations/spravochniki
  GET /resto/api/v2/entities/list?rootType=MeasureUnit&includeDeleted=false. Birlik nomlarini ko‘rsatish uchun.
- https://ru.iiko.help/articles/#!api-documentations/zagruzka-inventarizatsii
  POST /resto/api/documents/import/incomingInventory, Content-Type application/xml.
  XML root document. Tartib: documentNumber, dateIncoming, useDefaultDocumentTime, status, storeId, comment, items/item/productId, amountContainer.
  status: NEW, PROCESSED, DELETED. Dastur faqat NEW (o‘tkazilmagan hujjat) yaratadi.
  Javob incomingInventoryValidationResult: valid, warning, documentNumber va items.

Import list metodi emas. HTTP 200 o‘zi muvaffaqiyat belgisi emas: valid tekshiriladi.
Server manzili dastur ishga tushganda kiritiladi (masalan https://kompaniya.iiko.it). Real ulanish foydalanuvchi lokal oynada kirgach tekshiriladi.

## Jonli server format tekshiruvi
2026-11-12: POST /auth Content-Type’siz 500 @FormParam xatosini qaytardi. application/x-www-form-urlencoded tanasi bilan parolsiz so‘rov 401 «Не указан логин» qaytardi. Login va SHA1 parol endi URL o‘rniga form tanasida yuboriladi. Haqiqiy login muvaffaqiyati foydalanuvchi bilan tekshiriladi.

## Nakladnoylar — 2026-11-13
Rasmiy sxemalar brauzerda tekshirildi:
- https://ru.iiko.help/articles/#!api-documentations/zagruzka-i-redaktirovanie-prikhodnoy-nakladnoy
  POST /resto/api/documents/import/incomingInvoice. XML document; items birinchi, dateIncoming dd.MM.yyyy; supplier GUID; defaultStore va item/store bir xil. amount asosiy birlikda; num majburiy. Dastur useDefaultDocumentTime=true va NEW yuboradi.
- https://ru.iiko.help/articles/#!api-documentations/~zagruzka-i-redaktirovanie-raskhodnoy-nakladnoy
  POST /resto/api/documents/import/outgoingInvoice. XML document; ISO dateIncoming, counteragentId, defaultStoreId. Ombor hujjatda berilganda item/storeId yuborilmaydi. price, amount, sum majburiy. NEW.
- Ikkala import javobi documentValidationResult; valid=true talab qilinadi.
- https://ru.iiko.help/articles/api-documentations/rabota-s-postavschikami
  GET /resto/api/suppliers — yetkazib beruvchilar.
- https://ru.iiko.help/articles/api-documentations/~rabota-s-dannymi-sotrudnikovv
  GET /resto/api/employees/search?client=true&includeDeleted=false — xaridorlar.

Dastlabki qo‘llab-quvvatlanadigan narxlash: asosiy birlikdagi QQSsiz narx, QQSli qator summasi, aniq QQS foizi. Chegirma va qadoq konversiyasi yo‘q. Summa = miqdor × narx × (1 + QQS/100), 2 kasrgacha ROUND_HALF_UP. Boshqa narxlashdagi CSV avval moslashtiriladi; bo‘sh QQS 0 deb taxmin qilinmaydi. Real serverda nakladnoy hali yuborilmagan.
