import time
import requests
from src.db import cursor, conexion, rawg_api_key


def guardar_juego(juego):
    """Guarda un juego y sus géneros/plataformas (sin hacer commit)."""

    # ON CONFLICT DO UPDATE: si el juego ya existe, refresca los campos que cambian
    cursor.execute(
        """INSERT INTO games (id, name, released, rating, ratings_count, added, background_image, slug)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
        ON CONFLICT (id) DO UPDATE SET
            rating = EXCLUDED.rating,
            ratings_count = EXCLUDED.ratings_count,
            released = EXCLUDED.released,
            added = EXCLUDED.added
        """,
        (juego["id"], juego["name"], juego["released"], juego["rating"],
         juego["ratings_count"], juego["added"], juego["background_image"], juego["slug"])
    )

    # Géneros: primero el catálogo, luego el enlace con el juego
    for genero in juego["genres"]:
        cursor.execute(
            """INSERT INTO genres (id, name)
            VALUES (%s, %s)
            ON CONFLICT (id) DO NOTHING
            """,
            (genero["id"], genero["name"])
        )
        cursor.execute(
            """INSERT INTO game_genres (game_id, genre_id)
            VALUES (%s, %s)
            ON CONFLICT (game_id, genre_id) DO NOTHING
            """,
            (juego["id"], genero["id"])
        )

    # Plataformas: id y name están un nivel más adentro, en elemento["platform"]
    for elemento in juego["platforms"]:
        plataforma = elemento["platform"]
        cursor.execute(
            """INSERT INTO platforms (id, name)
            VALUES (%s, %s)
            ON CONFLICT (id) DO NOTHING
            """,
            (plataforma["id"], plataforma["name"])
        )
        cursor.execute(
            """INSERT INTO game_platforms (game_id, platform_id)
            VALUES (%s, %s)
            ON CONFLICT (game_id, platform_id) DO NOTHING
            """,
            (juego["id"], plataforma["id"])
        )

    # Tags: catálogo + enlace
    for etiqueta in juego["tags"]:
        if etiqueta.get("language") != "eng":
            continue
        cursor.execute(
            """INSERT INTO tags (id, name)
            VALUES (%s, %s)
            ON CONFLICT (id) DO NOTHING
            """,
            (etiqueta["id"], etiqueta["name"])
        )
        cursor.execute(
            """INSERT INTO game_tags (game_id, tag_id)
            VALUES (%s, %s)
            ON CONFLICT (game_id, tag_id) DO NOTHING
            """,
            (juego["id"], etiqueta["id"])
        )


url = "https://api.rawg.io/api/games"
params = {"key": rawg_api_key, "page_size": 40, "ordering": "-added"}
max_paginas = 50
pagina = 1


while url and pagina <= max_paginas:
    respuesta = requests.get(url, params=params, timeout=30)
    respuesta.raise_for_status()
    datos = respuesta.json()

    for juego in datos["results"]:
        guardar_juego(juego)

    conexion.commit()
    print(f"Página {pagina} guardada ({len(datos['results'])} juegos)")

    url = datos["next"]
    params = None
    pagina += 1
    # pausa el script 1 segundo entre petición y petición
    time.sleep(1)

cursor.close()
conexion.close()