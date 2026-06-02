#!/usr/bin/env python3
"""
Paper download receiver server — receives base64-encoded PDFs from browser and saves them.
Run this before starting any download session. Keep running throughout.
Python 3.13 compatible.
"""
import http.server, json, os, base64, re, sys

OUTPUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "downloaded_papers")
HOST = "127.0.0.1"
PORT = 8765

os.makedirs(OUTPUT_DIR, exist_ok=True)

class PDFReceiver(http.server.BaseHTTPRequestHandler):
    stats = {'success': 0, 'failed': 0}
    results = []

    def log_message(self, *args): pass

    def do_OPTIONS(self):
        self.send_response(200)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'POST, GET, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.end_headers()

    def do_GET(self):
        if self.path == '/status':
            self.send_response(200)
            self.send_header('Content-Type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            s = self.stats.copy(); s['total'] = len(self.results)
            self.wfile.write(json.dumps(s).encode())
        else:
            self.send_response(404); self.end_headers()

    def do_POST(self):
        if self.path == '/save':
            cl = int(self.headers.get('Content-Length', 0))
            data = json.loads(self.rfile.read(cl))
            pmid = data.get('pmid', 'unknown')
            result = data.get('result', 'unknown')
            method = data.get('method', '')
            filename = data.get('filename', f'PMID{pmid}.pdf')

            if result == 'success' and 'data' in data:
                try:
                    file_data = base64.b64decode(data['data'])
                    safe_name = re.sub(r'[^\w\-.]', '_', filename)[:200]
                    filepath = os.path.join(OUTPUT_DIR, safe_name)
                    if len(file_data) > 8000:
                        with open(filepath, 'wb') as f: f.write(file_data)
                        self.results.append({'pmid': pmid, 'result': 'success', 'method': method, 'filepath': filepath, 'size': len(file_data)})
                        self.stats['success'] += 1
                        print(f"  [OK] PMID:{pmid} -> {safe_name} ({len(file_data)} bytes)")
                    else:
                        self.results.append({'pmid': pmid, 'result': 'failed', 'method': 'too_small'})
                        self.stats['failed'] += 1
                        print(f"  [FAIL] PMID:{pmid} too small ({len(file_data)} bytes)")
                except Exception as e:
                    self.results.append({'pmid': pmid, 'result': 'failed', 'method': str(e)[:100]})
                    self.stats['failed'] += 1
                    print(f"  [ERR] PMID:{pmid} {e}")
            else:
                self.results.append({'pmid': pmid, 'result': 'failed', 'method': method or result})
                self.stats['failed'] += 1
                print(f"  [{result}] PMID:{pmid} {method}")

            self.send_response(200)
            self.send_header('Content-Type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            self.wfile.write(json.dumps({'ok': True}).encode())
        else:
            self.send_response(404); self.end_headers()

if __name__ == '__main__':
    print(f"PDF Receiver: http://{HOST}:{PORT}  ->  {OUTPUT_DIR}")
    http.server.HTTPServer((HOST, PORT), PDFReceiver).serve_forever()
