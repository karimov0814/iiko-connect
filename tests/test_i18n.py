import re
import unittest
from pathlib import Path
from src import i18n
from src.importer import parse, validate


class I18nTest(unittest.TestCase):
    def test_uzbek_is_unchanged(self):
        self.assertEqual(i18n.message('Miqdor bo‘sh', 'uz'), 'Miqdor bo‘sh')
        html = Path(__file__).parent.parent.joinpath('web/index.html').read_text(encoding='utf-8')
        self.assertEqual(i18n.page(html, 'uz'), html)

    def test_row_messages_translated(self):
        csv = 'art;nom;miqdor\n001;A;\n001;B;x\n'.encode()
        r = i18n.result(validate(parse(csv, delimiter=';'), {'article': 0, 'name': 1, 'quantity': 2}, 2), 'ru')
        self.assertEqual(r['products'][0]['errors'], ['Количество пустое — это не ноль'])
        self.assertIn('Повтор товара, предыдущая строка: 2', r['products'][1]['errors'])
        self.assertEqual(r['products'][0]['name'], 'A')  # data is not touched

    def test_composite_and_pattern_messages(self):
        self.assertEqual(i18n.message('iiko HTTP 401. Login/parol yoki sessiyani tekshiring.', 'ru'),
                         'iiko HTTP 401. Проверьте логин/пароль или сессию.')
        self.assertEqual(i18n.message('Nomenklatura 7-satrida artikul yoki nom yo‘q.', 'ru'),
                         'В строке 7 номенклатуры нет артикула или наименования.')
        self.assertEqual(i18n.message('iiko XML o‘rniga JSON javob qaytardi. Javob formatini tekshirish kerak.', 'ru'),
                         'iiko вернул ответ JSON вместо XML. Нужно проверить формат ответа.')

    def test_every_server_message_has_translation(self):
        root = Path(__file__).parent.parent
        found = set()
        for f in ['server.py', *map(str, root.glob('src/*.py'))]:
            if f.endswith(('i18n.py', 'check_csv.py')): continue
            code = (root / f).read_text(encoding='utf-8')
            for m in re.finditer(r"(?:ValueError|append|return)\(?\s*'([^'{]*[‘’][^'{]*)'", code):
                found.add(m.group(1))
        missing = [t for t in found if re.search('[‘’]', i18n.message(t, 'ru'))]
        self.assertEqual(missing, [])


class MixedLanguageTest(unittest.TestCase):
    def test_russian_page_has_no_half_translated_texts(self):
        """A text must be fully Russian: a long PAGE key that stops matching after an edit
        leaves only its shorter pieces translated, which mixes the two languages."""
        import re
        from pathlib import Path
        html = (Path(__file__).resolve().parents[1] / 'web' / 'index.html').read_text(encoding='utf-8')
        ru = i18n.page(html, 'ru')
        uz_word = re.compile(r"\b[A-Za-z]*[oOgG][‘’][a-z]+\b|\b(?:va|bilan|uchun|yoki|emas|kerak|mahsulot|hujjat|qator|ustun|bo‘yicha)\b")
        mixed = []
        for m in re.finditer(r"'((?:[^'\\\n]|\\.){2,800})'|`([^`]{2,800})`|>([^<>]{2,800})<", ru):
            text = next(g for g in m.groups() if g is not None)
            if re.search(r'[\u0400-\u04FF]{2}', text) and uz_word.search(text):
                mixed.append(text[:200])
        self.assertEqual(mixed, [])

    def test_russian_page_attributes_are_russian(self):
        """Tooltips, placeholders and screen-reader labels must follow the chosen language too."""
        import re
        from pathlib import Path
        html = (Path(__file__).resolve().parents[1] / 'web' / 'index.html').read_text(encoding='utf-8')
        ru = i18n.page(html, 'ru')
        uz_word = re.compile(r"\b[A-Za-z]*[oOgG][‘’][a-z]+\b|\b(?:va|bilan|uchun|yoki|emas|kerak|bosqichlari|holati|tanlang|kiriting|qator|ustun|mahsulot|hujjat)\b")
        bad = [v for v in re.findall(r'(?:aria-label|title|placeholder)="([^"]*)"', ru) if uz_word.search(v)]
        self.assertEqual(bad, [])

