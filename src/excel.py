"""Read a selected XLSX sheet and produce UTF-8 CSV for the existing importer."""
import base64
import csv
import io
import re
import zipfile
from datetime import date, datetime, time
from decimal import Decimal
from openpyxl import load_workbook

LIMIT = 10 * 1024 * 1024

def cell_text(cell):
    value = cell.value
    if value is None: return ''
    if cell.data_type == 'e':
        raise ValueError(f'Excel katagida xato: {cell.coordinate} ({value}).')
    if isinstance(value, bool): return 'TRUE' if value else 'FALSE'
    if isinstance(value, (datetime, date, time)): return value.isoformat()
    if isinstance(value, (int, float, Decimal)):
        number = Decimal(str(value))
        if not number.is_finite(): raise ValueError('Excel soni noto‘g‘ri.')
        # Preserve identifiers formatted as 00000, without rounding real quantities.
        fmt = cell.number_format or ''
        if re.fullmatch(r'0+', fmt) and number >= 0 and number == number.to_integral_value():
            return str(int(number)).zfill(len(fmt))
        if '%' in fmt: number *= 100
        return format(number, 'f')
    return str(value)

def convert(data, sheet=None):
    if len(data) > LIMIT: raise ValueError('Fayl 10 MB dan katta.')
    try:
        with zipfile.ZipFile(io.BytesIO(data)) as archive:
            entries = archive.infolist()
            if len(entries) > 5000 or sum(e.file_size for e in entries) > 50 * 1024 * 1024:
                raise ValueError('Excel faylining ochilgan hajmi juda katta.')
            if '[Content_Types].xml' not in archive.namelist(): raise ValueError('Excel XLSX faylini tanlang.')
    except zipfile.BadZipFile:
        raise ValueError('Excel XLSX fayli buzilgan yoki parol bilan himoyalangan.') from None
    formulas = values = None
    try:
        formulas = load_workbook(io.BytesIO(data), read_only=True, data_only=False, keep_links=False)
        sheets = [s.title for s in formulas.worksheets]
        if not sheets: raise ValueError('Excel faylida varaq topilmadi.')
        if sheet is None and len(sheets) > 1: return {'sheets':sheets,'needsSheet':True}
        sheet = sheets[0] if sheet is None else sheet
        if sheet not in sheets: raise ValueError('Excel varag‘ini tanlang.')
        ws = formulas[sheet]
        if (ws.max_row or 0) > 50000 or (ws.max_column or 0) > 256:
            raise ValueError('Excel limiti: 50 000 qator va 256 ustun.')
        if (ws.max_row or 0) * (ws.max_column or 0) > 1000000:
            raise ValueError('Excel varag‘ida kataklar juda ko‘p.')
        values = load_workbook(io.BytesIO(data), read_only=True, data_only=True, keep_links=False)
        output = io.StringIO(newline='')
        writer = csv.writer(output, delimiter=';', lineterminator='\n')
        formula_count = 0
        for row_no, (original, cached) in enumerate(zip(ws.iter_rows(), values[sheet].iter_rows()), 1):
            if row_no > 50000 or len(original) > 256 or row_no * len(original) > 1000000:
                raise ValueError('Excel limiti: 50 000 qator va 256 ustun.')
            row = []
            for source, cell in zip(original, cached):
                if source.data_type == 'f':
                    formula_count += 1
                    if cell.value is None:
                        raise ValueError(f'Excel formulasi hisoblanmagan: {source.coordinate}. Excel’da qayta hisoblab saqlang.')
                row.append(cell_text(cell))
            writer.writerow(row)
            if output.tell() > LIMIT: raise ValueError('CSV natijasi 10 MB dan katta.')
        csv_data = output.getvalue().encode('utf-8-sig')
        if len(csv_data) > LIMIT: raise ValueError('CSV natijasi 10 MB dan katta.')
        return {'sheets':sheets,'sheet':sheet,'needsSheet':False,'csv':base64.b64encode(csv_data).decode(),
                'encoding':'utf-8-sig','delimiter':';','formulaCount':formula_count}
    except (KeyError, zipfile.BadZipFile, OSError) as exc:
        raise ValueError('Excel XLSX faylini o‘qib bo‘lmadi.') from exc
    finally:
        if formulas: formulas.close()
        if values: values.close()
