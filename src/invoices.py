"""Invoice XML based on the official iiko incoming/outgoing invoice schemas."""
from decimal import Decimal, ROUND_HALF_UP
from datetime import datetime
import xml.etree.ElementTree as ET

KINDS = {
    'inventory': ('incomingInventory', 'incomingInventoryValidationResult'),
    'incoming': ('incomingInvoice', 'documentValidationResult'),
    'outgoing': ('outgoingInvoice', 'documentValidationResult'),
}

def money(value):
    return format(value.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP), 'f')

def invoice_xml(kind, matching, metadata, store, number, party):
    root = ET.Element('document')
    def fields(parent, pairs):
        for key, value in pairs:
            ET.SubElement(parent, key).text = str(value)
    date = datetime.strptime(metadata['date'], '%Y-%m-%dT%H:%M')
    if kind == 'incoming':
        items = ET.SubElement(root, 'items')
        fields(root, [('comment',metadata.get('comment','')[:1000]),
                      ('dateIncoming',date.strftime('%d.%m.%Y')),('defaultStore',store['id']),
                      ('supplier',party['id']),('useDefaultDocumentTime','true'),('status','NEW'),
                      ('incomingDocumentNumber',metadata.get('externalNumber','')[:100])])
    else:
        fields(root, [('dateIncoming',metadata['date']+':00'),
                      ('useDefaultDocumentTime','false'),('status','NEW'),('defaultStoreId',store['id']),
                      ('counteragentId',party['id']),('comment',metadata.get('comment','')[:1000])])
        items = ET.SubElement(root, 'items')
    for index, row in enumerate(matching['rows'], 1):
        source, product = row['source'], row['catalog']
        item = ET.SubElement(items, 'item')
        vat_sum = money(Decimal(source['quantity']) * Decimal(source['price']) * Decimal(source['vat']) / 100)
        if kind == 'incoming':
            fields(item, [('amount',source['quantity']),('product',product['id']),('num',index)])
            if product.get('unitId'): fields(item, [('amountUnit',product['unitId'])])
            fields(item, [('sum',source['total']),('vatPercent',source['vat']),('vatSum',vat_sum),
                          ('price',source['price']),('store',store['id']),('actualAmount',source['quantity'])])
        else:
            fields(item, [('productId',product['id']),('price',source['price']),('amount',source['quantity']),
                          ('sum',source['total']),('vatPercent',source['vat']),('vatSum',vat_sum)])
    return ET.tostring(root, encoding='utf-8', xml_declaration=True)
