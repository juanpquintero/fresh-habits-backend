# FreshHabits API

Backend de **FreshHabits**, una app nativa (iOS/macOS) para dejar la nicotina. Expone el endpoint del **SOS Challenge**: cuando el usuario reporta un craving agudo, el servicio genera con Google Gemini un reto saludable y gamificado de 3 a 5 minutos, inspirado en sus hábitos registrados.

## Stack

| Área | Tecnología |
| --- | --- |
| Lenguaje | Python 3.14 |
| Framework | FastAPI + Uvicorn |
| Validación | Pydantic v2 / pydantic-settings |
| IA | Google Gemini (`gemini-2.5-flash`) vía `google-genai` |
| Base de datos | PostgreSQL 16 (SQLAlchemy + asyncpg) |
| Gestión de deps | `uv` |
| Contenedores | Docker + Docker Compose |
| Tests | Pytest |

## Estructura

```
src/
├── api/
│   ├── main.py                  # Instancia FastAPI, routers y /health
│   └── endpoints/
│       └── sos_challenge.py     # POST /api/sos-challenge
├── core/
│   └── config.py                # Settings desde .env (pydantic-settings)
└── services/
    └── gemini_service.py        # Prompt, schema de respuesta y fallback
tests/
└── test_sos_challenge.py
```

## Endpoints

| Método | Ruta | Descripción |
| --- | --- | --- |
| `GET` | `/` | Mensaje de bienvenida |
| `GET` | `/health` | Health check (`{"status": "healthy"}`) |
| `POST` | `/api/sos-challenge` | Genera el reto SOS a partir de los hábitos del usuario |

**Request** (opcional; si se omite se usan hábitos de prueba):

```json
{
  "userId": "user-456",
  "habits": [
    { "id": "habit-1", "title": "Estirarse", "category": "Físico" }
  ]
}
```

**Response:**

```json
{
  "title": "Respiración Consciente de Emergencia",
  "description": "Técnica rápida para calmar el sistema nervioso...",
  "duration_minutes": 3,
  "category": "Mental",
  "instructions": ["1. Siéntate cómodamente...", "..."]
}
```

Documentación interactiva en `/docs` y OpenAPI en `/api/v1/openapi.json`.

> Si `GEMINI_API_KEY` no está configurada o la llamada a Gemini falla, el servicio responde con un reto de respiración predefinido en lugar de devolver error.

## Configuración

Copia el archivo de ejemplo y completa los valores:

```bash
cp .env.example .env
```

| Variable | Por defecto | Descripción |
| --- | --- | --- |
| `PROJECT_NAME` | `FreshHabits API` | Título de la documentación OpenAPI |
| `API_V1_STR` | `/api/v1` | Prefijo de la API |
| `DATABASE_URL` | `postgresql+asyncpg://postgres:postgres@db:5432/freshhabits` | Conexión a PostgreSQL |
| `GEMINI_API_KEY` | — | API key de Google Gemini (sin ella se usa el fallback) |
| `DB_EXPOSED_PORT` | `5433` | Puerto del host para PostgreSQL |

## Ejecución local

**Con Docker Compose (recomendado):**

```bash
docker compose up --build
```

La API queda disponible en <http://localhost:8000> y PostgreSQL en `localhost:5433`.

**Sin Docker:**

```bash
uv sync
uv run uvicorn src.api.main:app --reload
```

## Tests

```bash
uv run pytest
```

## Documentación

`ARCHITECTURE.md` contiene el diagrama de sistema, componentes, almacenamiento y despliegue (Cloud Run + Cloud SQL).

## Pendientes conocidos

- Las capas `models/` y `utils/` descritas en `ARCHITECTURE.md` aún no existen en `src/`.
- La autenticación (Sign in with Apple + JWT) y las tablas `users`, `habits` y `event_logs` todavía no están implementadas; el endpoint usa hábitos de prueba cuando el request no los envía.
