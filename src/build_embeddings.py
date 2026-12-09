import os
import numpy as np
from sentence_transformers import SentenceTransformer
from src.db import cursor

os.makedirs("artifacts", exist_ok=True)
modelo = SentenceTransformer("all-MiniLM-L6-v2")


def guardar(ruta, consulta):
    cursor.execute(consulta)
    filas = cursor.fetchall()

    ids = np.array([fila[0] for fila in filas])
    nombres = np.array([fila[1] for fila in filas])
    textos = [fila[2] for fila in filas]

    embeddings = modelo.encode(textos, show_progress_bar=True)
    np.savez(ruta, ids=ids, nombres=nombres, embeddings=embeddings)
    print(ruta, embeddings.shape)


guardar(
    "artifacts/emb_tags.npz",
    """SELECT g.id, g.name, STRING_AGG(t.name, ', ' ORDER BY t.name)
    FROM games g
    JOIN game_tags gt ON gt.game_id = g.id
    JOIN tags t ON t.id = gt.tag_id
    GROUP BY g.id, g.name
    ORDER BY g.id""",
)

guardar(
    "artifacts/emb_desc.npz",
    "SELECT id, name, description FROM games WHERE description <> '' ORDER BY id",
)

# guardar(ruta, consulta): una función que sirve para los dos casos. Solo cambia la 
# consulta que produce el texto de cada juego, y esa es la forma de no repetir el código.

# np.savez: guarda varios arrays en un solo archivo (.npz), cada uno con un nombre. 
# Aquí guardamos juntos los ids, los nombres y los vectores, para que nunca se desalineen.

# artifacts/: carpeta para lo que se genera y no se escribe a mano.