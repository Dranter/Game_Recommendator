import json
import random

from src.recommender import (
    construir_modelo,
    cargar_embeddings,
    recomendar,
    recomendar_por_generos,
)

REFERENCIAS = [3498, 4200, 2551, 274755, 22511, 4291]

modelos = {
    "tfidf": construir_modelo(),
    "emb-tags": cargar_embeddings("artifacts/emb_tags.npz"),
    "emb-desc": cargar_embeddings("artifacts/emb_desc.npz"),
}


def nombres_recomendados(metodo, game_id):
    if metodo == "reglas":
        resultado = recomendar_por_generos(game_id)
    else:
        ids, nombres, matriz = modelos[metodo]
        resultado = recomendar(game_id, ids, nombres, matriz)
    return [r["name"] for r in resultado] if resultado else []


metodos = ["reglas", "tfidf", "emb-tags", "emb-desc"]
clave = {}
lineas = []

for game_id in REFERENCIAS:
    ids, nombres, _ = modelos["emb-desc"]
    lineas.append(f"# {nombres[ids.index(game_id)]} ({game_id})\n")

    orden = random.sample(metodos, len(metodos))
    clave[game_id] = {}

    for etiqueta, metodo in zip("ABCD", orden):
        clave[game_id][etiqueta] = metodo
        lineas.append(f"## Lista {etiqueta}\n")
        for nombre in nombres_recomendados(metodo, game_id):
            lineas.append(f"- [ ] {nombre}")
        lineas.append("")

with open("evaluacion.md", "w", encoding="utf-8") as f:
    f.write("\n".join(lineas))

with open("evaluacion_clave.json", "w", encoding="utf-8") as f:
    json.dump(clave, f, indent=2)

# REFERENCIAS: los seis juegos de los que te propuse, con sus ids. Cámbialos si prefieres otros.

# random.sample(metodos, len(metodos)): devuelve los cuatro métodos en un orden aleatorio, 
# distinto para cada juego.

# zip("ABCD", orden): empareja cada letra con un método del orden barajado. zip recorre 
# dos secuencias a la vez.

# clave[game_id][etiqueta] = metodo: guarda qué método se escondía tras cada letra. 
# Se escribe en evaluacion_clave.json.

# - [ ] nombre: una casilla de Markdown por recomendación, que tú marcarás.

# encoding="utf-8": evita problemas con tildes y caracteres raros en Windows.