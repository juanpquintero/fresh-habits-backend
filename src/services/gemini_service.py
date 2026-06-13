import logging
from typing import List
from google import genai
from google.genai import types
from pydantic import BaseModel, Field
from src.core.config import settings

logger = logging.getLogger(__name__)

class ChallengeResponse(BaseModel):
    title: str = Field(
        ...,
        description="Un título corto, motivador y directo en español para el reto."
    )
    description: str = Field(
        ...,
        description="Una descripción clara y motivadora en español sobre cómo realizar el reto y cómo ayuda a distraerse del antojo de nicotina."
    )
    duration_minutes: int = Field(
        ...,
        description="La duración estimada para el reto en minutos. Debe estar estrictamente entre 3 y 5 minutos."
    )
    category: str = Field(
        ...,
        description="La categoría del reto (ej. Físico, Mental, Nutrición, Creativo)."
    )
    instructions: List[str] = Field(
        ...,
        description="Pasos específicos numerados para realizar el reto."
    )

# Singleton-like client caching
_client = None

def get_gemini_client() -> genai.Client:
    global _client
    if _client is None:
        api_key = settings.GEMINI_API_KEY
        if api_key:
            _client = genai.Client(api_key=api_key)
        else:
            # Fallback to automatic resolution (GEMINI_API_KEY environment variable)
            _client = genai.Client()
    return _client

def _get_fallback_challenge() -> ChallengeResponse:
    return ChallengeResponse(
        title="Respiración Consciente de Emergencia",
        description="Una técnica rápida para reiniciar tu mente y calmar el sistema nervioso en momentos de antojo agudo.",
        duration_minutes=3,
        category="Mental",
        instructions=[
            "1. Siéntate cómodamente con la espalda recta y cierra los ojos.",
            "2. Inhala aire por la nariz lentamente contando hasta 4.",
            "3. Sostén el aire en tus pulmones por 4 segundos.",
            "4. Exhala todo el aire por la boca lentamente en 4 segundos.",
            "5. Repite este ciclo de respiración cuadrada durante 3 minutos."
        ]
    )

async def generate_sos_challenge(habits: List[dict]) -> ChallengeResponse:
    """
    Constructs a prompt using user habits, calls the Gemini API to get a structured challenge,
    and returns a ChallengeResponse.
    """
    # Guard to prevent SDK crash when API Key is missing in configuration/environment
    if not settings.GEMINI_API_KEY:
        logger.warning("GEMINI_API_KEY is not set in backend settings. Using fallback challenge.")
        return _get_fallback_challenge()

    try:
        client = get_gemini_client()
    except Exception as e:
        logger.error(f"Failed to initialize Gemini Client: {str(e)}")
        return _get_fallback_challenge()
    
    # Construct a string listing the user's habits
    habits_str = "\n".join([
        f"- {h.get('title')} (Categoría: {h.get('category')})"
        for h in habits
    ])
    
    prompt = f"""
El usuario tiene un antojo/deseo intenso (craving) de consumir nicotina (cigarrillo o vapeador).
Para ayudarle a desviar su mente de forma inmediata, genera un reto interactivo y saludable de gamificación que dure entre 3 y 5 minutos.
El reto debe basarse o inspirarse en uno de sus hábitos saludables favoritos registrados a continuación, o proponer una distracción directa usando esos temas.

Hábitos saludables favoritos del usuario:
{habits_str}

Instrucciones para la respuesta:
1. El reto debe ser realizable en un lapso corto (3-5 minutos).
2. Debe redactarse en un tono empático, positivo, claro y sin juzgar.
3. El idioma de todos los campos debe ser estrictamente Español.
4. Genera una instrucción estructurada paso a paso.
"""

    try:
        response = await client.aio.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt,
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                response_schema=ChallengeResponse,
                temperature=0.7,
            )
        )
        
        if response.parsed:
            return response.parsed
        else:
            logger.error("Failed to parse Gemini response automatically.")
            raise ValueError("Response validation failed")
            
    except Exception as e:
        logger.error(f"Error calling Gemini API: {str(e)}")
        return _get_fallback_challenge()
