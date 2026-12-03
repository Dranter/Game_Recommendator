from fastapi import FastAPI, HTTPException, Query
from db import conexion
from recommender import construir_modelo, recomendar

ids, nombres, matriz = construir_modelo()
app = FastAPI()

# @app.get("/recommend/{game_id}"): decorador Las llaves {game_id} marcan una parte variable de la ruta: 
# /recommend/3498 y /recommend/3328 entran en el mismo endpoint, con distinto valor.
@app.get("/")
def read_root():
    return {"message": "Hola Draanter, el servidor funciona"}


@app.get("/recommend/{game_id}")
# def recommend(game_id: int): FastAPI toma el valor de la URL y se lo pasa a la función como parámetro. 
# El : int es un type hint, y aquí sí tiene efecto. FastAPI convierte el texto de la URL a entero y, si 
# alguien escribe /recommend/abc, responde con un error 422 sin que tú programes nada. Es la validación 
# automática
def recommend(game_id: int):
    # with conexion.cursor() as cursor:: crea un cursor para esta petición y lo 
    # cierra solo al salir del bloque with. Es más limpio que abrir y cerrar a mano.
    with conexion.cursor() as cursor:
        cursor.execute("SELECT 1 FROM games WHERE id = %s", (game_id,))
        if cursor.fetchone() is None:
            raise HTTPException(status_code=404, detail=f"Juego {game_id} no encontrado")
    
        cursor.execute(
            """SELECT g.id, g.name, g.rating, COUNT(*) AS generos_compartidos
            FROM games g
            JOIN game_genres gg ON gg.game_id = g.id
            WHERE gg.genre_id IN (
                SELECT genre_id FROM game_genres WHERE game_id = %(game_id)s
            )
            AND g.id <> %(game_id)s
            GROUP BY g.id, g.name, g.rating
            ORDER BY generos_compartidos DESC, g.rating DESC NULLS LAST
            LIMIT 10
            """,
            {"game_id": game_id}
        )
        # %(game_id)s y {"game_id": game_id}: son placeholders con nombre. Como el id se usa dos veces en
        # la consulta, así lo pasas una sola vez en vez de repetirlo en una tupla. Sigue siendo seguro frente 
        # a SQL injection, igual que %s.
        filas = cursor.fetchall()

    return [
            {
                "id": fila[0],
                "name": fila[1],
                "rating": fila[2],
                "generos_compartidos": fila[3],
            }
            for fila in filas
        ]
# por ahora devuelve la lista de tuplas tal cual. FastAPI la convierte a JSON.
# endpoint para utilizar search (por palabras) en vez de por id
@app.get("/search")
def search(name: str = Query(min_length=2)):
    with conexion.cursor() as cursor:
        cursor.execute(
            """SELECT id, name, released, rating
            FROM games
            WHERE name ILIKE %s
            ORDER BY added DESC NULLS LAST
            LIMIT 10
            """,
            (f"%{name}%",)
        )
        filas = cursor.fetchall()
    return [
        {"id": fila[0], "name": fila[1], "released": fila[2], "rating": fila[3]}
        for fila in filas
    ]

# El modelo se construye una sola vez, al arrancar. Si después ejecutas ingest.py y añades 
# juegos, tienes que reiniciar el servidor para que los vea.

# Los juegos sin tags no entran en el modelo, así que para ellos el 404 dice 
# "no encontrado o sin tags". Es una simplificación aceptable por ahora.
@app.get("/recommend-tags/{game_id}")
def recommend_tags(game_id: int):
    resultado = recomendar(game_id, ids, nombres, matriz)
    if resultado is None:
        raise HTTPException(status_code=404, detail=f"Juego {game_id} no encontrado o sin tags")
    return resultado