import csv
import io
import re
from collections import Counter
from decimal import Decimal, InvalidOperation

ENCODINGS = ('utf-8-sig', 'utf-16', 'cp1251', 'cp1252')

def parse(data, encoding='auto', delimiter='auto'):
    if len(data) > 10 * 1024 * 1024:
        raise ValueError('Fayl 10 MB dan katta.')
    if encoding == 'auto':
        candidates = ('utf-16',) if data[:2] in (b'\xff\xfe', b'\xfe\xff') else ('utf-8-sig', 'cp1251')
        for encoding in candidates:
            try:
                text = data.decode(encoding)
                break
            except UnicodeError:
                continue
        else:
            raise ValueError('Kodlashni qo‘lda tanlang.')
    else:
        if encoding not in ENCODINGS:
            raise ValueError('Noma’lum kodlash.')
        text = data.decode(encoding)
    if '\x00' in text:
        raise ValueError('Matn CSV emas yoki kodlash noto‘g‘ri.')
    if delimiter == 'auto':
        scores = {}
        for sep in (';', ',', '\t', '|'):
            try:
                sample = list(csv.reader(io.StringIO(text[:100000]), delimiter=sep))
                widths = Counter(len(r) for r in sample if len(r) > 1)
                scores[sep] = max((n * w for w, n in widths.items()), default=0)
            except csv.Error:
                scores[sep] = 0
        delimiter = max(scores, key=scores.get)
    if delimiter not in (';', ',', '\t', '|'):
        raise ValueError('Noma’lum ajratgich.')
    reader = csv.reader(io.StringIO(text, newline=''), delimiter=delimiter, strict=True)
    rows = []
    try:
        for row in reader:
            rows.append({'line': reader.line_num, 'cells': row})
            if len(rows) > 50000:
                raise ValueError('Ko‘pi bilan 50 000 qator.')
    except csv.Error as e:
        raise ValueError(f'CSV sintaksisi: {e}')
    return {'encoding': encoding, 'delimiter': delimiter, 'rows': rows, 'columns': max((len(r['cells']) for r in rows), default=0)}

def quantity_problem(raw, decimal, keep_zero=False):
    """Why a row is dropped by the "remove bad quantities" option, or None if it stays.
    Inventory keeps 0: a counted zero balance is real data."""
    if not raw:
        return 'Miqdor bo‘sh'
    if not re.fullmatch(r'[+-]?\d+(?:' + re.escape(decimal) + r'\d+)?', raw):
        return 'Miqdor son emas'
    value = Decimal(raw.replace(decimal, '.'))
    if value == 0:
        return None if keep_zero else 'Miqdor 0'
    if value < 0:
        return 'Miqdor manfiy'
    return None

def validate(parsed, mapping, start=1, decimal='.', document_type='inventory', options=None):
    from src.invoices import KINDS, money
    if document_type not in KINDS: raise ValueError('Noma’lum hujjat turi.')
    if decimal not in ('.', ','): raise ValueError('Kasr belgisi noto‘g‘ri.')
    options = options or {}
    vat_enabled = options.get('vatEnabled', True)
    price_mode = options.get('priceMode', 'csv')
    drop_bad = options.get('dropBadQuantity', False)
    if type(vat_enabled) is not bool or type(drop_bad) is not bool or price_mode not in ('csv','zero'):
        raise ValueError('Narx yoki QQS sozlamasi noto‘g‘ri.')
    mapping = dict(mapping)
    if document_type != 'inventory':
        if not vat_enabled: mapping.pop('vat', None)
        if price_mode == 'zero':
            mapping.pop('price', None)
            mapping.pop('total', None)
        if price_mode == 'csv' and mapping.get('price') is None:
            raise ValueError('Narx ustunini tanlang yoki “Narx va summa 0” rejimini yoqing.')
        if vat_enabled and mapping.get('vat') is None:
            raise ValueError('QQS ustunini tanlang yoki forma boshida QQSni o‘chiring.')
    rows = parsed['rows']
    if start < 1 or start > len(rows):
        raise ValueError('Boshlanish qatori noto‘g‘ri.')
    if mapping.get('quantity') is None or all(mapping.get(k) is None for k in ('article', 'name')):
        raise ValueError('Miqdor va artikul yoki nom ustunini tanlang.')
    selected = [v for v in mapping.values() if v is not None]
    if len(set(selected)) != len(selected) or any(type(v) is not int or v < 0 or v >= parsed['columns'] for v in selected):
        raise ValueError('Har bir maydon uchun alohida, mavjud ustunni tanlang.')
    products, seen, skipped = [], {}, []
    for row in rows[start-1:]:
        cells = row['cells']
        if not any(c.strip() for c in cells):
            continue
        item = {k: (cells[v] if k == 'name' else cells[v].strip()) if v is not None and v < len(cells) else '' for k,v in mapping.items()}
        if drop_bad:
            reason = quantity_problem(item.get('quantity', ''), decimal, document_type == 'inventory')
            if not reason and item.get('quantity', '')[:1] in '+-':
                item['quantity'] = item['quantity'][1:]  # kept zero written as +0 / -0
            if reason:
                skipped.append({'line': row['line'], 'article': item.get('article', ''), 'name': item.get('name', ''), 'quantity': item.get('quantity', ''), 'reason': reason})
                continue
        errors, warnings = [], []
        if any(v >= len(cells) for v in selected):
            errors.append('Qatorda ustun yetishmaydi')
        if not item.get('article') and not item.get('name'):
            errors.append('Artikul yoki nom bo‘sh')
        raw = item.get('quantity', '')
        pattern = r'\d+(?:' + re.escape(decimal) + r'\d+)?'
        if not raw:
            errors.append('Miqdor bo‘sh — nol emas')
        elif not re.fullmatch(pattern, raw):
            errors.append('Miqdor noto‘g‘ri; minglik ajratgichsiz musbat son yoki 0 kiriting')
        else:
            item['quantity'] = format(Decimal(raw.replace(decimal, '.')), 'f')
        if document_type != 'inventory':
            if not vat_enabled: item['vat'] = '0'
            if price_mode == 'zero':
                item['price'] = item['total'] = '0'
                warnings.append('Narx va summa 0 rejimi tanlangan')
            for field, label in [('price','QQSsiz narx'),('total','QQSli summa'),('vat','QQS foizi')]:
                if field == 'total' and mapping.get('total') is None: continue
                raw = item.get(field, '')
                if not re.fullmatch(pattern, raw):
                    errors.append(label + ' noto‘g‘ri yoki bo‘sh')
                else:
                    item[field] = format(Decimal(raw.replace(decimal, '.')), 'f')
            if not errors:
                if mapping.get('total') is None:
                    item['total'] = money(Decimal(item['quantity']) * Decimal(item['price']) * (1 + Decimal(item['vat']) / 100))
                quantity, price, total, vat = (Decimal(item[k]) for k in ('quantity','price','total','vat'))
                if quantity <= 0: errors.append('Nakladnoy miqdori noldan katta bo‘lishi kerak')
                if vat > 100: errors.append('QQS 0–100 oralig‘ida bo‘lishi kerak')
                if total != Decimal(money(quantity * price * (1 + vat / 100))):
                    errors.append('Summa miqdor × QQSsiz narx + QQS ga teng emas (2 kasr)')
        key = item.get('article') or item.get('name', '').casefold()
        if key and key in seen:
            errors.append(f'Takroriy mahsulot, oldingi qator: {seen[key]}')
        elif key:
            seen[key] = row['line']
        if '_' in item.get('name', '') or '_' in item.get('unit', ''):
            warnings.append('Nom yoki birlikni nomenklatura bilan tekshiring')
        products.append({**item, 'line': row['line'], 'errors': errors, 'warnings': warnings})
    return {'products': products, 'skipped': skipped, 'errorRows': sum(bool(p['errors']) for p in products), 'valid': bool(products) and not any(p['errors'] for p in products), 'iikoReady': False}
