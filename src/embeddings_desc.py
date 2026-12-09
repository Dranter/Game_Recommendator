import numpy as np
from src.db import cursor
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity

cursor.execute(
    """SELECT id, name, description
    FROM games
    WHERE description <> ''
    ORDER BY id
    """
)
filas = cursor.fetchall()

ids = [fila[0] for fila in filas]
nombres = [fila[1] for fila in filas]
documentos = [fila[2] for fila in filas]

modelo = SentenceTransformer("all-MiniLM-L6-v2")
embeddings = modelo.encode(documentos, show_progress_bar=True)

np.save("embeddings_desc.npy", embeddings)
print(embeddings.shape)

posicion = ids.index(3498)
similitudes = cosine_similarity([embeddings[posicion]], embeddings).flatten()
mejores = similitudes.argsort()[::-1][1:11]

for i in mejores:
    print(nombres[i], round(float(similitudes[i]), 3))

# WHERE description <> '': deja fuera los juegos sin descripción. <> significa "distinto de", 
# como en la consulta del recomendador.

# np.save("embeddings_desc.npy", embeddings): guarda la matriz en disco. 
# Calcular 2.000 embeddings en CPU tarda varios minutos, y así no tendrás que 
# repetirlo cada vez que pruebes algo. Para recuperarla después, 
# np.load("embeddings_desc.npy").

# Una limitación del modelo que conviene conocer: all-MiniLM-L6-v2 solo lee los primeros 
# ~256 tokens (unas 200 palabras) de cada texto y descarta el resto. 
# Para una descripción larga, el modelo solo ve el principio, que en la mayoría de casos 
# es lo más informativo.