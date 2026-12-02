import os
import psycopg2
from dotenv import load_dotenv

load_dotenv()

db_host = os.getenv("DB_HOST")
db_port = os.getenv("DB_PORT")
db_name = os.getenv("DB_NAME")
db_user = os.getenv("DB_USER")
db_password = os.getenv("DB_PASSWORD")
rawg_api_key = os.getenv("RAWG_API_KEY")

conexion = psycopg2.connect(
    host=db_host,
    port=db_port,
    dbname=db_name,
    user=db_user,
    password=db_password
)

cursor = conexion.cursor()

if __name__ == "__main__":
    cursor.execute("SELECT * FROM games")
    resultados = cursor.fetchall()
    print(resultados)
    conexion.close()



