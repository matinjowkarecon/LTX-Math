import json, re, unittest
from pathlib import Path
import test_cloud
from scientific_rich import compile_message
from telegram_delivery import checked
from telegram_ux import compile_input

class DocumentExamples(unittest.TestCase):
    def test_bilingual_examples(self):
        js=(Path(__file__).resolve().parents[1]/'cloud-assets/app.js').read_text()
        for lang in ('FA','EN'):
            with self.subTest(lang=lang):
                source=re.search(r'const richSample'+lang+r'=String.raw`(.*?)`;',js,re.S).group(1)
                result=checked(compile_message({'source':source}))
                self.assertEqual(result,compile_input(source))
                self.assertEqual(result['payload']['is_rtl'],lang=='FA')
                self.assertTrue({'heading','table','list','blockquote','details','mathematical_expression'} <= {b['type'] for b in result['payload']['blocks']})
                self.assertGreaterEqual(len(result['local_preview']),6)
                json.dumps(result,ensure_ascii=False)
