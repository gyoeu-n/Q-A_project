import psycopg
import main1

# Connect to PostgreSQL database
DB_HOST = "localhost"   # @param {type : "string"}
DB_PORT = "5432"        # @param {type : "string"}
DB_NAME = "study_db"     # @param {type : "string"}
DB_USER = "study_user"     # @param {type : "string"}
DB_PASSWORD = "password" # @param {type : "string"}


# postgreSQL 연결 위한 함수
def get_db_connection():
    return psycopg.connect(
        host = DB_HOST, 
        port = DB_PORT,
        dbname = DB_NAME,
        user = DB_USER,
        password = DB_PASSWORD,
    )
#conn = get_db_connection()
#cur = conn.cursor()

query = """
WITH pgv AS (
    SELECT embedding
      FROM document_embeddings JOIN documents USING (id)
     WHERE content LIKE %s
     LIMIT 1
)
SELECT title, content
  FROM document_embeddings
  JOIN documents USING (id)
 WHERE embedding <-> (SELECT embedding FROM pgv) < 0.3;""", (main1.TextData)
#cur.execute(query)

#results = cur.fetchall()
#print((results))