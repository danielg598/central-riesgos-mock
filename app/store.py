"""
store.py — perfiles de central de riesgo, deterministicos por cedula.

No hay base de datos ni aleatoriedad: para que la demo ante el jurado sea
reproducible (correr la misma cedula dos veces debe dar siempre la misma
respuesta), cada cedula se resuelve a un perfil fijo.

Dos cedulas conocidas replican los botones "Ejemplo aprobable" / "Ejemplo
rechazable" que ya existen en credit-dashboard, para que el flujo completo
(dashboard -> orquestador -> IA -> buro -> Vault) cuente una historia
consistente de punta a punta. Cualquier otra cedula cae en uno de cuatro
arquetipos elegido de forma deterministica (hash de la cedula), asi nunca
hay un 404 sorpresa durante el demo pero tampoco resultados aleatorios.
"""
import hashlib
from datetime import date
from typing import Any


def _perfil(
    fuente: str,
    score_buro: int,
    tiene_historial: bool,
    mora_vigente: bool,
    dias_mora_vigente: int,
    mora_ultimos_12_meses: bool,
    endeudamiento_total: float,
    consultas_recientes: int,
    reportado_negativo: bool,
    reportes_negativos: list[str],
) -> dict[str, Any]:
    return {
        "fuente": fuente,
        "score_buro": score_buro,
        "tiene_historial": tiene_historial,
        "mora_vigente": mora_vigente,
        "dias_mora_vigente": dias_mora_vigente,
        "mora_ultimos_12_meses": mora_ultimos_12_meses,
        "endeudamiento_total": endeudamiento_total,
        "consultas_recientes": consultas_recientes,
        "reportado_negativo": reportado_negativo,
        "reportes_negativos": reportes_negativos,
    }


# --- Perfiles fijos para las cedulas que ya usan los botones de ejemplo   ---
# --- del dashboard (credit-form.component.ts -> cargarEjemplo(...))      ---
PERFILES_DEMO: dict[str, dict[str, Any]] = {
    # "Ejemplo aprobable" — Maria Perez
    "1023456789": _perfil(
        fuente="DATACREDITO_MOCK",
        score_buro=880,
        tiene_historial=True,
        mora_vigente=False,
        dias_mora_vigente=0,
        mora_ultimos_12_meses=False,
        endeudamiento_total=2_000_000.0,
        consultas_recientes=1,
        reportado_negativo=False,
        reportes_negativos=[],
    ),
    # "Ejemplo rechazable" — Carlos Testeo
    "8888888888": _perfil(
        fuente="TRANSUNION_MOCK",
        score_buro=310,
        tiene_historial=True,
        mora_vigente=True,
        dias_mora_vigente=145,
        mora_ultimos_12_meses=True,
        endeudamiento_total=45_000_000.0,
        consultas_recientes=8,
        reportado_negativo=True,
        reportes_negativos=[
            "Mora superior a 90 dias en tarjeta de credito vigente",
            "Reportado en central por castigo de cartera hace 14 meses",
        ],
    ),
}

# --- Arquetipos de respaldo para cualquier otra cedula (elegido por hash) ---
ARQUETIPOS: list[dict[str, Any]] = [
    _perfil(  # 0: limpio
        fuente="DATACREDITO_MOCK", score_buro=830, tiene_historial=True,
        mora_vigente=False, dias_mora_vigente=0, mora_ultimos_12_meses=False,
        endeudamiento_total=3_500_000.0, consultas_recientes=1,
        reportado_negativo=False, reportes_negativos=[],
    ),
    _perfil(  # 1: endeudado pero al dia (no rechaza directo, ajusta umbral en Etapa 3)
        fuente="TRANSUNION_MOCK", score_buro=600, tiene_historial=True,
        mora_vigente=False, dias_mora_vigente=0, mora_ultimos_12_meses=True,
        endeudamiento_total=38_000_000.0, consultas_recientes=6,
        reportado_negativo=False, reportes_negativos=[],
    ),
    _perfil(  # 2: mora vigente > 90 dias (rechazo duro, ver ApproveCreditService)
        fuente="DATACREDITO_MOCK", score_buro=280, tiene_historial=True,
        mora_vigente=True, dias_mora_vigente=112, mora_ultimos_12_meses=True,
        endeudamiento_total=22_000_000.0, consultas_recientes=4,
        reportado_negativo=True,
        reportes_negativos=["Mora superior a 90 dias en credito de consumo"],
    ),
    _perfil(  # 3: sin historial (thin file — joven o recien bancarizado)
        fuente="DATACREDITO_MOCK", score_buro=0, tiene_historial=False,
        mora_vigente=False, dias_mora_vigente=0, mora_ultimos_12_meses=False,
        endeudamiento_total=0.0, consultas_recientes=0,
        reportado_negativo=False, reportes_negativos=[],
    ),
]


def get_perfil(cedula: str) -> dict[str, Any]:
    """Resuelve el perfil de una cedula: fijo si es conocida, si no, por hash."""
    if cedula in PERFILES_DEMO:
        return PERFILES_DEMO[cedula]
    idx = int(hashlib.sha256(cedula.encode()).hexdigest(), 16) % len(ARQUETIPOS)
    return ARQUETIPOS[idx]


def fecha_corte() -> str:
    return date.today().isoformat()
