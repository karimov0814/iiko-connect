import base64
import io
import unittest
import zipfile
from xml.sax.saxutils import escape
from src.excel import convert
from src.importer import parse

# Minimal XLSX fixture: formulas and their cached values are explicit in XML.
def workbook(rows, second=False, dimension='A1:D3'):
    out=io.BytesIO()
    with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED) as z:
        z.writestr('[Content_Types].xml','<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/><Override PartName="/xl/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.styles+xml"/></Types>')
        z.writestr('_rels/.rels','<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/></Relationships>')
        sheets=[('Mahsulotlar',rows)]+([('Ikkinchi','<row r="1"><c r="A1" t="inlineStr"><is><t>Boshqa varaq</t></is></c></row>')] if second else [])
        z.writestr('xl/workbook.xml','<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"><sheets>'+''.join(f'<sheet name="{name}" sheetId="{i}" r:id="rId{i}"/>' for i,(name,_) in enumerate(sheets,1))+'</sheets></workbook>')
        z.writestr('xl/_rels/workbook.xml.rels','<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'+''.join(f'<Relationship Id="rId{i}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet{i}.xml"/>' for i in range(1,len(sheets)+1))+'<Relationship Id="styles" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/></Relationships>')
        z.writestr('xl/styles.xml','<styleSheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"><numFmts count="1"><numFmt numFmtId="164" formatCode="00000"/></numFmts><fonts count="1"><font/></fonts><fills count="1"><fill><patternFill patternType="none"/></fill></fills><borders count="1"><border/></borders><cellStyleXfs count="1"><xf/></cellStyleXfs><cellXfs count="2"><xf numFmtId="0"/><xf numFmtId="164"/></cellXfs><cellStyles count="1"><cellStyle name="Normal" xfId="0" builtinId="0"/></cellStyles></styleSheet>')
        for i,(_,content) in enumerate(sheets,1):
            z.writestr(f'xl/worksheets/sheet{i}.xml',f'<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"><dimension ref="{dimension}"/><sheetData>{content}</sheetData></worksheet>')
    return out.getvalue()

class ExcelTests(unittest.TestCase):
    def rows(self, result):return parse(base64.b64decode(result['csv']),'utf-8-sig',';')['rows']
    def test_names_numbers_zeros_blanks(self):
        x=workbook('<row r="1"><c r="A1" t="inlineStr"><is><t>001</t></is></c><c r="B1" t="inlineStr"><is><t>Соус; &quot;A&quot;\n1 кг</t></is></c><c r="D1"><v>1.25</v></c></row><row r="2"><c r="A2" s="1"><v>12</v></c><c r="D2"><v>0</v></c></row>')
        rows=self.rows(convert(x));self.assertEqual(rows[0]['cells'],['001','Соус; "A"\n1 кг','','1.25']);self.assertEqual(rows[1]['cells'],['00012','','','0'])
    def test_multiple_sheets_require_choice(self):
        x=workbook('',second=True);self.assertTrue(convert(x)['needsSheet']);self.assertNotIn('csv',convert(x))
        self.assertEqual(self.rows(convert(x,'Ikkinchi'))[0]['cells'][0],'Boshqa varaq')
        with self.assertRaises(ValueError):convert(x,'missing')
    def test_cached_formula(self):
        result=convert(workbook('<row r="1"><c r="A1"><f>2+3</f><v>5</v></c></row>'));self.assertEqual(result['formulaCount'],1);self.assertEqual(self.rows(result)[0]['cells'][0],'5')
    def test_uncached_formula_is_not_zero(self):
        with self.assertRaisesRegex(ValueError,'A1'):convert(workbook('<row r="1"><c r="A1"><f>2+3</f><v/></c></row>'))
    def test_excel_error_blocks(self):
        with self.assertRaisesRegex(ValueError,'A1'):convert(workbook('<row r="1"><c r="A1" t="e"><v>#DIV/0!</v></c></row>'))
    def test_bad_file_and_dimensions(self):
        for data in [b'not xlsx',workbook('',dimension='A1:XFD1048576')]:
            with self.assertRaises(ValueError):convert(data)
    def test_csv_limit(self):
        with self.assertRaises(ValueError):convert(b'x'*(10*1024*1024+1))
