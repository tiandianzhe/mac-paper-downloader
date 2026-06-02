# Publisher URL Patterns & Strategies

Full cross-reference for constructing PDF URLs from DOIs.

## Wiley (10.1002, 10.1111)

**Strategy**: Same-origin fetch from onlinelibrary.wiley.com domain.

**PDF URL**: `/doi/pdfdirect/{DOI}?download=true`

**Landing page**: `https://onlinelibrary.wiley.com/`

**Auth**: Campus IP + browser cookies (cf_clearance). Python `requests` blocked by Cloudflare.

**Known journals**: Hepatology (hep), International Journal of Cancer (ijc), FEBS Journal (febs), Liver International (liv), Cancer (cncr), Journal of Cellular Biochemistry (jcb), etc.

## Elsevier / ScienceDirect (10.1016, 10.1053)

**Strategy**: Text extraction only. DO NOT attempt PDF fetch.

**Why**: pdfft endpoints use JS challenge (`window.location` redirect to `crasolve=1` URL). Only browser navigation solves it, but the resulting PDF opens in Chrome's built-in viewer (`chrome-extension://` domain) where no scripts can run. The crasolve URL also returns another challenge when fetched — it's one-time-use.

**Text extraction**: Navigate to `https://doi.org/{DOI}` → extract `main` or `article` element text.

**Landing page**: `https://www.sciencedirect.com/`

**Known journals**: Journal of Hepatology (j.jhep), Cancer Letters (j.canlet), Biochemical Pharmacology (j.bcp), BBRC (j.bbrc), Gastroenterology (j.gastro), Pharmacological Research (j.phrs), Phytomedicine (j.phymed), etc.

## AACR (10.1158)

**Strategy**: Navigate to DOI, find PDF URL from meta tag or page links.

**PDF URL pattern**: `https://aacrjournals.org/cancerres/article-pdf/doi/{DOI}` (may vary by journal)

**Landing page**: `https://aacrjournals.org/cancerres`

**Known journals**: Cancer Research (0008-5472.CAN), Clinical Cancer Research (1078-0432.CCR), Cancer Discovery (2159-8290.CD)

## Springer (10.1007)

**Strategy**: Navigate to PDF URL directly or via DOI.

**PDF URL**: `https://link.springer.com/content/pdf/{DOI}.pdf`

**Landing page**: `https://link.springer.com/`

## ACS (10.1021)

**Strategy**: Navigate to PDF URL directly.

**PDF URL**: `https://pubs.acs.org/doi/pdf/{DOI}?download=true`

**Landing page**: `https://pubs.acs.org/`

## Taylor & Francis (10.1080)

**Strategy**: Navigate to PDF URL directly.

**PDF URL**: `https://www.tandfonline.com/doi/pdf/{DOI}?download=true`

**Landing page**: `https://www.tandfonline.com/`

## Nature (10.1038)

**Strategy**: Navigate to PDF URL directly.

**PDF URL**: `https://www.nature.com/articles/{AID}.pdf` where AID = DOI after 10.1038/

**Landing page**: `https://www.nature.com/`

## Science / AAAS (10.1126)

**Strategy**: Navigate to PDF URL directly.

**PDF URL**: `https://www.science.org/doi/pdf/{DOI}?download=true`

**Landing page**: `https://www.science.org/`

## Oxford (10.1093, 10.1096)

**Strategy**: Navigate to DOI, find PDF link.

**Landing page**: `https://academic.oup.com/`

## LWW / Wolters Kluwer (10.1097)

**Strategy**: Navigate to DOI via `https://journals.lww.com/`, find PDF link.

## BMJ (10.1136)

**Strategy**: Navigate to DOI, find PDF link.

## Karger (10.1159)

**Strategy**: Navigate to DOI, find PDF link.

## Generic / Other

**Strategy**: Navigate to `https://doi.org/{DOI}`, then:

1. Check `<meta name="citation_pdf_url" content="...">` for PDF URL
2. Search all `<a>` tags for `href` containing `.pdf`
3. If PDF URL found → navigate to it
4. If no PDF → extract text as fallback
