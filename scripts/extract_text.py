#!/usr/bin/env python3
"""
Text extraction script for remaining papers.
Uses Kimi WebBridge to navigate to each DOI and extract webpage text.
Save as .txt files.

Usage: python3 extract_text.py <csv_file> <output_dir> [--session NAME]
"""
import csv, json, time, re, os, sys, urllib.request

BRIDGE = 'http://127.0.0.1:10086/command'
SESSION = 'txt-extract'

def ev(code, timeout=25):
    try:
        r = json.loads(urllib.request.urlopen(urllib.request.Request(BRIDGE,
            data=json.dumps({'action':'evaluate','args':{'code':code},'session':SESSION}).encode(),
            headers={'Content-Type':'application/json'}), timeout=timeout).read())
        return r['data']['value'] if r.get('ok') else None
    except: return None

def nav(url):
    try:
        urllib.request.urlopen(urllib.request.Request(BRIDGE,
            data=json.dumps({'action':'navigate','args':{'url':url,'newTab':False},'session':SESSION}).encode(),
            headers={'Content-Type':'application/json'}), timeout=25)
    except: pass

def main(csv_file, output_dir):
    os.makedirs(output_dir, exist_ok=True)

    # Load papers
    papers = []
    with open(csv_file, 'r', encoding='utf-8-sig') as f:
        for row in csv.DictReader(f):
            if not row.get('DOI','').strip(): continue
            if row.get('status','') in ('low_content_0w','low_content_19w'): continue
            papers.append(row)
    papers.sort(key=lambda r: -int(r.get('score', 0)))

    total = len(papers)
    print(f'Papers: {total}, output: {output_dir}')

    ok = fail = 0
    t0 = time.time()

    for p in papers:
        pmid = p['PMID']
        doi = p['DOI']
        title = p.get('title','')[:80]

        nav('https://doi.org/' + doi)
        time.sleep(3)

        # Extract webpage text
        code = """
        (function(){
            var t='';
            var main=document.querySelector('main,article,[role="main"],.article-body,.article-content,#article-body');
            if(main) t=main.innerText;
            if(!t||t.length<200) t=document.body.innerText;
            if(t.length>200000) t=t.substring(0,200000)+'...[TRUNCATED]';
            return t;
        })()
        """
        text = ev(code, 20)

        if text and len(text) > 100:
            safe = re.sub(r'[^\w\s-]','',title).strip()[:80].replace(' ','_')
            fp = os.path.join(output_dir, f"PMID{pmid}_{p['score']}_{safe}.txt")
            with open(fp, 'w', encoding='utf-8') as f:
                f.write(f"PMID: {pmid}\nDOI: {doi}\nTitle: {title}\nScore: {p['score']}\n\n{text}")
            ok += 1
        else:
            fail += 1

        if (ok+fail) % 50 == 0:
            e = time.time()-t0
            r = (ok+fail)/e*60 if e>0 else 0
            print(f'  {ok+fail}/{total} OK:{ok} Rate:{r:.0f}/m')
        time.sleep(0.2)

    e = time.time()-t0
    print(f'Done {e/60:.1f}m | OK:{ok} FAIL:{fail}')

if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2] if len(sys.argv)>2 else './texts')
