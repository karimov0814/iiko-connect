"""Server-scoped local product limits. No mutations of the iiko catalog."""
import json
import os
import re
import tempfile
from decimal import Decimal
from pathlib import Path

class ProductSettings:
    def __init__(self, path): self.path = Path(path)
    def _read(self):
        if not self.path.exists(): return {'version':1,'servers':{}}
        try:
            value=json.loads(self.path.read_text(encoding='utf-8'))
            if value.get('version')!=1 or not isinstance(value.get('servers'),dict): raise ValueError()
            return value
        except (ValueError, TypeError, AttributeError):
            raise ValueError('Sozlamalar faylini o‘qib bo‘lmadi. Zaxira nusxasini tekshiring.') from None
    def list(self, server): return list(self._read()['servers'].get(server,{}).values())
    def _write(self, data):
        self.path.parent.mkdir(parents=True,exist_ok=True)
        name=None
        try:
            with tempfile.NamedTemporaryFile(mode='w',encoding='utf-8',dir=self.path.parent,delete=False) as f:
                name=f.name;json.dump(data,f,ensure_ascii=False,indent=2);f.flush();os.fsync(f.fileno())
            os.replace(name,self.path)
        finally:
            if name and os.path.exists(name): os.unlink(name)
    def save(self, server, catalog, product_id, minimum, maximum):
        product=next((p for p in catalog if p['id']==product_id),None)
        if not product or not product.get('name') or not product.get('unit'):
            raise ValueError('iiko ro‘yxatidan nomi va birligi bor mahsulotni tanlang.')
        bounds=[]
        for raw in (minimum,maximum):
            raw=str(raw).strip().replace(',','.')
            if len(raw)>30 or not re.fullmatch(r'\d+(?:\.\d+)?',raw):
                raise ValueError('Min/max uchun 0 yoki musbat son kiriting.')
            bounds.append(Decimal(raw))
        if bounds[0]>bounds[1]: raise ValueError('Minimal miqdor maksimal miqdordan katta bo‘lmasin.')
        entry={k:product[k] for k in ('id','article','name','unit')}
        entry.update(minimum=format(bounds[0],'f'),maximum=format(bounds[1],'f'))
        data=self._read();data['servers'].setdefault(server,{})[product_id]=entry;self._write(data)
        return entry
    def delete(self, server, product_id):
        data=self._read();data['servers'].get(server,{}).pop(product_id,None);self._write(data)
    def annotate(self, server, matching):
        limits={p['id']:p for p in self.list(server)}
        for row in matching['rows']:
            row['limitWarnings']=[]
            product=row.get('catalog')
            setting=limits.get(product.get('id')) if product else None
            if not setting or row['status']!='matched':continue
            row['limits']=setting
            if setting['unit']!=product['unit']:
                row['limitWarnings'].append('Sozlamalardagi birlik o‘zgargan. Min/maxni qayta saqlang.')
                continue
            quantity=Decimal(row['source']['quantity'])
            if quantity<Decimal(setting['minimum']):row['limitWarnings'].append('Miqdor minimumdan kam')
            if quantity>Decimal(setting['maximum']):row['limitWarnings'].append('Miqdor maksimumdan ko‘p')
        matching['limitWarningRows']=sum(bool(r['limitWarnings']) for r in matching['rows'])
        return matching
