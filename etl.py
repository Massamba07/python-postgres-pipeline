import os
import time
import psycopg2

DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = int(os.getenv("DB_PORT", "5432"))
DB_NAME = os.getenv("DB_NAME", "appdb")
DB_USER = os.getenv("DB_USER", "app")
DB_PASSWORD = os.getenv("DB_PASSWORD", "app")

ROWS = [
    ("BTC", 43000.12),
    ("ETH", 2300.55),
    ("SOL", 98.10),
]

def main():
    for attempt in range(20):
        try:
            conn = psycopg2.connect(
                host=DB_HOST,
                port=DB_PORT,
                dbname=DB_NAME,
                user=DB_USER,
                password=DB_PASSWORD,
            )
            break
        except Exception as e:
            print(f"[{attempt+1}/20] DB not ready yet: {e}")
            time.sleep(1)
    else:
        raise RuntimeError("Impossible de se connecter à PostgreSQL")

    conn.autocommit = True

    with conn.cursor() as cur:
        cur.execute("""
            CREATE TABLE IF NOT EXISTS prices (
                id SERIAL PRIMARY KEY,
                symbol TEXT NOT NULL,
                price_usd NUMERIC NOT NULL,
                created_at TIMESTAMPTZ DEFAULT now()
            );
        """)

        cur.executemany(
            "INSERT INTO prices (symbol, price_usd) VALUES (%s, %s);",
            ROWS
        )

        cur.execute("SELECT id, symbol, price_usd, created_at FROM prices ORDER BY id DESC LIMIT 10;")
        rows = cur.fetchall()

    conn.close()

    print("\n✅ Données insérées. Dernières lignes :")
    for r in rows:
        print(r)

if __name__ == "__main__":
    main()
