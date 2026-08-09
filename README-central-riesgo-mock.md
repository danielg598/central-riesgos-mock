# central-riesgo-mock

> Simulador local de una central de riesgo colombiana (DataCrédito/TransUnion) para que `credit-orchestrator` pueda evaluar el perfil real de un solicitante — moras, endeudamiento, reportes negativos — sin convenio comercial con un burō real.

Puerto: **9100** · Python 3.12 · FastAPI

---

## Por qué existe

Acceso real a DataCrédito/TransUnion requiere convenio comercial — no es viable para una demo de competencia. El camino es el mismo que ya se usó para Vault Core en `vault-mock`: un simulador local **con el mismo contrato HTTP** que tendría el buró real, migrable a producción cambiando únicamente `APP_BUREAU_BASE_URL`/`APP_BUREAU_AUTH_TOKEN` en `credit-orchestrator` — cero cambios de código.

Ver `handoff.md` en `credit-orchestrator` (Etapa 2) para el plan completo del que esto es una pieza.

## Setup

```bash
cd central-riesgo-mock
python -m venv venv
.\venv\Scripts\Activate.ps1        # Windows PowerShell
pip install -r requirements.txt

uvicorn app.main:app --reload --port 9100
```

Swagger UI: `http://localhost:9100/docs`. Health check: `GET /health`.

No hay test suite ni build step — se verifica pegándole al endpoint corriendo, igual que `vault-mock`.

## Autenticación

Header `X-Api-Key` (**no** `X-Auth-Token` de Vault) — a propósito distinto, porque una central de riesgo es un proveedor externo real, no parte de Vault Core, y ese tipo de API B2B se autentica típicamente con API key. Keys de desarrollo válidas: `mock-bureau-key`, `mock-bureau-test-key` (ver `app/auth.py`).

## Endpoint

### `GET /v1/buro/{cedula}`

Siempre responde `200` con un perfil determinístico — nunca `404`: en un buró real, toda cédula tiene al menos un registro de "sin historial" (thin file), así que "no encontrado" no es un estado real de este dominio.

```json
{
  "cedula": "1023456789",
  "fecha_corte": "2026-08-07",
  "fuente": "DATACREDITO_MOCK",
  "score_buro": 880,
  "tiene_historial": true,
  "mora_vigente": false,
  "dias_mora_vigente": 0,
  "mora_ultimos_12_meses": false,
  "endeudamiento_total": 2000000.0,
  "consultas_recientes": 1,
  "reportado_negativo": false,
  "reportes_negativos": []
}
```

`score_buro` usa la escala real de DataCrédito (150-950) — a propósito distinta de la escala 0-1000 del modelo interno de `credit-ai-service`: son dos señales independientes.

## Perfiles determinísticos (`app/store.py`)

Para que la demo sea reproducible, no hay aleatoriedad. Dos cédulas replican los botones "Ejemplo aprobable"/"Ejemplo rechazable" que ya existen en `credit-dashboard`:

| Cédula | Perfil | Score buró | Mora vigente | Reportado negativo |
|---|---|---|---|---|
| `1023456789` (María Pérez, "Ejemplo aprobable") | Limpio | 880 | No | No |
| `8888888888` (Carlos Testeo, "Ejemplo rechazable") | Moroso | 310 | Sí, 145 días | Sí |

Cualquier otra cédula cae en uno de cuatro arquetipos (limpio / endeudado sin mora / mora >90 días / sin historial), elegido de forma determinística por hash de la cédula — nunca aleatorio, nunca 404.
