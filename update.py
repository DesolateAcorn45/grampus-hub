"""Validate approved editorial records, rebuild from immutable base + ordered batches."""
import hashlib,json,re,unicodedata
from datetime import date,datetime
from zoneinfo import ZoneInfo
from pathlib import Path
from urllib.parse import urlsplit
ROOT=Path(__file__).resolve().parent
CATEGORIES={'チーム','チケット','イベント','試合','移籍','グッズ','その他'}
LEVELS={'公式発表','報道','未確認'}
def norm(s):return re.sub(r'\W+','',unicodedata.normalize('NFKC',s).casefold())
def require(v,msg):
    if not v:raise ValueError(msg)
def valid_date(s):
    require(isinstance(s,str) and re.fullmatch(r'\d{4}-\d{2}-\d{2}',s), '日付はYYYY-MM-DD')
    return date.fromisoformat(s)
def validate(r):
    for k,n in [('title',120),('summary',280),('source',80),('url',1000)]:
        require(isinstance(r.get(k),str) and 0<len(r[k].strip())<=n,f'{k}: 必須・{n}文字以内')
        r[k]=r[k].strip()
    d=valid_date(r.get('date')); c=valid_date(r.get('checked'))
    require(d<=c<=datetime.now(ZoneInfo('Asia/Tokyo')).date(),'公開日 ≤ 確認日 ≤ 本日')
    require(r.get('category') in CATEGORIES,'分類が不正')
    require(r.get('level') in LEVELS,'情報区分が不正')
    require(r.get('approved') is True,'管理者確認が必須')
    u=urlsplit(r['url']); require(u.scheme=='https' and u.hostname and not u.username and not u.password,'HTTPSの出典URLが必須')
    if u.hostname.lower().removeprefix('www.')=='nagoya-grampus.jp':
        require(r['url']=='https://nagoya-grampus.jp/','クラブ公式はトップページにリンク')
    return {k:r[k] for k in ('date','checked','category','title','summary','source','url','level')}
def key(r):return (r['date'],norm(r['title']))
def merge(base,batches):
    d=json.loads(json.dumps(base)); items={r['id']:r for r in d['news']}; log=[]
    for r in items.values():
        r.setdefault('checked',d['updated']);r.setdefault('level','公式発表' if r['source'] in ('クラブ公式','Jリーグ公式') else '報道')
    for filename,records in batches:
        require(isinstance(records,list),f'{filename}: 配列が必要')
        for i,raw in enumerate(records):
            try:
                require(isinstance(raw,dict),'オブジェクトが必要')
                r=validate(dict(raw)); target=raw.get('replaceId','')
                if target:
                    require(target in items,'訂正対象IDが存在しません')
                    require(isinstance(raw.get('reason'),str) and 0<len(raw['reason'].strip())<=200,'訂正理由が必須（200字以内）')
                    require(not any(k!=target and key(v)==key(r) for k,v in items.items()),'訂正後に重複します')
                    items[target]={**r,'id':target};log.append({'id':target,'date':r['checked'],'reason':raw['reason'].strip()});continue
                duplicate=next((v for v in items.values() if key(v)==key(r)),None)
                if duplicate:
                    require(all(duplicate.get(k)==r[k] for k in ('summary','source','url','category','level')),'同日同見出しの内容が異なります。訂正IDを指定してください')
                    continue
                ident='n-'+hashlib.sha256('|'.join(key(r)).encode()).hexdigest()[:20]
                require(ident not in items,'ID衝突');items[ident]={**r,'id':ident}
            except (ValueError,TypeError,AttributeError) as e:raise ValueError(f'{filename} [{i+1}]: {e}') from e
    d['news']=sorted(items.values(),key=lambda r:(r['date'],r['checked'],r['id']),reverse=True)
    d['newsUpdated']=max([d['updated']]+[r['checked'] for r in items.values()]);d['corrections']=log
    return d
if __name__=='__main__':
    base=json.loads((ROOT/'base-data.json').read_text()); batches=[(p.name,json.loads(p.read_text())) for p in sorted((ROOT/'updates').glob('*.json'))];data=merge(base,batches)
    (ROOT/'data.json').write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(f'Validated {len(data["news"])} articles; {len(data["corrections"])} corrections; {len(batches)} batches')
