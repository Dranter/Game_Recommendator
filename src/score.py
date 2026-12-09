import json
from collections import defaultdict

with open("evaluacion.md", encoding="utf-8") as f:
    lineas = f.read().splitlines()

with open("evaluacion_clave.json", encoding="utf-8") as f:
    clave = json.load(f)

aciertos = {}
juego_actual = None
lista_actual = None

for linea in lineas:
    if linea.startswith("# "):
        juego_actual = linea.rsplit("(", 1)[1].rstrip(")")
    elif linea.startswith("## Lista "):
        lista_actual = linea.split()[-1]
        aciertos[(juego_actual, lista_actual)] = 0
    elif linea.lower().startswith("- [x]"):
        aciertos[(juego_actual, lista_actual)] += 1

por_metodo = defaultdict(list)
for (juego, lista), n in aciertos.items():
    metodo = clave[juego][lista]
    por_metodo[metodo].append(n / 10)

for metodo, valores in sorted(por_metodo.items(), key=lambda par: -sum(par[1]) / len(par[1])):
    media = sum(valores) / len(valores)
    print(f"{metodo:10s} precision@10 = {media:.2f}   por juego: {valores}")

# linea.startswith("# "): distingue los títulos de juego (# Grand Theft Auto V (3498)) de 
# los de lista (## Lista A). Los segundos empiezan por ##, y el segundo 
# carácter no es un espacio, así que no se confunden.

# linea.rsplit("(", 1)[1].rstrip(")"): parte la línea por el último paréntesis abierto 
# y se queda con lo de la derecha (3498)). rstrip(")") quita el paréntesis final. 
# Con rsplit funciona aunque el nombre del juego lleve paréntesis, como "God of War (2018)".

# aciertos[(juego, lista)]: un diccionario cuya clave es una tupla de dos valores. 
# Es la forma de tener "una cuenta por cada pareja juego-lista".

# .lower().startswith("- [x]"): acepta [x] y [X].

# clave[juego][lista]: consulta el JSON para saber qué método se escondía tras esa letra 
# en ese juego. El JSON guarda los ids como texto, y por eso juego_actual también es un string.

# defaultdict(list): un diccionario que crea una lista vacía la primera vez que 
# usas una clave nueva, así que puedes hacer .append sin comprobar antes si existe.

# n / 10: la precision@10 de una lista es el número de aciertos entre 10.

# sorted(..., key=...): ordena los métodos de mejor a peor media. lambda par:
#  -sum(par[1]) / len(par[1]) calcula esa media con signo negativo, para que el 
# orden sea descendente.