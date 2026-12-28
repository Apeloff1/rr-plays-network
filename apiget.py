import json, sys, os, re, urllib.request, urllib.parse
UA='RRPlaysGuideBot/1.0 (https://apeloff1.github.io/rr-plays-network/)'
APIS={'SMW':'https://www.mariowiki.com/api.php','DKW':'https://donkeykong.fandom.com/api.php','Bulba':'https://bulbapedia.bulbagarden.net/w/api.php','WiKirby':'https://wikirby.com/w/api.php','KF':'https://kirby.fandom.com/api.php','MW':'https://www.metroidwiki.org/w/api.php','CV':'https://castlevania.fandom.com/api.php','MMKB':'https://megaman.fandom.com/api.php','SW':'https://strategywiki.org/w/api.php','WP':'https://en.wikipedia.org/w/api.php','MMMZ':'https://megaman.miraheze.org/w/api.php'}
os.makedirs('/workspace/gb263-pass10/wt',exist_ok=True)
def get(wiki,title):
    fn='/workspace/gb263-pass10/wt/'+wiki+'_'+re.sub(r'[^A-Za-z0-9]+','_',title)+'.wiki'
    if not os.path.exists(fn):
        u=APIS[wiki]+'?action=query&prop=revisions&rvprop=content&rvslots=main&redirects=1&format=json&titles='+urllib.parse.quote(title)
        j=json.load(urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':UA}),timeout=30))
        pg=list(j['query']['pages'].values())[0]
        if 'revisions' not in pg: return None
        open(fn,'w').write(pg['revisions'][0]['slots']['main']['*'])
    return fn
if __name__=='__main__':
    args=sys.argv[1:]
    for a in args:
        wiki,title=a.split(':',1)
        try:
            fn=get(wiki,title)
            if not fn: print('NOPAGE',a); continue
            txt=fn[:-5]+'.txt'
            os.system('python3 /workspace/gb263-pass10/clean.py '+json.dumps(fn)+' > '+json.dumps(txt))
            print('OK',a,os.path.getsize(fn),txt)
        except Exception as e:
            print('ERR',a,e)
