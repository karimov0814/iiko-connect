"""Inspect the supplied inventory CSV without connecting to iiko."""
import argparse
import csv
import json
from decimal import Decimal, InvalidOperation
from pathlib import Path


def inspect(path):
    rows = list(csv.reader(path.read_text(encoding='utf-8-sig').splitlines(), delimiter=';'))
    products, errors, seen = [], [], set()
    for line, cells in enumerate(rows, 1):
        if not cells or not cells[0].strip().isdigit():
            continue
        if len(cells) != 5:
            errors.append({'line': line, 'error': 'Expected 5 columns'})
            continue
        position, article, name, unit, amount = [v.strip() for v in cells]
        issues = []
        if not article:
            issues.append('Missing article')
        if article in seen:
            issues.append('Duplicate article')
        seen.add(article)
        if not amount:
            issues.append('Missing counted quantity; blank is not zero')
        else:
            try:
                number = Decimal(amount.replace(',', '.'))
                if not number.is_finite() or number < 0:
                    issues.append('Quantity must be finite and nonnegative')
            except InvalidOperation:
                issues.append('Invalid quantity')
        if '_' in name or '_' in unit:
            issues.append('Name/unit contains underscores; resolve using verified nomenclature')
        products.append(dict(line=line, article=article, name=name, unit=unit, quantity=amount, issues=issues))
    if not products:
        errors.append({'error': 'No product rows found'})
    return dict(file=path.name, count=len(products), ready=False,
                api_status='Import endpoint not yet verified; no network requests made',
                errors=errors, products=products)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('csv', type=Path)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    result = inspect(args.csv)
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(f"Products: {result['count']}; rows with issues: {sum(bool(p['issues']) for p in result['products'])}; ready: False")
