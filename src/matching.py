"""Match a validated import against an explicitly supplied local catalog."""
from collections import defaultdict

def read_catalog(parsed, mapping, start):
    if mapping.get('article') is None or mapping.get('name') is None:
        raise ValueError('Nomenklatura uchun artikul va nom ustunlari kerak.')
    selected = [v for v in mapping.values() if v is not None]
    if len(set(selected)) != len(selected) or any(type(v) is not int or v < 0 or v >= parsed['columns'] for v in selected):
        raise ValueError('Nomenklatura ustunlari noto‘g‘ri.')
    if not 1 <= start <= len(parsed['rows']):
        raise ValueError('Nomenklatura boshlanish qatori noto‘g‘ri.')
    result = []
    for row in parsed['rows'][start-1:]:
        cells = row['cells']
        if not any(c.strip() for c in cells):
            continue
        item = {k: (cells[v] if k == 'name' else cells[v].strip()) if v is not None and v < len(cells) else '' for k,v in mapping.items()}
        if not item.get('article') or not item.get('name'):
            raise ValueError(f"Nomenklatura {row['line']}-satrida artikul yoki nom yo‘q.")
        result.append(item)
    if not result:
        raise ValueError('Nomenklatura bo‘sh.')
    return result

def clean_name_fixes(raw):
    """User-approved renames: {CSV line: iiko name}. Only applied when the name equals the iiko name of the matched product."""
    if not raw: return {}
    if not isinstance(raw, dict) or len(raw) > 50000:
        raise ValueError('Nom tuzatishlari noto‘g‘ri.')
    fixes = {}
    for line, name in raw.items():
        if not str(line).isdigit() or not isinstance(name, str) or len(name) > 1000:
            raise ValueError('Nom tuzatishlari noto‘g‘ri.')
        fixes[str(int(line))] = name
    return fixes

def match(inventory, catalog, name_fixes=None):
    name_fixes = clean_name_fixes(name_fixes)
    by_article = defaultdict(list)
    for p in catalog:
        by_article[p['article']].append(p)
    rows = []
    for item in inventory['products']:
        candidates = by_article.get(item.get('article', ''), [])
        status, matched = 'not_found', None
        if item['errors']:
            status = 'invalid'
        elif len(candidates) > 1:
            status = 'ambiguous'
        elif len(candidates) == 1:
            matched = candidates[0]
            a, b = item.get('unit', '').casefold(), matched.get('unit', '').casefold()
            fixed = bool(item.get('name')) and bool(matched.get('name')) and name_fixes.get(str(item.get('line'))) == matched.get('name')
            if not fixed and (not item.get('name') or item['name'] != matched.get('name')):
                status = 'name_mismatch'
            else:
                status = 'matched' if a and b and a == b else 'unit_review'
        row = {'source': item, 'catalog': matched, 'status': status, 'candidateCount': len(candidates)}
        if matched and status != 'name_mismatch' and item.get('name') != matched.get('name'):
            row['nameFixed'] = True
        rows.append(row)
    return {'rows': rows, 'matched': sum(r['status'] == 'matched' for r in rows),
            'total': len(rows), 'iikoReady': False, 'source': 'local_catalog',
            'note': 'Lokal nomenklatura bilan solishtirish; server ID va API hali tekshirilmagan.'}
