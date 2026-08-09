"""
Endpoint /v1/buro/{cedula} — consulta de historial crediticio.

Simula el contrato de una central de riesgo real (DataCredito/TransUnion):
dado un numero de cedula, devuelve score propio del buro, estado de mora,
endeudamiento total en el sistema financiero y reportes negativos. Es el
tipo de dato que hoy NO tiene credit-orchestrator y que le permite saber
no solo que se rechaza una solicitud, sino por que (ver handoff.md en
credit-orchestrator, Etapa 2).

score_buro usa la escala real de DataCredito (150-950), a proposito distinta
de la escala 0-1000 del modelo interno de credit-ai-service — son dos
senales independientes, no la misma cosa con otro nombre.
"""
from fastapi import APIRouter, Depends

from app.auth import require_api_key
from app.store import fecha_corte, get_perfil
from opentelemetry import trace

router = APIRouter(prefix="/v1", tags=["Buro de credito"])
tracer = trace.get_tracer(__name__)


@router.get(
    "/buro/{cedula}",
    dependencies=[Depends(require_api_key)],
    summary="Consulta el historial crediticio de una cedula en la central de riesgo",
)
def consultar_buro(cedula: str) -> dict:
    """
    Siempre responde 200 con un perfil determinista (ver app/store.py) — no
    hay caso de "cedula no encontrada" porque en un buro real toda persona
    con cedula tiene, como minimo, un registro de "sin historial" (thin file).
    Esa es una diferencia deliberada con /v1/accounts de vault-mock, donde
    un id inexistente sí es 404: acá "no encontrado" no es un estado real.
    """
    with tracer.start_as_current_span("buro.consultar") as span:
        span.set_attribute("buro.cedula", cedula)
        perfil = get_perfil(cedula)
        span.set_attribute("buro.score", perfil["score_buro"])
        span.set_attribute("buro.mora_vigente", perfil["mora_vigente"])

        return {
            "cedula": cedula,
            "fecha_corte": fecha_corte(),
            **perfil,
        }
