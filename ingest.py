import requests

respuesta = requests.get("https://api.rawg.io/api/genres")

print(respuesta.status_code)