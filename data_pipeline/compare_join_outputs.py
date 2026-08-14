import pandas as pd
from collections import Counter
from pathlib import Path

base = Path(__file__).parent
sql = pd.read_csv(base / 'query_outputs' / 'join_sql.csv').fillna('')
pandas = pd.read_csv(base / 'query_outputs' / 'join_pandas.csv').fillna('')

cs = Counter([tuple(x) for x in sql.to_numpy()])
cp = Counter([tuple(x) for x in pandas.to_numpy()])

only_sql = cs - cp
only_pandas = cp - cs

print('Only in SQL (row -> count):')
for r, c in only_sql.items():
    print(c, r)

print('\nOnly in Pandas (row -> count):')
for r, c in only_pandas.items():
    print(c, r)
