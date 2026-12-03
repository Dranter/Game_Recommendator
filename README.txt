# Game Recommender

Sistema de recomendación de videojuegos construido en Python, como proyecto de aprendizaje de ingeniería de IA. Evoluciona por fases, de reglas simples a embeddings, y cada fase se compara contra la anterior.

## Stack

- **Python 3.11**, **FastAPI** + **Uvicorn**
- **PostgreSQL** (acceso con `psycopg2`, SQL escrito a mano)
- **scikit-learn** (TF-IDF y similitud coseno)
- **RAWG API** como fuente de datos

## Arquitectura

```
RAWG API → ingest.py → PostgreSQL → recommender.py → FastAPI (main.py)
```

| Archivo | Responsabilidad |
|---|---|
| `db.py` | Carga el `.env` y abre la conexión a PostgreSQL |
| `ingest.py` | Pipeline ETL: descarga juegos paginados de RAWG y los guarda (idempotente, con `ON CONFLICT`) |
| `recommender.py` | Construye el modelo TF-IDF y calcula recomendaciones |
| `main.py` | API REST |
| `tfidf.py` | Script de experimentación con TF-IDF |
| `schema.sql` | Esquema de la base de datos |

## Modelo de datos

Esquema normalizado con tres relaciones muchos-a-muchos, alrededor de la entidad central `games`:

```
games ─┬─ game_genres ─── genres
       ├─ game_platforms ─ platforms
       └─ game_tags ───── tags
```

## Instalación

Requisitos: Python 3.11, PostgreSQL y una API key gratuita de [RAWG](https://rawg.io/apidocs).

```powershell
git clone <url-del-repositorio>
cd Game_Recommendator
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

1. Crea la base de datos `games_recommender` en PostgreSQL y ejecuta `schema.sql` sobre ella.
2. Copia `.env.example` a `.env` y rellena tus valores.
3. Carga los datos: `python ingest.py`
4. Arranca la API: `uvicorn main:app --reload`

La documentación interactiva queda en `http://127.0.0.1:8000/docs`.

## Endpoints

| Método | Ruta | Descripción |
|---|---|---|
| GET | `/search?name=` | Busca juegos por nombre, ordenados por popularidad |
| GET | `/recommend/{game_id}` | Recomendación por reglas: géneros compartidos, desempate por rating |
| GET | `/recommend-tags/{game_id}` | Recomendación por contenido: TF-IDF + similitud coseno sobre tags |

## Fases

- [x] **Fase 1:** ingesta de datos y esquema relacional
- [x] **Fase 2:** recomendador basado en reglas (baseline)
- [x] **Fase 3:** filtrado por contenido (TF-IDF sobre tags)
- [ ] **Fase 4:** embeddings sobre descripciones
- [ ] Siguientes: migración a SQLAlchemy, Docker y despliegue

## Limitaciones conocidas

- TF-IDF compara etiquetas exactas, no significado. Tags como "Co-op" y "cooperative" cuentan como distintos.
- El modelo se construye al arrancar el servidor: tras una nueva ingesta hay que reiniciarlo.
- La API comparte una única conexión a la base de datos.