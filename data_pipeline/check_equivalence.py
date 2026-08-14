import sqlite3
import pandas as pd
from collections import Counter
from pathlib import Path

db = Path(__file__).parent / 'books.db'
conn = sqlite3.connect(db)

q_join = "SELECT b.title, b.rating, c.category_name, b.price_inr FROM books b JOIN categories c ON b.category_id = c.category_id;"
df_sql = pd.read_sql(q_join, conn)

df_books = pd.read_sql('SELECT rowid as book_id, title, price_inr, rating, in_stock, category_id FROM books', conn)
df_cats = pd.read_sql('SELECT category_id, category_name FROM categories', conn)
df_merged = df_books.merge(df_cats, how='left', left_on='category_id', right_on='category_id')
df_merged = df_merged[['title', 'rating', 'category_name', 'price_inr']]

df_sql_sorted = df_sql.sort_values(['rating', 'title'], ascending=[False, True]).head(20).reset_index(drop=True)
df_merged_sorted = df_merged.sort_values(['rating', 'title'], ascending=[False, True]).head(20).reset_index(drop=True)

print('SQL top 20:')
print(df_sql_sorted.to_string(index=False))
print('\nPandas top 20:')
print(df_merged_sorted.to_string(index=False))

cs = Counter([tuple(x) for x in df_sql_sorted.fillna('').to_numpy()])
cp = Counter([tuple(x) for x in df_merged_sorted.fillna('').to_numpy()])

print('\nOnly in SQL:')
for r,c in (cs-cp).items():
    if c>0:
        print(c, r)
print('\nOnly in Pandas:')
for r,c in (cp-cs).items():
    if c>0:
        print(c, r)
