"""Portable configuration checks for the GitHub snapshot."""
import unittest, types
import test_cloud
import entry

class PublicationConfigTest(unittest.TestCase):
    def config(self, **kw):
        env={'BOT_TOKEN':'123:fake-token','OPERATOR_KEY':'x'*40,
             'BASE_URL':'https://example.invalid','BOT_USERNAME':'sample_math_bot',
             'ALLOWED_USERS':'42'}
        env.update(kw)
        return entry.config(types.SimpleNamespace(**env))
    def test_public_positives(self):
        _,_,_,users=self.config()
        for uid in (1, 42, 9999999999):
            self.assertIn(uid, users)
        for uid in (0,-1,None,True,'123',1.0):
            self.assertNotIn(uid, users)
    def test_unsafe_origins(self):
        for origin in ('http://example.invalid','https://user@example.invalid',
                       'https://example.invalid/path','https://example.invalid/',
                       'https://example.invalid?x=y','https://example.invalid#x',''):
            with self.subTest(origin=origin), self.assertRaises(ValueError):
                self.config(BASE_URL=origin)
    def test_missing_identity(self):
        for name in ('','a','some bot','@invalid_bot'):
            with self.subTest(name=name), self.assertRaises(ValueError):
                self.config(BOT_USERNAME=name)
