import sqlite3
from pathlib import Path

db = Path(__file__).parent / 'books.db'
conn = sqlite3.connect(db)
cur = conn.cursor()

cur.execute('SELECT COUNT(*) FROM books')
print('books count:', cur.fetchone()[0])
cur.execute('SELECT COUNT(DISTINCT title) FROM books')
print('distinct titles:', cur.fetchone()[0])

print('\nTop 30 by rating,title (SQL):')
for row in cur.execute("SELECT b.title, b.rating, c.category_name FROM books b JOIN categories c ON b.category_id=c.category_id ORDER BY b.rating DESC, b.title ASC LIMIT 30"):
    print(row)

print('\nTop 30 by pandas-logic (load & merge):')
rows = []
for row in cur.execute('SELECT rowid as book_id, title, price_inr, rating, in_stock, category_id FROM books'):
    rows.append(row)
 # emulate pandas merge and sort
import pandas as pd
df_books = pd.DataFrame(rows, columns=['book_id','title','price_inr','rating','in_stock','category_id'])
df_cats = pd.read_sql('SELECT category_id, category_name FROM categories', conn)
df = df_books.merge(df_cats, how='left', on='category_id')
df_sorted = df.sort_values(['rating','title'], ascending=[False, True]).head(30)
print(df_sorted[['title','rating','category_name']].to_string(index=False))
