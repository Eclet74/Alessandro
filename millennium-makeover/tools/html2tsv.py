import sys, re, html
raw = open(sys.argv[1], encoding='utf-8', errors='replace').read()
raw = re.sub(r'<script.*?</script>', ' ', raw, flags=re.S|re.I)
raw = re.sub(r'<style.*?</style>', ' ', raw, flags=re.S|re.I)
# celle -> TAB, righe -> newline
raw = re.sub(r'</t[dh]>', '\t', raw, flags=re.I)
raw = re.sub(r'</tr>', '\n', raw, flags=re.I)
raw = re.sub(r'<[^>]+>', '', raw)
raw = html.unescape(raw)
for line in raw.splitlines():
    cells = [c.strip() for c in line.split('\t')]
    if sum(1 for c in cells if c) >= 3:   # solo righe-tabella
        print('\t'.join(cells).rstrip('\t'))
