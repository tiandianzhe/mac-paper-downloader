---
name: paper-downloader
description: This skill should be used for batch downloading or extracting text from academic papers through campus/institutional network access. It leverages Kimi WebBridge (the user's real browser with authentication cookies) and a local Python server to capture content. Covers publisher-specific strategies—Wiley same-origin fetch, Elsevier webpage text extraction (due to JS challenge), and generic DOI navigation. Supports both PDF download and full-text .txt extraction.
agent_created: true
---

# Paper Downloader — Batch Academic Literature Acquisition

## Core Strategy

When downloading papers through campus/institutional network access, use this priority order:

1. **Text extraction from webpage** — Most reliable. Navigate to article page via DOI, extract `document.body.innerText`. Works for ALL publishers. Avoids PDF-specific issues (JS challenge, Chrome viewer restrictions).
2. **PDF download via same-origin fetch** — For Wiley (10.1002/10.1111) only. Navigate to publisher domain, fetch `/doi/pdfdirect/{DOI}?download=true`, base64-encode, POST to local server.
3. **PDF navigate-and-download** — For other publishers. Requires Chrome `chrome://settings/content/pdfDocuments` → "Download PDFs" enabled.

## Pipeline Setup

### 1. Start local receiver server

Use `scripts/server.py` — saves files from browser. Runs on port 8765 with CORS. Must be running throughout the session.

### 2. Load paper list

Papers come from CSV with columns: `PMID,DOI,title,score,status`. Skip `low_content_*`, no-DOI papers. Track already-downloaded PMIDs. Sort by score descending.

## Publisher Strategy Map

See `references/publishers.md` for the complete cross-reference.

**Quick reference:**

| Prefix | Publisher | Strategy |
|--------|-----------|----------|
| 10.1002, 10.1111 | Wiley | Same-origin fetch PDF (batch 6-8 per eval) |
| 10.1016, 10.1053 | Elsevier | Text extraction only (JS challenge blocks PDF) |
| 10.1158 | AACR | Navigate DOI, extract `citation_pdf_url` meta tag |
| 10.1007 | Springer | Navigate `/content/pdf/{DOI}.pdf` |
| 10.1021 | ACS | Navigate `/doi/pdf/{DOI}?download=true` |
| Other | Various | Generic: navigate DOI → find PDF link → fallback text |

## Kimi WebBridge API Pattern

Use Python's `urllib.request` (not `curl`):

```python
B = 'http://127.0.0.1:10086/command'

def evaluate(session, code, timeout=45):
    r = json.loads(urllib.request.urlopen(urllib.request.Request(B,
        data=json.dumps({'action':'evaluate','args':{'code':code},'session':session}).encode(),
        headers={'Content-Type':'application/json'}), timeout=timeout).read())
    return r['data']['value'] if r.get('ok') else None

def navigate(session, url):
    urllib.request.urlopen(urllib.request.Request(B,
        data=json.dumps({'action':'navigate','args':{'url':url,'newTab':False},'session':session}).encode(),
        headers={'Content-Type':'application/json'}), timeout=25)
```

**CRITICAL**: Separate URL extraction (evaluate) from navigation (navigate). Never use `window.location.href` inside an evaluate call — it causes race conditions and timeouts.

## Wiley PDF Download (batch JS template)

Navigate to `https://onlinelibrary.wiley.com/`, then for each paper:

```javascript
(async function(){
    var r=await fetch('/doi/pdfdirect/{DOI}?download=true',{credentials:'include'});
    if((r.headers.get('Content-Type')||'').includes('pdf')){
        var b=await r.blob();
        if(b.size>8000){
            var b64=await new Promise(res=>{
                var rd=new FileReader();
                rd.onloadend=()=>res(rd.result.split(',')[1]);
                rd.readAsDataURL(b);
            });
            await fetch('http://127.0.0.1:8765/save',{
                method:'POST', headers:{'Content-Type':'application/json'},
                body:JSON.stringify({pmid:'{PMID}',result:'success',method:'wiley',
                    filename:'PMID{PMID}_{safe}.pdf',data:b64})
            });
        }
    }
})()
```

Process 6-8 papers per evaluate call.

## Elsevier Text Extraction

Navigate to `https://doi.org/{DOI}`, then:

```javascript
(function(){
    var t='';
    var main=document.querySelector('main,article,[role="main"],.article-body');
    if(main) t=main.innerText;
    if(!t||t.length<200) t=document.body.innerText;
    if(t.length>200000) t=t.substring(0,200000)+'...';
    return t;
})()
```

Save returned text to `PMID{pmid}_{score}_{title}.txt`.

## Key Pitfalls

| Problem | Cause | Solution |
|---------|-------|----------|
| Python `requests` → 403 Wiley | Cloudflare blocks non-browser UA | Use Kimi WebBridge browser |
| Elsevier pdfft `fetch()` → HTML | JS challenge in response | Navigate browser to URL, don't fetch |
| Can't interact with PDF viewer | chrome-extension restriction | Use text extraction instead |
| `String.fromCharCode(...bytes)` → stack overflow | Large PDF base64 encoding | Use `FileReader.readAsDataURL()` |
| `cgi` module missing (Python 3.13) | Removed from stdlib | Use JSON + base64, not multipart |

## File Naming

```
PMID{pmid}_{score}_{safe_title}.{pdf|txt}
```

Where `safe_title` = first 60 chars of title, non-alphanumeric → `_`.
