import time
import requests
from src.db import cursor, conexion, rawg_api_key

cursor.execute("SELECT id FROM games WHERE description IS NULL ORDER BY added DESC")
pendientes = [fila[0] for fila in cursor.fetchall()]
print(f"Juegos sin descripción: {len(pendientes)}")

for game_id in pendientes:
    respuesta = requests.get(
        f"https://api.rawg.io/api/games/{game_id}",
        params={"key": rawg_api_key},
        timeout=30,
    )
    respuesta.raise_for_status()
    descripcion = respuesta.json().get("description_raw") or ""

    cursor.execute(
        "UPDATE games SET description = %s WHERE id = %s",
        (descripcion, game_id),
    )
    conexion.commit()
    time.sleep(0.5)

cursor.close()
conexion.close()

# Qué hace cada pieza
# WHERE description IS NULL: solo pide los juegos que aún no tienen descripción. 
# Responde a la pregunta de qué pasa si el script se cae a mitad: al relanzarlo, 
# retoma donde lo dejó y no repite lo ya guardado. Esa propiedad se llama reanudable, 
# y es la pareja de la idempotencia que ya teníamos.

# description_raw: RAWG ofrece la descripción en dos campos. description viene con 
# etiquetas HTML y description_raw en texto plano. Para un modelo de lenguaje queremos 
# el texto limpio. Se comprueba abriendo /api/games/3498?key=TU_KEY en el navegador, 
# igual que hacemos con language, para asegurarte de que el campo se llama así.

# .get("description_raw") or "": si falta o viene vacía, guardamos un texto vacío ("") 
# en vez de NULL. Así ese juego no se vuelve a pedir en la siguiente ejecución, 
# y evitamos repetir peticiones inútiles.

# UPDATE games SET description = %s WHERE id = %s: modifica una fila que ya existe. 
# Es el tercer comando SQL de escritura que ves, junto a INSERT y ALTER.

# commit() dentro del bucle: aquí tiene sentido hacerlo tras cada juego. Cada petición es 
# lenta y cara, y no queremos perder nada si se corta.

# time.sleep(0.5): medio segundo de pausa entre peticiones. Con ~2.000 juegos son unos 
# 17 minutos de espera total.