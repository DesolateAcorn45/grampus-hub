"""Optional RSS intake: only explicitly approved feeds; candidate links, never publish."""
import json,urllib.request,xml.etree.ElementTree as ET
from pathlib import Path
from urllib.parse import urlsplit
ROOT=Path(__file__).resolve().parent
class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs): return None

def collect(config,fetch=None):
    out=[];seen=set()
    for s in config:
        if s.get('enabled') is not True:continue
        if not (s.get('permissionConfirmed') is True and s.get('permissionNote') and s.get('permissionUrl','').startswith('https://')):raise ValueError('許諾確認が必要')
        u=urlsplit(s['url']);host=u.hostname or ''
        if u.scheme!='https' or not host or u.username or u.password or host=='nagoya-grampus.jp' or host.endswith('.nagoya-grampus.jp'):raise ValueError('取得禁止または不正なURL')
        if fetch:body=fetch(s['url'])
        else:
            op=urllib.request.build_opener(NoRedirect());req=urllib.request.Request(s['url'],headers={'User-Agent':'GRAMPUS-HUB/0.2 (approved RSS only)'})
            with op.open(req,timeout=15) as response:body=response.read(1_000_001)
        if len(body)>1_000_000 or b'<!DOCTYPE' in body.upper() or b'<!ENTITY' in body.upper():raise ValueError('不正または過大なRSS')
        root=ET.fromstring(body)
        if root.tag!='rss':raise ValueError('RSS 2.0形式のみ対応')
        for item in root.findall('./channel/item')[:100]:
            title=(item.findtext('title') or '').strip();url=(item.findtext('link') or '').strip();p=urlsplit(url)
            if not title or p.scheme!='https' or not p.hostname or p.username or p.password or url in seen:continue
            seen.add(url);out.append({'source':s['name'],'candidateTitle':title[:300],'url':url,'rawPublishedDate':item.findtext('pubDate') or '', 'status':'要確認・未公開'})
    return out
if __name__=='__main__':
    out=collect(json.loads((ROOT/'feeds.json').read_text()));(ROOT/'rss-candidates.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n');print(f'{len(out)} unpublished candidates')
