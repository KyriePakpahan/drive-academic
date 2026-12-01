#!/usr/bin/env python3
r"""Verifikasi visual PDF menggunakan Playwright (Chromium) + pdf.js lokal (150 DPI).

Memotret setiap halaman yang memuat gambar ('Gambar ') pada PDF Sebelum dan Sesudah,
lalu menyusun galeri HTML perbandingan berdampingan.

Pemakaian:
  python3 tools/pw_gallery.py \
    --pair "Modul 04 (Pilot)" /tmp/v7_before/modul-04.pdf ../01-materi-uas/Modul-04_*.pdf \
    --out-dir /tmp/v7_pw_out \
    --html /path/to/v7_gallery.html
"""
import argparse, base64, functools, http.server, pathlib, re, socketserver, threading
from playwright.sync_api import sync_playwright

PDFJS_DIR = pathlib.Path("/tmp/pdfjs/node_modules/pdfjs-dist/build")

VIEWER_HTML = r"""<!DOCTYPE html>
<html><head><meta charset="utf-8"><style>
body { margin: 0; background: #fff; }
#c { display: block; }
</style></head><body>
<canvas id="c"></canvas>
<script type="module">
import * as pdfjsLib from '/pdfjs/pdf.min.mjs';
pdfjsLib.GlobalWorkerOptions.workerSrc = '/pdfjs/pdf.worker.min.mjs';

window.loadDoc = async (url) => {
  window._doc = await pdfjsLib.getDocument(url).promise;
  const figPages = [];
  for (let p = 1; p <= window._doc.numPages; p++) {
    const page = await window._doc.getPage(p);
    const tc = await page.getTextContent();
    const styles = tc.styles || {};
    let hasFig = false;
    for (let i = 0; i < tc.items.length; i++) {
      const s = tc.items[i].str || '';
      const fn = tc.items[i].fontName || '';
      const fam = (styles[fn] && styles[fn].fontFamily) || '';
      if (/^Gambar(\s+\d+)?/.test(s.trim()) && /sans|bold|hv|phv|b/i.test(fn + fam)) {
        hasFig = true; break;
      }
    }
    if (!hasFig) {
      const ops = await page.getOperatorList();
      if (ops.fnArray.length > 900) hasFig = true;
    }
    if (hasFig) figPages.push(p);
  }
  return { numPages: window._doc.numPages, figPages };
};

window.renderPage = async (pageNum, scale) => {
  const page = await window._doc.getPage(pageNum);
  const vp = page.getViewport({ scale });
  const c = document.getElementById('c');
  c.width = Math.ceil(vp.width);
  c.height = Math.ceil(vp.height);
  const ctx = c.getContext('2d');
  ctx.fillStyle = '#ffffff';
  ctx.fillRect(0, 0, c.width, c.height);
  await page.render({ canvasContext: ctx, viewport: vp }).promise;
  return { w: c.width, h: c.height };
};
</script></body></html>
"""


class Handler(http.server.BaseHTTPRequestHandler):
    routes = {}

    def log_message(self, fmt, *args):
        pass

    def do_GET(self):
        path = self.path.split("?", 1)[0]
        if path == "/viewer.html":
            data = VIEWER_HTML.encode("utf-8")
            ctype = "text/html; charset=utf-8"
        elif path.startswith("/pdfjs/"):
            fp = PDFJS_DIR / path[len("/pdfjs/"):]
            if not fp.is_file():
                self.send_error(404); return
            data = fp.read_bytes()
            ctype = "application/javascript" if fp.suffix in (".mjs", ".js") else "application/octet-stream"
        elif path in self.routes:
            data = pathlib.Path(self.routes[path]).read_bytes()
            ctype = "application/pdf"
        else:
            self.send_error(404); return
        self.send_response(200)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pair", nargs=3, action="append", metavar=("TITLE", "BEFORE_PDF", "AFTER_PDF"), required=True)
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--html", required=True)
    ap.add_argument("--dpi", type=int, default=150)
    ap.add_argument("--pages", default="", help="Opsional: daftar halaman dipisah koma, kosong = otomatis semua halaman bergambar")
    args = ap.parse_args()

    out_dir = pathlib.Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    scale = args.dpi / 72.0

    Handler.routes = {}
    for idx, (title, bpdf, apdf) in enumerate(args.pair):
        Handler.routes[f"/b_{idx}.pdf"] = str(pathlib.Path(bpdf).resolve())
        Handler.routes[f"/a_{idx}.pdf"] = str(pathlib.Path(apdf).resolve())

    httpd = socketserver.TCPServer(("127.0.0.1", 0), Handler)
    port = httpd.server_address[1]
    th = threading.Thread(target=httpd.serve_forever, daemon=True)
    th.start()

    console_errors = []
    sections = []
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch()
            page = browser.new_page(viewport={"width": 1600, "height": 2200})
            page.on("pageerror", lambda e: console_errors.append(f"pageerror: {e}"))
            page.on("console", lambda m: console_errors.append(f"console.{m.type}: {m.text}") if m.type == "error" else None)
            page.goto(f"http://127.0.0.1:{port}/viewer.html", wait_until="networkidle")

            for idx, (title, bpdf, apdf) in enumerate(args.pair):
                slug = re.sub(r"[^a-z0-9]+", "_", title.lower()).strip("_")
                info_a = page.evaluate(f"window.loadDoc('/a_{idx}.pdf')")
                if args.pages:
                    target_pages = [int(x) for x in args.pages.split(",") if x.strip()]
                else:
                    target_pages = info_a["figPages"]

                after_shots = {}
                for pg in target_pages:
                    page.evaluate(f"window.renderPage({pg}, {scale})")
                    fp = out_dir / f"{slug}_p{pg:02d}_after.png"
                    page.locator("#c").screenshot(path=str(fp))
                    after_shots[pg] = fp

                info_b = page.evaluate(f"window.loadDoc('/b_{idx}.pdf')")
                before_shots = {}
                for pg in target_pages:
                    if pg <= info_b["numPages"]:
                        page.evaluate(f"window.renderPage({pg}, {scale})")
                        fp = out_dir / f"{slug}_p{pg:02d}_before.png"
                        page.locator("#c").screenshot(path=str(fp))
                        before_shots[pg] = fp

                sections.append({
                    "title": title,
                    "num_pages": info_a["numPages"],
                    "pages": target_pages,
                    "before": before_shots,
                    "after": after_shots,
                })
                print(f"[Playwright pdf.js] {title}: {len(target_pages)} halaman bergambar dipotret ({target_pages})")
            browser.close()
    finally:
        httpd.shutdown()

    if console_errors:
        print("PERINGATAN GALAT KONSOL:", console_errors)
    else:
        print("[Playwright pdf.js] 0 galat konsol/halaman.")

    # Susun galeri HTML mandiri dengan data-URI agar dapat dibuka langsung di Preview/Artifact
    cards_html = []
    total_pages = sum(len(s["pages"]) for s in sections)
    for sec in sections:
        cards_html.append(f'<h2>{sec["title"]} ({len(sec["pages"])} halaman bergambar dari {sec["num_pages"]} hal.)</h2>')
        for pg in sec["pages"]:
            b_uri = ""
            if pg in sec["before"]:
                b_uri = "data:image/png;base64," + base64.b64encode(sec["before"][pg].read_bytes()).decode()
            a_uri = "data:image/png;base64," + base64.b64encode(sec["after"][pg].read_bytes()).decode()
            cards_html.append(f"""
            <div class="pair">
              <div class="ph"><span>{sec["title"]} &middot; Halaman {pg}</span></div>
              <div class="grid">
                <figure><figcaption class="bad">Sebelum (commit 43b468a)</figcaption><img src="{b_uri}" loading="lazy"></figure>
                <figure><figcaption class="ok">Sesudah (Evaluasi v7)</figcaption><img src="{a_uri}" loading="lazy"></figure>
              </div>
            </div>""")

    html = f"""<!DOCTYPE html>
<html lang="id"><head><meta charset="utf-8">
<title>Galeri Verifikasi Playwright (pdf.js) EL3009 Edisi v7</title>
<style>
body {{ font-family: system-ui, -apple-system, sans-serif; margin: 0; padding: 24px; background: #f1f5f9; color: #0f172a; }}
header {{ max-width: 1360px; margin: 0 auto 24px; background: #fff; border: 1px solid #cbd5e1; border-radius: 10px; padding: 18px 22px; }}
h1 {{ margin: 0 0 6px; font-size: 20px; color: #004b76; }}
.meta {{ font-size: 13px; color: #475569; }}
main {{ max-width: 1360px; margin: 0 auto; }}
h2 {{ margin: 28px 0 12px; font-size: 16px; color: #004b76; border-bottom: 2px solid #0072b2; padding-bottom: 4px; }}
.pair {{ background: #fff; border: 1px solid #cbd5e1; border-radius: 8px; margin-bottom: 18px; overflow: hidden; }}
.ph {{ background: #e2e8f0; padding: 8px 14px; font-weight: 600; font-size: 13px; color: #1e293b; }}
.grid {{ display: grid; grid-template-columns: 1fr 1fr; gap: 12px; padding: 12px; }}
figure {{ margin: 0; border: 1px solid #e2e8f0; border-radius: 6px; overflow: hidden; background: #fff; }}
figcaption {{ padding: 6px 10px; font-size: 12px; font-weight: 600; }}
figcaption.bad {{ background: #fef2f2; color: #991b1b; border-bottom: 1px solid #fecaca; }}
figcaption.ok {{ background: #ecfdf5; color: #065f46; border-bottom: 1px solid #a7f3d0; }}
img {{ width: 100%; height: auto; display: block; }}
</style></head><body>
<header>
  <h1>Galeri Verifikasi Playwright (Chromium + pdf.js, {args.dpi} DPI) &middot; EL3009 Edisi v7</h1>
  <div class="meta">Total dokumen: {len(sections)} &middot; Total halaman bergambar dipotret: {total_pages} &middot; Galat konsol Playwright: {len(console_errors)}</div>
</header>
<main>{"".join(cards_html)}</main>
</body></html>"""
    pathlib.Path(args.html).write_text(html, encoding="utf-8")
    print(f"[Playwright pdf.js] Galeri HTML tersimpan di {args.html}")


if __name__ == "__main__":
    main()
