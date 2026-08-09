"""
Central de Riesgo Mock — punto de entrada.

Simula una central de riesgo colombiana (DataCredito/TransUnion) para que
credit-orchestrator pueda desarrollarse y demostrarse sin convenio comercial
ni acceso real a esas APIs. Mismo espiritu que vault-mock para Vault Core:
un simulador fiel al contrato HTTP, migrable a un buro real cambiando
unicamente APP_BUREAU_BASE_URL/APP_BUREAU_AUTH_TOKEN en credit-orchestrator.

Ver handoff.md en credit-orchestrator, Etapa 2.
"""
import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api import buro
from app.core.telemetry import setup_telemetry

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)

app = FastAPI(
    title="Central de Riesgo Mock",
    description="Simulador local de buro de credito (DataCredito/TransUnion) para desarrollo offline",
    version="1.0.0",
)

setup_telemetry(app, "central-riesgo-mock")

# CORS — igual que vault-mock, solo para permitir inspeccion manual desde
# el navegador en desarrollo. En producción solo credit-orchestrator llama
# a este servicio, nunca el navegador directamente.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:4200", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["GET"],
    allow_headers=["*"],
    max_age=3600,
)

app.include_router(buro.router)


@app.get("/health")
def health_check():
    return {"status": "ok", "service": "central-riesgo-mock", "version": "1.0.0"}


@app.get("/")
def root():
    return {
        "service": "Central de Riesgo Mock",
        "docs": "/docs",
        "endpoints": ["GET /health", "GET /v1/buro/{cedula}"],
    }
