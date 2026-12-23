from pathlib import Path
import sqlite3, csv
root=Path(__file__).resolve().parents[1]
db=sqlite3.connect(root / 'data/processed/rides.sqlite')
out=root / 'sql/results'; out.mkdir(exist_ok=True)
buf=''; n=0
for line in (root / 'sql/business_analysis.sql').read_text(encoding='utf8').splitlines(keepends=True):
    buf += line
    if sqlite3.complete_statement(buf):
        cur=db.execute(buf); buf=''
        if cur.description:
            n += 1; rows=cur.fetchall()
            with (out / ('q{:02d}.csv'.format(n))).open('w',newline='',encoding='utf8') as f:
                w=csv.writer(f); w.writerow([c[0] for c in cur.description]); w.writerows(rows)
            print('Q{:02d}: {} rows'.format(n,len(rows)))
assert n==21, n
db.commit(); db.close()
