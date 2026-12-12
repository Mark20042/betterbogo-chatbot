# One-off typesetter for IMPLEMENTATION-PLAN.md. Deleted after the PDF is written.
import html
import re
from pathlib import Path

src = Path(r"D:\betterbogo-chatbot\IMPLEMENTATION-PLAN.md").read_text(encoding="utf-8")
lines = src.splitlines()

def inline(text: str) -> str:
    text = html.escape(text)
    text = re.sub(r"`([^`]+)`", r"<code>\1</code>", text)
    text = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(
        r"\[([^\]]+)\]\(([^)]+)\)",
        r'<a href="\2">\1</a>',
        text,
    )
    return text

body = []
i = 0
# Skip the h1; the cover carries the title.
if lines and lines[0].startswith("# "):
    i = 1

while i < len(lines):
    line = lines[i]
    if not line.strip():
        i += 1
        continue
    if line.strip() == "---":
        body.append("<hr>")
        i += 1
        continue
    if line.startswith("```"):
        i += 1
        buf = []
        while i < len(lines) and not lines[i].startswith("```"):
            buf.append(html.escape(lines[i]))
            i += 1
        i += 1
        body.append("<pre><code>" + "\n".join(buf) + "</code></pre>")
        continue
    if line.startswith("### "):
        body.append(f"<h3>{inline(line[4:])}</h3>")
        i += 1
        continue
    if line.startswith("## "):
        body.append(f"<h2>{inline(line[3:])}</h2>")
        i += 1
        continue
    if line.startswith("|"):
        rows = []
        while i < len(lines) and lines[i].startswith("|"):
            rows.append(lines[i])
            i += 1
        parsed = []
        for row in rows:
            cells = [c.strip() for c in row.strip().strip("|").split("|")]
            parsed.append(cells)
        if len(parsed) >= 2 and all(set(c) <= set("-: ") for c in parsed[1]):
            header, data = parsed[0], parsed[2:]
        else:
            header, data = None, parsed
        parts = ["<table>"]
        if header:
            parts.append("<thead><tr>" + "".join(f"<th>{inline(c)}</th>" for c in header) + "</tr></thead>")
        parts.append("<tbody>")
        for row in data:
            parts.append("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in row) + "</tr>")
        parts.append("</tbody></table>")
        body.append("".join(parts))
        continue
    if line.startswith("- "):
        items = []
        while i < len(lines) and lines[i].startswith("- "):
            items.append(f"<li>{inline(lines[i][2:])}</li>")
            i += 1
        body.append("<ul>" + "".join(items) + "</ul>")
        continue
    if re.match(r"^\d+\. ", line):
        items = []
        while i < len(lines) and re.match(r"^\d+\. ", lines[i]):
            items.append("<li>" + inline(re.sub(r"^\d+\. ", "", lines[i])) + "</li>")
            i += 1
        body.append("<ol>" + "".join(items) + "</ol>")
        continue
    para = [line]
    i += 1
    while i < len(lines) and lines[i].strip() and not lines[i].startswith(("#", "-", "|", "```", "---")) and not re.match(r"^\d+\. ", lines[i]):
        para.append(lines[i])
        i += 1
    body.append("<p>" + inline(" ".join(para)) + "</p>")

document = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>BetterBogo PDF RAG Chatbot — Implementation Plan</title>
<style>
  @page {{
    size: A4;
    margin: 16mm 15mm 18mm 15mm;
    @bottom-left {{
      content: "BetterBogo  ·  PDF RAG chatbot";
      font-family: "Segoe UI", sans-serif;
      font-size: 9pt;
      color: #5e6d64;
    }}
    @bottom-right {{
      content: counter(page);
      font-family: "Segoe UI", sans-serif;
      font-size: 9pt;
      color: #5e6d64;
    }}
  }}
  @page :first {{
    margin: 0;
    @bottom-left {{ content: none; }}
    @bottom-right {{ content: none; }}
  }}
  * {{ box-sizing: border-box; }}
  html, body {{
    margin: 0;
    padding: 0;
    color: #1c2820;
    font-family: "Segoe UI", Calibri, sans-serif;
    font-size: 10.5pt;
    line-height: 1.45;
  }}
  .cover {{
    page-break-after: always;
    height: 297mm;
    background: #24382c;
    color: #f4f7f2;
    padding: 28mm 20mm 22mm;
    position: relative;
  }}
  .cover .eyebrow {{
    font-family: Consolas, "Courier New", monospace;
    letter-spacing: 0.16em;
    font-size: 10pt;
    color: #c5d5c4;
    margin: 0 0 18mm;
  }}
  .cover h1 {{
    font-size: 34pt;
    line-height: 1.05;
    font-weight: 650;
    margin: 0 0 8mm;
    letter-spacing: -0.02em;
    max-width: 150mm;
  }}
  .cover .deck {{
    font-size: 13pt;
    line-height: 1.4;
    color: #d7e4d6;
    max-width: 150mm;
    margin: 0 0 16mm;
  }}
  .facts {{
    display: flex;
    gap: 8mm;
    margin-top: 8mm;
  }}
  .fact {{
    flex: 1;
    border-top: 2px solid #8faf8a;
    padding-top: 4mm;
  }}
  .fact b {{
    display: block;
    font-size: 12pt;
    margin-bottom: 1.5mm;
  }}
  .fact span {{
    display: block;
    color: #d7e4d6;
    font-size: 10pt;
  }}
  .cover .meta {{
    position: absolute;
    left: 20mm;
    right: 20mm;
    bottom: 18mm;
    font-size: 10pt;
    color: #c5d5c4;
  }}
  .content {{ padding: 0; }}
  h2 {{
    font-size: 15pt;
    line-height: 1.2;
    color: #1f3d2c;
    margin: 8mm 0 3mm;
    padding-top: 2mm;
    border-top: 2.5px solid #3a5a40;
    page-break-after: avoid;
  }}
  h3 {{
    font-size: 12pt;
    color: #24382c;
    margin: 5mm 0 2mm;
    page-break-after: avoid;
  }}
  p {{ margin: 0 0 2.6mm; }}
  ul, ol {{ margin: 0 0 3mm; padding-left: 5.5mm; }}
  li {{ margin: 0 0 1.2mm; }}
  a {{ color: #1f4d32; text-decoration: none; }}
  code {{
    font-family: Consolas, "Courier New", monospace;
    font-size: 9pt;
    background: #eef3ec;
    padding: 0 1mm;
  }}
  pre {{
    background: #f4f7f2;
    border: 1px solid #d5e0d4;
    border-left: 3px solid #3a5a40;
    padding: 3mm 3.5mm;
    margin: 0 0 3.5mm;
    white-space: pre-wrap;
    word-break: break-word;
    page-break-inside: avoid;
  }}
  pre code {{ background: transparent; padding: 0; font-size: 8.4pt; line-height: 1.35; }}
  table {{
    width: 100%;
    border-collapse: collapse;
    margin: 0 0 4mm;
    page-break-inside: avoid;
    font-size: 9pt;
    line-height: 1.35;
  }}
  th {{
    text-align: left;
    background: #3a5a40;
    color: #f4f7f2;
    font-weight: 650;
    padding: 1.6mm 2mm;
    vertical-align: top;
  }}
  td {{
    padding: 1.5mm 2mm;
    vertical-align: top;
    border-bottom: 1px solid #d5e0d4;
  }}
  tr:nth-child(even) td {{ background: #f6f8f4; }}
  hr {{ border: 0; border-top: 1px solid #d5e0d4; margin: 4mm 0; }}
  strong {{ font-weight: 650; }}
</style>
</head>
<body>
  <section class="cover">
    <p class="eyebrow">CITY OF BOGO, CEBU</p>
    <h1>PDF RAG chatbot implementation plan</h1>
    <p class="deck">A Rust service that answers from published pages, cites the PDF, and runs on Heroku. The civic portal and the budget portal stay on Vercel.</p>
    <div class="facts">
      <div class="fact"><b>Rust</b><span>One binary. Serve, migrate, and ingest.</span></div>
      <div class="fact"><b>PDFs</b><span>City files first, then cited budget pages.</span></div>
      <div class="fact"><b>Heroku</b><span>Always-on web dyno and Postgres.</span></div>
    </div>
    <p class="meta">12 December 2026<br>Plan only. Implementation starts at phase 1.<br>Sources: BetterBogo civic portal and Bogo City Budget Transparency Portal.</p>
  </section>
  <article class="content">
    {"".join(body)}
  </article>
</body>
</html>
"""

out = Path(r"D:\betterbogo-chatbot\_plan_print.html")
out.write_text(document, encoding="utf-8")
print(out, "chars", len(document))
