from src.db import cursor
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity

cursor.execute(
    """SELECT g.id, g.name, STRING_AGG(t.name, ', ' ORDER BY t.name) AS tags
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

modelo = SentenceTransformer("all-MiniLM-L6-v2")
embeddings = modelo.encode(documentos, show_progress_bar=True)
print(embeddings.shape)

posicion = ids.index(3498)
similitudes = cosine_similarity([embeddings[posicion]], embeddings).flatten()
mejores = similitudes.argsort()[::-1][1:11]

for i in mejores:
    print(nombres[i], round(float(similitudes[i]), 3))

# Qué hay de nuevo respecto a tfidf.py
# Separador ', ': ahora los tags van separados por comas, y no por |. 
# Ya no necesitamos un tokenizador propio, porque el modelo lee el texto 
# entero como una frase.

# SentenceTransformer("all-MiniLM-L6-v2"): carga un modelo preentrenado 
# pequeño y rápido. La primera vez lo descarga (unos 90 MB) y queda en caché. 
# Está entrenado sobre todo en inglés, que encaja con los tags.

# modelo.encode(documentos): convierte cada texto en un vector. 
# Devuelve una matriz (n_juegos, 384). Con unos 2.000 juegos en CPU tarda un rato,
#  y show_progress_bar=True te muestra el avance.

# embeddings.shape: compáralo con el matriz.shape de TF-IDF. 
# Pasas de ~1064 columnas casi vacías a 384 columnas densas. 
# Cada una no corresponde a un tag, sino a una dimensión abstracta del significado.

# cosine_similarity([embeddings[posicion]], embeddings): igual que antes, 
# pero ahora el vector de GTA V va envuelto en una lista, porque scikit-learn 
# exige una matriz de dos dimensiones y aquí el vector llega sin envolver.