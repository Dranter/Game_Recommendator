from src.db import cursor
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

# Un documento de texto por juego
# TF-IDF trabaja con texto, así que para cada juego juntamos sus tags en un solo string:
cursor.execute(
    """SELECT g.id, g.name, STRING_AGG(t.name, '|') AS tags
    FROM games g
    JOIN game_tags gt ON gt.game_id = g.id
    JOIN tags t ON t.id = gt.tag_id
    GROUP BY g.id, g.name
    ORDER BY g.id
    """
)

# STRING_AGG(t.name, '|'): une los tags de cada juego con | como separador, 
# y no con coma ni espacio.

# ORDER BY g.id: fija un orden. Las tres listas (ids, nombres, documentos) se 
# construyen a la vez, así que la posición i es siempre el mismo juego en las tres. 
# Eso es lo que nos permitirá traducir de vuelta resultados numéricos a nombres.

# JOIN normal: los juegos sin ningún tag quedan fuera.

filas = cursor.fetchall()


ids = [fila[0] for fila in filas]
nombres = [fila[1] for fila in filas]
documentos = [fila[2] for fila in filas]

# Convertir los textos en vectores
# TfidfVectorizer: la clase de scikit-learn que calcula TF-IDF. Por defecto parte el 
# texto en palabras sueltas, y eso rompería tags como "Steam Achievements" o "Open World" 
# en dos piezas sin sentido. Con tokenizer=lambda texto: texto.split("|") le dices
# que cada tag es una unidad, y por eso usamos | como separador.

# lambda texto: ...: una función anónima de una línea. Equivale a def f(texto): return 
# texto.split("|").

# token_pattern=None: apaga el patrón por defecto, porque ya le damos nuestro 
# propio tokenizador. Sin esto, scikit-learn muestra un aviso.

# fit_transform(documentos): en un solo paso aprende el vocabulario (todos los tags distintos), 
# calcula el peso de cada uno y devuelve la matriz.

# matriz.shape: imprime una tupla (filas, columnas). Las filas son los juegos y las columnas 
# los tags distintos, o sea, la dimensión de tu espacio vectorial. Cada juego es un punto con 
# tantas coordenadas como tags existan.

vectorizador = TfidfVectorizer(
    tokenizer=lambda texto: texto.split("|"),
    token_pattern=None,
)
matriz = vectorizador.fit_transform(documentos)
print(matriz.shape)


# La similitud entre dos vectores se calcula con el coseno del ángulo que forman.

# ids.index(3498): busca en qué posición de la lista está GTA V. Esa posición es su 
# fila en la matriz.

# cosine_similarity(matriz[posicion], matriz): compara el vector de GTA V contra los 
# de todos los juegos y devuelve un valor entre 0 y 1 por cada uno: cuanto más cerca de 1, 
# más parecidos. La similitud coseno mide el ángulo entre dos vectores, no la distancia. 
# Dos juegos con el mismo perfil de tags darán 1, aunque uno tenga más tags que el otro.

# .flatten(): el resultado viene como una matriz de una fila. Esto lo aplana a una lista simple.

# argsort(): devuelve las posiciones ordenadas de menor a mayor similitud, no los valores.

# [::-1]: invierte la lista para ir de mayor a menor.

# [1:11]: descarta la posición 0 (GTA V es lo más parecido a sí mismo, con similitud 1) 
# y se queda con las 10 siguientes.
# nombres[i]: traduce la posición de vuelta a un nombre, y por eso el orden de las listas 
# era importante.
posicion = ids.index(3498)

similitudes = cosine_similarity(matriz[posicion], matriz).flatten()
mejores = similitudes.argsort()[::-1][1:11]

for i in mejores:
    print(nombres[i], round(similitudes[i], 3))