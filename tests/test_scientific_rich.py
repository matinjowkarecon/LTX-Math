import unittest
from scientific_rich import EXAMPLE, structured, compile_message
from telegram_delivery import checked,metrics,split_payload
from scientific_core import Invalid
from telegram_ux import compile_input
from message import raw_message
class RichTests(unittest.TestCase):
    def test_example(self):
        d=structured(EXAMPLE);b=d['payload']['blocks'];self.assertEqual([x['type'] for x in b],['heading','paragraph','details','list','table','blockquote']);self.assertEqual(b[3]['items'][1]['value'],2);self.assertEqual(len(d['local_preview']),6);self.assertEqual(b[4]['cells'][0][0]['text']['expression'],'x')
    def test_no_implicit_conversion(self):self.assertEqual(structured('::heading 1 x'),raw_message('::heading 1 x'))
    def test_heading_math(self):self.assertEqual(structured('!ltxdoc\n::heading 2 $x^2$')['payload']['blocks'][0]['text']['expression'],'x^2')
    def test_table_shape(self):
        for s in ('a | b\nc','a | ','a\nb | c'):
            with self.assertRaises(Invalid):structured('!ltxdoc\n::table\n'+s+'\n::end')
    def test_quote_requires_end(self):
        with self.assertRaises(Invalid):structured('!ltxdoc\n::quote\nHello')
    def test_nested_rejected(self):
        with self.assertRaises(Invalid):structured('!ltxdoc\n::proof proof\n::heading 1 x\n::end')
    def test_invalid_directive(self):
        with self.assertRaises(Invalid):structured('!ltxdoc\n::heading 7 x')
    def test_legacy_exact(self):self.assertEqual(compile_message({'source':'سلام $x^2$'}),raw_message('سلام $x^2$'))
    def test_document_route(self):self.assertEqual(compile_message({'source':EXAMPLE}),compile_input(EXAMPLE))
    def test_rtl(self):self.assertTrue(structured('!ltxdoc\n::proof اثبات\n$$x=1$$\n::end')['payload']['is_rtl'])
    def test_split_exact(self):
        p=structured(EXAMPLE)['payload'];q=split_payload(p,characters=110,blocks=10);self.assertEqual([b for x in q for b in x['blocks']],p['blocks']);self.assertTrue(all(metrics(x)['blocks']<=10 for x in q))
    def test_nested_block_budget(self):
        p={'blocks':[{'type':'details','summary':'proof','blocks':[{'type':'paragraph','text':'x'}]*501}]}
        with self.assertRaises(Invalid):checked({'payload':p})
    def test_malformed_table(self):
        with self.assertRaises(Invalid):metrics({'blocks':[{'type':'table','cells':[[{}]]}]})
