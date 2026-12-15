import markdown

with open('relatorio.md', 'r', encoding='utf-8') as f:
    md_content = f.read()

html_body = markdown.markdown(md_content, extensions=['tables', 'fenced_code'])

html = f"""<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<title>Relatório — Monitor Ambiental</title>
<style>
  body {{ font-family: Arial, sans-serif; font-size: 13px; margin: 60px auto; max-width: 860px; line-height: 1.7; color: #222; }}
  h1 {{ font-size: 22px; border-bottom: 2px solid #333; padding-bottom: 8px; }}
  h2 {{ font-size: 17px; border-bottom: 1px solid #ccc; padding-bottom: 4px; margin-top: 32px; color: #1a1a1a; }}
  h3 {{ font-size: 14px; margin-top: 22px; color: #333; }}
  pre {{ background: #f5f5f5; padding: 12px; border-radius: 4px; font-size: 11.5px; overflow-x: auto; border-left: 3px solid #aaa; }}
  code {{ background: #f0f0f0; padding: 1px 5px; border-radius: 3px; font-size: 11.5px; }}
  pre code {{ background: none; padding: 0; }}
  table {{ border-collapse: collapse; width: 100%; margin: 14px 0; font-size: 12px; }}
  th, td {{ border: 1px solid #ccc; padding: 7px 11px; text-align: left; }}
  th {{ background: #eee; font-weight: bold; }}
  tr:nth-child(even) {{ background: #fafafa; }}
  ul, ol {{ margin: 8px 0; padding-left: 26px; }}
  hr {{ border: none; border-top: 1px solid #ddd; margin: 24px 0; }}
  @media print {{
    body {{ margin: 0; max-width: 100%; }}
    pre {{ white-space: pre-wrap; }}
  }}
</style>
</head>
<body>
{html_body}
</body>
</html>"""

with open('relatorio.html', 'w', encoding='utf-8') as f:
    f.write(html)

print("relatorio.html gerado com sucesso")
