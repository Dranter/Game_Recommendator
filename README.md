# Game Recommender

Recomendador de videojuegos construido en Python como proyecto de aprendizaje de ingeniería de IA. Escribes el nombre de un juego y devuelve juegos parecidos. Compara cuatro métodos, de reglas simples a embeddings, y los evalúa con un experimento a ciegas.

## Stack

- **Python 3.11**, **FastAPI** + **Uvicorn**
- **PostgreSQL** con `psycopg2` (SQL escrito a mano)
- **scikit-learn** (TF-IDF, similitud coseno) y **sentence-transformers** (embeddings)
- **HTML + JavaScript** sin frameworks, servido por la propia API
- **RAWG API** como fuente de datos

## Arquitectura

```
RAWG API → ingest.py → PostgreSQL → build_embeddings.py → artifacts/*.npz
                           ↓                                    ↓
                      recommender.py  ←─────────────────────────┘
                           ↓
                    FastAPI (main.py) → web/ (interfaz)
```

| Carpeta / archivo | Responsabilidad |
|---|---|
| `src/db.py` | Carga el `.env` y abre la conexión a PostgreSQL |
| `src/ingest.py` | ETL idempotente: descarga juegos paginados y los guarda con `ON CONFLICT` |
| `src/ingest_descriptions.py` | Descarga las descripciones; reanudable |
| `src/build_embeddings.py` | Calcula los embeddings y los guarda en `artifacts/` |
| `src/recommender.py` | Lógica de recomendación de cada método |
| `src/main.py` | API REST y servidor de la interfaz |
| `src/evaluate.py`, `src/score.py` | Evaluación a ciegas (precision@10) |
| `src/tfidf.py`, `src/embeddings*.py` | Scripts de experimentación |
| `web/` | Interfaz (buscador con autocompletado y recomendaciones) |
| `data/` | `schema.sql` y `.env.example` |
| `evaluaciones/` | Listas puntuadas y clave de la evaluación |

## Modelo de datos

Esquema normalizado con tres relaciones muchos-a-muchos alrededor de `games`:

```
games ─┬─ game_genres ─── genres
       ├─ game_platforms ─ platforms
       └─ game_tags ───── tags
```

## Métodos de recomendación

| Método | Cómo funciona |
|---|---|
| `reglas` | Juegos con géneros compartidos, desempate por rating (baseline) |
| `tfidf` | TF-IDF sobre los tags de cada juego + similitud coseno |
| `emb-tags` | Embeddings (`all-MiniLM-L6-v2`) de la lista de tags + similitud coseno |
| `emb-desc` | Embeddings de la descripción del juego + similitud coseno (por defecto) |
| `hibrido` | Fusión por rangos (RRF) de `tfidf` y `emb-desc`. Sin evaluar |

## Evaluación

Precision@10 sobre 6 juegos de referencia muy distintos (GTA V, Portal 2, Dark Souls III, Hades, Zelda: Breath of the Wild, CS:GO). Las listas de los cuatro métodos se barajaron y se puntuaron **a ciegas**.

| Método | Precision@10 |
|---|---|
| tfidf | 0.42 |
| emb-desc | 0.40 |
| emb-tags | 0.33 |
| reglas | 0.18 |

## Demo
<img width="960" height="1019" alt="1" src="https://github.com/user-attachments/assets/43913273-08a7-4813-a0f6-52df420bf707" />

<img width="800" height="822" alt="2" src="https://github.com/user-attachments/assets/7069efe1-4e47-467e-b910-dcd178dfbd8a" />

<img width="800" height="772" alt="3" src="https://github.com/user-attachments/assets/33c86037-e1eb-4e39-b84d-c0ab29b12f90" />

<img width="800" height="956" alt="4" src="https://github.com/user-attachments/assets/f23c858a-4020-4e59-a9da-aaaa3318ccd4" />

**Conclusiones**
- Los tres métodos con vectores casi doblan al baseline por reglas. Es la conclusión firme.
- TF-IDF y emb-desc no se distinguen: la diferencia es menor que la variación entre juegos.
- Con la misma entrada (tags), los embeddings no mejoran a TF-IDF. Una lista corta de etiquetas da poco material a un modelo semántico.
- Los métodos parecen complementarios: TF-IDF gana donde los tags son distintivos, y emb-desc donde la descripción aporta información que los tags no tienen.

**Limitaciones**
- Un solo evaluador, 6 juegos y criterio subjetivo basado en experiencia propia.
- Las ediciones duplicadas de un mismo juego (por ejemplo, *Dark Souls: Remastered*) cuentan como acierto, y eso beneficia a los métodos que las recuperan.
- Con ~2.000 juegos, algunos títulos tienen pocos parecidos reales en el catálogo.

## Instalación

Requisitos: Python 3.11, PostgreSQL y una API key gratuita de [RAWG](https://rawg.io/apidocs).

```powershell
git clone <url-del-repositorio>
cd Game_Recommendator
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item data\.env.example .env
```

1. Crea la base de datos `games_recommender` en PostgreSQL y ejecuta `data/schema.sql` sobre ella.
2. Rellena tus valores en `.env`.
3. Carga los datos (el segundo paso hace unas 2.000 peticiones; el plan gratuito de RAWG permite 20.000 al mes):

```powershell
python -m src.ingest
python -m src.ingest_descriptions
```

4. Genera los embeddings (tarda unos minutos):

```powershell
python -m src.build_embeddings
```

5. Arranca la aplicación y abre `http://127.0.0.1:8000/app/`:

```powershell
uvicorn src.main:app --reload
```

La documentación interactiva de la API está en `/docs`.

## Endpoints

| Método | Ruta | Descripción |
|---|---|---|
| GET | `/search?name=` | Busca juegos por nombre, ordenados por popularidad |
| GET | `/recommend/{id}` | Recomendación por reglas (géneros compartidos) |
| GET | `/recommend-ml/{id}?metodo=` | Recomendación por similitud: `tfidf`, `emb-tags`, `emb-desc`, `hibrido` |

## Limitaciones conocidas

- Los modelos se cargan al arrancar: tras una nueva ingesta hay que regenerar los embeddings y reiniciar el servidor.
- La API comparte una única conexión a la base de datos.
- Los tags de RAWG los pone la comunidad y tienen ruido ("Co-op" y "cooperative" cuentan como distintos).

## Siguientes pasos

- Migrar el acceso a datos a SQLAlchemy.
- Docker y despliegue.
- Tests automatizados.

## Créditos

Datos de [RAWG](https://rawg.io).
