import os
from data_pipeline import scraper
import pandas as pd
import sqlite3
from sqlite3 import Connection
import math

DB_PATH = os.path.join(os.path.dirname(__file__), 'books.db')
CONVERSION_RATE = 105.50  # 1 GBP = 105.50 INR (project constant)


def clean_records(raw_books):
    rows = []
    for r in raw_books:
        title = r.get('title') or r.get('title')
        category = r.get('category')
        # price: '£51.77'
        price_raw = r.get('price_raw')
        price_gbp = None
        if price_raw:
            try:
                price_gbp = float(price_raw.replace('£', '').strip())
            except Exception:
                price_gbp = None

        # rating from class list like ['star-rating', 'Three']
        rating = None
        cls = r.get('rating_class') or []
        words = [c for c in cls if c != 'star-rating']
        if words:
            mapping = {'One': 1, 'Two': 2, 'Three': 3, 'Four': 4, 'Five': 5}
            rating = mapping.get(words[0], None)

        availability = r.get('availability_raw') or ''
        in_stock = None
        if availability:
            in_stock = 'In stock' in availability

        rows.append({
            'title': title,
            'category': category,
            'price_gbp': price_gbp,
            'rating': rating,
            'in_stock': in_stock,
        })

    df = pd.DataFrame(rows)

    # Drop rows missing title or category
    df = df.dropna(subset=['title', 'category'])

    # Impute numeric columns with median where parsing failed
    for col in ['price_gbp', 'rating']:
        if df[col].isnull().any():
            med = df[col].median()
            df[col] = df[col].fillna(med)

    # Ensure types
    df['price_gbp'] = df['price_gbp'].astype(float)
    df['rating'] = df['rating'].astype(int)
    df['in_stock'] = df['in_stock'].fillna(False).astype(bool)

    df['price_inr'] = (df['price_gbp'] * CONVERSION_RATE).round(2)

    return df


def create_schema(conn: Connection):
    cur = conn.cursor()
    cur.execute('''
    CREATE TABLE IF NOT EXISTS categories(
        category_id INTEGER PRIMARY KEY,
        category_name TEXT UNIQUE
    );
    ''')
    cur.execute('''
    CREATE TABLE IF NOT EXISTS books(
        book_id INTEGER PRIMARY KEY,
        title TEXT,
        price_gbp REAL,
        price_inr REAL,
        rating INTEGER,
        in_stock INTEGER,
        category_id INTEGER,
        FOREIGN KEY(category_id) REFERENCES categories(category_id)
    );
    ''')
    conn.commit()


def load_into_db(conn: Connection, df: pd.DataFrame):
    cur = conn.cursor()
    # upsert categories
    categories = df['category'].unique().tolist()
    cat_id = {}
    for c in categories:
        cur.execute('INSERT OR IGNORE INTO categories(category_name) VALUES (?)', (c,))
    conn.commit()
    cur.execute('SELECT category_id, category_name FROM categories')
    for cid, cname in cur.fetchall():
        cat_id[cname] = cid

    # insert books
    for _, row in df.iterrows():
        cur.execute('''INSERT INTO books(title, price_gbp, price_inr, rating, in_stock, category_id)
        VALUES (?, ?, ?, ?, ?, ?)''', (
            row['title'], float(row['price_gbp']), float(row['price_inr']), int(row['rating']), int(row['in_stock']), cat_id[row['category']]
        ))
    conn.commit()


def run_queries(conn: Connection, out_dir: str):
    os.makedirs(out_dir, exist_ok=True)
    queries = []

    q1 = ("All books priced under 20 GBP", "SELECT title, price_gbp FROM books WHERE price_gbp < 20 ORDER BY price_gbp ASC;")
    q2 = ("Top 10 most expensive books", "SELECT title, price_gbp FROM books ORDER BY price_gbp DESC LIMIT 10;")
    q3 = ("Distinct categories", "SELECT DISTINCT category_name FROM categories;")
    q4 = ("Books with rating between 4 and 5", "SELECT title, rating FROM books WHERE rating BETWEEN 4 AND 5 ORDER BY rating DESC;")
    q5 = ("Join: books with category (full)", "SELECT b.title, b.rating, c.category_name, b.price_inr FROM books b JOIN categories c ON b.category_id = c.category_id;")

    queries.extend([q1, q2, q3, q4, q5])

    results = {}
    for name, q in queries:
        df = pd.read_sql(q, conn)
        fname = os.path.join(out_dir, f"{name.replace(' ', '_')}.csv")
        df.to_csv(fname, index=False)
        results[name] = df
    return results


def main():
    print('Starting scrape (this script will request pages from books.toscrape.com)')
    raw = scraper.scrape_books(60, max_pages=10)
    print(f'Raw items fetched: {len(raw)}')
    df = clean_records(raw)
    print(f'Cleaned rows: {len(df)}')
    # remove existing DB to ensure idempotent runs (avoids duplicate inserts)
    try:
        if os.path.exists(DB_PATH):
            os.remove(DB_PATH)
    except Exception:
        pass

    conn = sqlite3.connect(DB_PATH)
    create_schema(conn)
    load_into_db(conn, df)
    print(f'Database written to: {DB_PATH}')

    out = run_queries(conn, os.path.join(os.path.dirname(__file__), 'query_outputs'))
    print('Queries executed and saved to query_outputs/')

    # Read back two queries into pandas and reproduce join via merge
    # read full join from SQL then apply the same sorting+limit in pandas for deterministic comparison
    q_join = "SELECT b.title, b.rating, c.category_name, b.price_inr FROM books b JOIN categories c ON b.category_id = c.category_id;"
    df_sql = pd.read_sql(q_join, conn)

    # load tables and merge in-memory
    df_books = pd.read_sql('SELECT rowid as book_id, title, price_inr, rating, in_stock, category_id FROM books', conn)
    df_cats = pd.read_sql('SELECT category_id, category_name FROM categories', conn)
    df_merged = df_books.merge(df_cats, how='left', left_on='category_id', right_on='category_id')
    df_merged = df_merged[['title', 'rating', 'category_name', 'price_inr']]

    # sort both deterministically (rating desc, title asc) and take top 20
    df_sql_sorted = df_sql.sort_values(['rating', 'title'], ascending=[False, True]).head(20).reset_index(drop=True)
    df_merged_sorted = df_merged.sort_values(['rating', 'title'], ascending=[False, True]).head(20).reset_index(drop=True)

    # Save comparison
    # sort both deterministically (rating desc, title asc) and take top 20
    df_sql_sorted = df_sql.sort_values(['rating', 'title'], ascending=[False, True]).head(20).reset_index(drop=True)
    df_merged_sorted = df_merged.sort_values(['rating', 'title'], ascending=[False, True]).head(20).reset_index(drop=True)

    # Save comparison files
    df_sql_sorted.to_csv(os.path.join(os.path.dirname(__file__), 'query_outputs', 'join_sql.csv'), index=False)
    df_merged_sorted.to_csv(os.path.join(os.path.dirname(__file__), 'query_outputs', 'join_pandas.csv'), index=False)

    # compare as multisets of row tuples (order-insensitive, but respects duplicates)
    from collections import Counter
    sql_rows = [tuple(x) for x in df_sql_sorted.fillna('').to_numpy()]
    pandas_rows = [tuple(x) for x in df_merged_sorted.fillna('').to_numpy()]
    equal = Counter(sql_rows) == Counter(pandas_rows)
    print('Join results equivalent (multiset compare):', equal)
    if not equal:
        cs = Counter(sql_rows)
        cp = Counter(pandas_rows)
        print('Only in SQL:')
        for r, c in (cs - cp).items():
            if c > 0:
                print(c, r)
        print('\nOnly in Pandas:')
        for r, c in (cp - cs).items():
            if c > 0:
                print(c, r)


if __name__ == '__main__':
    main()
