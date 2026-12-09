from fastapi import FastAPI, HTTPException, Query
from fastapi.staticfiles import StaticFiles
from src.db import conexion
from typing import Literal
from src.recommender import construir_modelo, recomendar, cargar_embeddings, recomendar_por_generos


app = FastAPI()

# Los modelos se cargan una sola vez, al arrancar el servidor
modelos = {
    "tfidf": construir_modelo(),
    "emb-tags": cargar_embeddings("artifacts/emb_tags.npz"),
    "emb-desc": cargar_embeddings("artifacts/emb_desc.npz"),
}


# @app.get("/recommend/{game_id}"): decorador Las llaves {game_id} marcan una parte variable de la ruta: 
# /recommend/3498 y /recommend/3328 entran en el mismo endpoint, con distinto valor.
@app.get("/")
def read_root():
    return {"message": "Hola Draanter, el servidor funciona"}


@app.get("/recommend/{game_id}")
def recommend(game_id: int):
    resultado = recomendar_por_generos(game_id)
    if resultado is None:
        raise HTTPException(status_code=404, detail=f"Juego {game_id} no encontrado")
    return resultado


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


@app.get("/recommend-ml/{game_id}")
def recommend_ml(
    game_id: int,
    metodo: Literal["tfidf", "emb-tags", "emb-desc"] = "emb-desc",
):
    ids, nombres, matriz = modelos[metodo]
    resultado = recomendar(game_id, ids, nombres, matriz)
    if resultado is None:
        raise HTTPException(
            status_code=404,
            detail=f"Juego {game_id} no encontrado o sin datos para {metodo}",
        )
    return resultado
# app.mount("/app", StaticFiles(...)): le dice a FastAPI que todo lo que llegue a /app/... 
# se sirva como archivos de la carpeta web/. Con html=True, /app/ devuelve index.html. 
# El directory="web" es una ruta relativa, así que hay que arrancar siempre desde la raíz 
# del proyecto, como ya hacemos.
app.mount("/app", StaticFiles(directory="web", html=True), name="web")