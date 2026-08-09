"""
Middleware de autenticacion — valida el header X-Api-Key.

A proposito NO reutiliza el esquema 'X-Auth-Token' de vault-mock: una central
de riesgo (DataCredito/TransUnion) es un proveedor externo real, no parte de
Vault Core, y en la practica ese tipo de API B2B se autentica con API key,
no con el token custom de Thought Machine. Mantener la distincion es parte
de que el mock sea fiel a lo que reemplaza — ver handoff.md, Etapa 2.
"""
from fastapi import Header, HTTPException, status

# Keys aceptadas en desarrollo. En produccion, la key real la emite el buro
# contratado y se inyecta via APP_BUREAU_AUTH_TOKEN en credit-orchestrator.
VALID_API_KEYS = {
    "mock-bureau-key",
    "mock-bureau-test-key",
}


async def require_api_key(x_api_key: str = Header(..., alias="X-Api-Key")):
    """Dependency de FastAPI: exige X-Api-Key valido en cada endpoint /v1/*."""
    if x_api_key not in VALID_API_KEYS:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or missing X-Api-Key",
        )
    return x_api_key
