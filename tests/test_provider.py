"""Provider integration without sending any data or making paid API calls."""
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch, Mock
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
with tempfile.TemporaryDirectory() as tmp:
    os.environ["DATA_PATH"]=str(Path(tmp)/"test.sqlite3")
    os.environ["GEMINI_API_KEY"]=""
    os.environ["DATABASE_URL"]=""
    import app
class ProviderTests(unittest.TestCase):
    def test_demo_is_explicit(self):
        self.assertEqual(app.generate("instruction","data","demo result"),"demo result")
    @patch.object(app,"KEY","fake-test-key")
    @patch.object(app.httpx,"post")
    def test_generation_request(self,post):
        post.return_value=Mock()
        post.return_value.json.return_value={"candidates":[{"content":{"parts":[{"text":"mock response"}]}}]}
        self.assertEqual(app.generate("instruction","data","fallback"),"mock response")
        self.assertIn(":generateContent",post.call_args.args[0])
        self.assertEqual(post.call_args.kwargs["headers"]["x-goog-api-key"],"fake-test-key")
    @patch.object(app,"KEY","fake-test-key")
    @patch.object(app.httpx,"post")
    def test_embedding_contract(self,post):
        post.return_value=Mock()
        post.return_value.json.return_value={"embedding":{"values":[0.1]*256}}
        self.assertEqual(len(app.embed("test")),256)
        self.assertIn(":embedContent",post.call_args.args[0])
if __name__=="__main__":unittest.main()
