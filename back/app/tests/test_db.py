# test_db.py
import psycopg2

try:
    conn = psycopg2.connect(
        host="localhost",
        port=5432,
        database="roadcopdb",
        user="postgres",
        password=""
    )
    print("✅ DB 연결 성공!")
    conn.close()
except Exception as e:
    print(f"❌ DB 연결 실패: {e}")