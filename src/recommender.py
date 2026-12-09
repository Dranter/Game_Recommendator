from src.db import conexion
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np

# .tolist() convierte los arrays de NumPy en listas normales de Python, 
# para que el game_id not in ids de recomendar siga funcionando.
def cargar_embeddings(ruta):
    datos = np.load(ruta)
    return datos["ids"].tolist(), datos["nombres"].tolist(), datos["embeddings"]

# construir_modelo(): es tu tfidf.py metido en una función. Devuelve las tres 
# piezas que luego necesita recomendar.

# recomendar(...): devuelve None si el juego no está en el modelo. 
# Eso nos permite decidir el 404 en main.py, y no dentro de la lógica del recomendador.
#  Cada archivo se queda con su responsabilidad.

# float(...): scikit-learn devuelve tipos de NumPy, y convertirlos a float de Python evita
# problemas al serializar a JSON.

# n + 1: el + 1 compensa el [1:...] que descarta al propio juego.

def construir_modelo():
    with conexion.cursor() as cursor:
        cursor.execute(
            """SELECT g.id, g.name, STRING_AGG(t.name, '|') AS tags
            FROM games g
            JOIN game_tags gt ON gt.game_id = g.id
            JOIN tags t ON t.id = gt.tag_id
            GROUP BY g.id, g.name
            ORDER BY g.id
            """
        )
        filas = cursor.fetchall()

    ids = [fila[0] for fila in filas]
    nombres = [fila[1] for fila in filas]
    documentos = [fila[2] for fila in filas]

    vectorizador = TfidfVectorizer(
        tokenizer=lambda texto: texto.split("|"),
        token_pattern=None,
    )
    matriz = vectorizador.fit_transform(documentos)
    return ids, nombres, matriz


def recomendar(game_id, ids, nombres, matriz, n=10):
    if game_id not in ids:
        return None
    posicion = ids.index(game_id)
    similitudes = cosine_similarity(matriz[posicion:posicion + 1], matriz).flatten()
    mejores = similitudes.argsort()[::-1][1:n + 1]
    return [
        {"id": ids[i], "name": nombres[i], "similitud": round(float(similitudes[i]), 3)}
        for i in mejores
    ]


def recomendar_por_generos(game_id, n=10):
    with conexion.cursor() as cursor:
        cursor.execute("SELECT 1 FROM games WHERE id = %s", (game_id,))
        if cursor.fetchone() is None:
            return None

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
            LIMIT %(n)s
            """,
            {"game_id": game_id, "n": n}
        )
        filas = cursor.fetchall()

    return [
        {"id": f[0], "name": f[1], "rating": f[2], "generos_compartidos": f[3]}
        for f in filas
    ]