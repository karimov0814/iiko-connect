import hashlib
import html
import ssl
import sys
import socket
import truststore
import json
import re
import threading
import urllib.request
import urllib.parse
import urllib.error
import xml.etree.ElementTree as ET
from datetime import datetime
from pathlib import Path
from uuid import UUID, uuid4
from src.matching import match
from src.settings import ProductSettings
from src.invoices import KINDS, invoice_xml, money
from decimal import Decimal

DEFAULT_ROOT = 'https://kompaniya.iiko.it'
BASE = DEFAULT_ROOT + '/resto/api'
def data_dir():
    """Project folder when run from source; next to the .exe (or the user profile if read-only) when frozen."""
    if not getattr(sys,'frozen',False):
        return Path(__file__).resolve().parents[1]
    import os, tempfile
    for base in (Path(sys.executable).parent, Path(os.environ.get('LOCALAPPDATA') or Path.home())/'iiko_connect'):
        try:
            (base/'reports').mkdir(parents=True, exist_ok=True)
            tempfile.TemporaryFile(dir=base/'reports').close()
            return base
        except OSError:
            continue
    raise ValueError('Yuborish jurnali uchun yozish mumkin bo‘lgan papka topilmadi.')

class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None

def xml_root(data):
    if b'<!DOCTYPE' in data.upper() or b'<!ENTITY' in data.upper():
        raise ValueError('XML DTD qabul qilinmaydi.')
    try:
        root = ET.fromstring(data)
    except ET.ParseError:
        kind = 'JSON' if data.lstrip().startswith((b'{',b'[')) else 'bo‘sh' if not data.strip() else 'XML bo‘lmagan yoki buzilgan'
        raise ValueError(f'iiko XML o‘rniga {kind} javob qaytardi. Javob formatini tekshirish kerak.') from None
    for node in root.iter():
        node.tag = node.tag.split('}')[-1]
    return root

class Client:
    def __init__(self):
        self.root = DEFAULT_ROOT
        self.token = None
        self.catalog = []
        self.stores = []
        self.parties = {}
        self.drafts = {}
        self.lock = threading.Lock()
    def request(self, path, method='GET', query=None, body=None, form=None):
        if not self.root: raise ValueError('Avval server manzilini kiriting.')
        url = self.root + '/resto/api' + path + ('?' + urllib.parse.urlencode(query) if query else '')
        # Negotiate the format that the endpoint parser actually expects.
        accept = 'application/json' if path.startswith('/v2/') else ('text/plain' if path in ('/auth','/logout') else 'application/xml')
        headers = {'Accept': accept}
        if self.token:
            headers['Cookie'] = 'key=' + self.token
        if body is not None:
            headers['Content-Type'] = 'application/xml; charset=utf-8'
        if form is not None:
            if body is not None:
                raise ValueError('So‘rovda form va XML birga bo‘lishi mumkin emas.')
            body = urllib.parse.urlencode(form).encode('utf-8')
            headers['Content-Type'] = 'application/x-www-form-urlencoded'
        req = urllib.request.Request(url, data=body, headers=headers, method=method)
        try:
            with urllib.request.build_opener(NoRedirect, urllib.request.HTTPSHandler(context=truststore.SSLContext(ssl.PROTOCOL_TLS_CLIENT))).open(req, timeout=45) as response:
                data = response.read(20 * 1024 * 1024 + 1)
                if len(data) > 20 * 1024 * 1024:
                    raise ValueError('iiko javobi juda katta.')
                return data
        except urllib.error.HTTPError as e:
            detail = e.read(8192).decode('utf-8', errors='replace')
            # Redact credentials before returning any server diagnostic to the UI.
            for secret in [self.token, *(form or {}).values(), *(query or {}).values()]:
                if secret:
                    for variant in (str(secret), urllib.parse.quote(str(secret)), urllib.parse.quote_plus(str(secret)), html.escape(str(secret))):
                        detail = detail.replace(variant, '[yashirildi]')
            detail = re.sub(r"(?i)(pass(?:word)?|token|key)([\s:=]+)[^\s&<>,;]+", r"\1=[yashirildi]", detail)
            detail = re.sub(r'<[^>]*>', ' ', detail)
            detail = ' '.join(html.unescape(detail).split())[:900]
            hints = {401:'Login/parol yoki sessiyani tekshiring.',403:'API huquqlari yoki litsenziyani tekshiring.',405:'Server so‘rov usulini qabul qilmadi.',500:'Server so‘rovni bajarishda xato qaytardi.'}
            message = f'iiko HTTP {e.code}. ' + hints.get(e.code, 'iiko so‘rovni qabul qilmadi.')
            if detail: message += ' Server javobi: ' + detail
            raise ValueError(message) from None
        except (OSError, urllib.error.URLError) as e:
            reason = getattr(e, 'reason', e)
            if isinstance(reason, ssl.SSLCertVerificationError):
                message = 'TLS sertifikat tekshiruvi muvaffaqiyatsiz. Kompyuterning ishonchli sertifikatlarini tekshiring.'
            elif isinstance(reason, socket.gaierror):
                message = 'iiko server manzili DNS orqali topilmadi. Internet/VPN ulanishini tekshiring.'
            elif isinstance(reason, (TimeoutError, socket.timeout)):
                message = 'iiko serveridan javob kutish vaqti tugadi.'
            else:
                message = 'iiko bilan tarmoq ulanishi o‘rnatilmadi.'
            if path.startswith('/documents/import/'):
                message += ' Qayta yuborishdan oldin hujjatni iiko’da tekshiring.'
            raise ValueError(message) from None
    def set_server(self, url):
        if self.token:
            raise ValueError('Avval mavjud ulanishdan chiqing.')
        url = (url or '').strip()
        if not url: raise ValueError('Server manzilini kiriting.')
        if '://' not in url: url = 'https://' + url
        bad = ValueError('Server manzili noto‘g‘ri. Masalan: https://kompaniya.iiko.it')
        try:
            u = urllib.parse.urlsplit(url); port = u.port
        except ValueError:
            raise bad from None
        if u.scheme != 'https' or not u.hostname or u.username or u.password or u.query or u.fragment or u.path.strip('/') not in ('', 'resto', 'resto/api'):
            raise bad
        self.root = f'https://{u.hostname}' + (f':{port}' if port else '')
        self.catalog, self.stores, self.drafts, self.parties = [], [], {}, {}
        return self.root
    def login(self, login, password):
        if not self.root: raise ValueError('Avval server manzilini kiriting.')
        if self.token:
            raise ValueError('Avval mavjud ulanishdan chiqing.')
        if not login or not password:
            raise ValueError('Login va parol kerak.')
        token = self.request('/auth', 'POST', form={'login':login.strip(), 'pass':hashlib.sha1(password.encode()).hexdigest()}).decode().strip()
        try:
            UUID(token)
        except ValueError:
            raise ValueError('iiko token formati kutilganidek emas.') from None
        self.token = token
    def logout(self):
        try:
            if self.token:
                self.request('/logout')
        except ValueError as e:
            # Token already expired on iiko side: still clear the local session.
            if 'HTTP 401' not in str(e):
                raise
        finally:
            self.token = None
            self.catalog, self.stores, self.drafts = [], [], {}
            self.parties = {}
    def sync(self):
        if not self.token:
            raise ValueError('Avval iiko’ga kiring.')
        products = json.loads(self.request('/v2/entities/products/list',query={'includeDeleted':'false'}))
        units = json.loads(self.request('/v2/entities/list',query={'rootType':'MeasureUnit','includeDeleted':'false'}))
        if not isinstance(products,list) or not isinstance(units,list):
            raise ValueError('Nomenklatura javobi kutilgan ro‘yxat formatida emas.')
        unit_names = {u['id']:u.get('name','') for u in units if not u.get('deleted')}
        catalog = [dict(id=p['id'],article=p.get('num') or '',name=p.get('name') or '',unit=unit_names.get(p.get('mainUnit'),''),unitId=p.get('mainUnit')) for p in products if not p.get('deleted') and p.get('type') in ('GOODS','DISH','PREPARED','MODIFIER') and not p.get('notInStoreMovement')]
        root = xml_root(self.request('/corporation/stores'))
        # Parent (department) names are used to tell apart stores that share the same name.
        names = {}
        def remember(tree):
            for n in tree.iter('corporateItemDto'):
                if n.findtext('id'): names[n.findtext('id')] = n.findtext('name','')
        remember(root)
        try:
            remember(xml_root(self.request('/corporation/departments')))
        except ValueError:
            pass
        stores = []
        for node in root.iter('corporateItemDto'):
            if node.findtext('deleted','false') == 'true': continue
            ident = node.findtext('id')
            if not ident: continue
            name = node.findtext('name','')
            parent = names.get(node.findtext('parentId',''),'').strip()
            if parent and parent != name and parent not in name:
                name = f'{parent}: {name}'
            stores.append(dict(id=ident,name=name,code=node.findtext('code','')))
        counts = {}
        for st in stores: counts[st['name']] = counts.get(st['name'],0) + 1
        for st in stores:
            if counts[st['name']] > 1 and not st['code']:
                st['name'] += f" [{st['id'][:8]}]"
        if not stores:
            raise ValueError('Omborlar topilmadi yoki javob formati farq qiladi.')
        self.catalog, self.stores, self.drafts = catalog, stores, {}
        return {'products':len(catalog),'stores':stores}
    def counterparties(self, kind):
        if not self.token: raise ValueError('Avval iiko’ga kiring.')
        if kind not in ('incoming','outgoing'): raise ValueError('Nakladnoy turini tanlang.')
        def read(raw):
            found = []
            for node in xml_root(raw).iter('employee'):
                if node.findtext('deleted','false') == 'true': continue
                ident = node.findtext('id')
                if ident: found.append({'id':ident,'name':node.findtext('name',''),'code':node.findtext('code','')})
            return found
        if kind == 'incoming':
            parties = read(self.request('/suppliers'))
        else:
            # Buyers are flagged clients; if none are flagged, use the general counterparty catalog.
            parties = read(self.request('/employees/search', query={'client':'true','includeDeleted':'false'}))
            if not parties:
                parties = read(self.request('/suppliers'))
        self.parties[kind] = parties
        self.drafts = {}
        return {'parties':parties}
    def preview(self, inventory, metadata, name_fixes=None):
        self.drafts = {}
        kind = metadata.get('type','inventory')
        if kind not in KINDS: raise ValueError('Noma’lum hujjat turi.')
        if not self.token or not self.catalog:
            raise ValueError('Avval iiko ma’lumotlarini oling.')
        matching = match(inventory, self.catalog, name_fixes)
        ProductSettings(data_dir()/'reports'/'product-settings.json').annotate(self.root, matching)
        if matching['matched'] != matching['total'] or not inventory['valid']:
            return {'ready':False,'matching':matching}
        store = next((s for s in self.stores if s['id']==metadata.get('storeId')),None)
        if not store: raise ValueError('Omborni tanlang.')
        date = metadata.get('date','')
        try: datetime.strptime(date, '%Y-%m-%dT%H:%M')
        except ValueError: raise ValueError('Hujjat sanasi va vaqtini kiriting.')
        number = ''  # The server assigns the document number.
        root = ET.Element('document')
        for key,value in [('dateIncoming',date+':00'),('useDefaultDocumentTime','false'),('status','NEW'),('storeId',store['id']),('comment',metadata.get('comment','')[:1000])]:
            ET.SubElement(root,key).text=value
        items=ET.SubElement(root,'items')
        for r in matching['rows']:
            item=ET.SubElement(items,'item')
            ET.SubElement(item,'productId').text=r['catalog']['id']
            ET.SubElement(item,'amountContainer').text=r['source']['quantity']
        xml=ET.tostring(root,encoding='utf-8',xml_declaration=True)
        party = None
        if kind != 'inventory':
            party = next((p for p in self.parties.get(kind,[]) if p['id']==metadata.get('partyId')),None)
            if not party: raise ValueError('Kontragentlarni oling va tanlang.')
            xml = invoice_xml(kind, matching, metadata, store, number, party)
        draft={'kind':kind,'party':party,'total':money(sum((Decimal(r['source']['total']) for r in matching['rows']),Decimal(0))) if kind != 'inventory' else None,'id':str(uuid4()),'xml':xml.decode(),'store':store,'number':number,'date':date,'status':'NEW','matching':matching,'ready':True}
        self.drafts={draft['id']:draft}
        return draft
    def submit(self, draft_id, confirm):
        with self.lock:
            if confirm is not True: raise ValueError('Hujjatni ko‘rib, yuborishni tasdiqlang.')
            draft=self.drafts.get(draft_id)
            if not draft or not self.token: raise ValueError('Hujjatni qayta tayyorlang.')
            ledger=data_dir()/'reports'/'submissions.jsonl'
            ledger.parent.mkdir(exist_ok=True)
            records=[json.loads(line) for line in ledger.read_text(encoding='utf-8').splitlines()] if ledger.exists() else []
            fingerprint = hashlib.sha256(draft['xml'].encode('utf-8')).hexdigest()
            if any(r.get('fingerprint')==fingerprint and r.get('kind','inventory')==draft['kind'] and r.get('server',self.root)==self.root for r in records):
                raise ValueError('Bu hujjat bilan yuborish urinishi bor. iiko’da natijani tekshiring; avtomatik takror yuborilmaydi.')
            assigned_number = ''
            def record(status):
                with ledger.open('a', encoding='utf-8') as f: f.write(json.dumps({'server':self.root,'kind':draft['kind'],'number':assigned_number,'fingerprint':fingerprint,'draftId':draft_id,'status':status,'time':datetime.now().isoformat()})+'\n')
            record('attempted')
            self.drafts={}
            try:
                endpoint, response_root = KINDS[draft['kind']]
                raw=self.request('/documents/import/'+endpoint,'POST',body=draft['xml'].encode())
                root=xml_root(raw)
                if root.tag!=response_root:raise ValueError('Kutilmagan iiko javobi. Hujjatni iiko’da tekshiring.')
                valid=root.findtext('valid')=='true'
                assigned_number = root.findtext('documentNumber') or ''
                record('accepted' if valid else 'rejected')
                return {'success':valid,'warning':root.findtext('warning')=='true','number':assigned_number,'responseXml':raw.decode('utf-8'),'message':'Hujjat iiko’da yaratildi (NEW).' if valid else 'iiko hujjatni rad etdi. XML javobini tekshiring.'}
            except Exception:
                record('unknown');raise
