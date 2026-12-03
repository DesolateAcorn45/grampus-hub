import unittest,json
from pathlib import Path
from update import merge
from collect import collect
B=json.loads((Path(__file__).resolve().parents[1]/'base-data.json').read_text())
R=dict(date='2026-12-03',checked='2026-12-03',category='移籍',title='テスト記事',summary='テスト用の独自要約',source='テスト情報源',url='https://example.org/news',level='報道',approved=True)
class Tests(unittest.TestCase):
 def test_idempotent(self):
    a=merge(B,[('1',[R,R])]);self.assertEqual(len(a['news']),len(B['news'])+1);self.assertEqual(a,merge(B,[('1',[R,R])]))
 def test_conflict(self):
    with self.assertRaises(ValueError):merge(B,[('1',[R,{**R,'summary':'別の内容'}])])
 def test_correction(self):
    a=merge(B,[('1',[{**R,'replaceId':'n1','reason':'訂正テスト'}])]);self.assertEqual(len(a['news']),len(B['news']));self.assertEqual(a['corrections'][0]['id'],'n1')
 def test_same_home_link(self):
    r={**R,'url':'https://nagoya-grampus.jp/'};a=merge(B,[('1',[r,{**r,'title':'別記事'}])]);self.assertEqual(len(a['news']),len(B['news'])+2)
 def test_unapproved(self):
    with self.assertRaises(ValueError):merge(B,[('1',[{**R,'approved':False}])])
 def test_bad_url(self):
    for url in ['javascript:alert(1)','https://nagoya-grampus.jp/news/1']:
      with self.assertRaises(ValueError):merge(B,[('1',[{**R,'url':url}])])
 def test_disabled(self):self.assertEqual(collect([{'enabled':False}]),[])
 def test_rss(self):
    s={'enabled':True,'permissionConfirmed':True,'permissionNote':'test','permissionUrl':'https://example.org/terms','url':'https://example.org/feed','name':'test'}
    rss=b'<rss><channel><item><title>Example</title><link>https://example.org/a</link></item><item><title>Example</title><link>https://example.org/a</link></item></channel></rss>'
    self.assertEqual(len(collect([s],lambda _:rss)),1)
    with self.assertRaises(ValueError):collect([{**s,'url':'https://nagoya-grampus.jp/feed'}],lambda _:rss)
if __name__=='__main__':unittest.main()
