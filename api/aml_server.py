"""
AML HTTP API — сервис для проверки TRON-адресов.

Используется P2Pspb_bot (Node) и сайтом через POST /aml-check.
Запуск из корня проекта: uvicorn api.aml_server:app --host 127.0.0.1 --port 8000
"""

import os
import sys
import asyncio
import base64
import logging
import tempfile
from typing import Optional

# Корень проекта = родитель api/
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

try:
    from dotenv import load_dotenv
    load_dotenv(os.path.join(ROOT, ".env"))
except ImportError:
    pass

# Проверка обязательных переменных окружения
REQUIRED_ENV_VARS = ["TRONGRID_API_KEY", "DATABASE_URL"]
missing_vars = [var for var in REQUIRED_ENV_VARS if not os.getenv(var)]
if missing_vars:
    raise RuntimeError(f"Missing required environment variables: {', '.join(missing_vars)}")

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

# Импорты AML
from services.trongrid_client import TronGridClient, normalize_tron_address, validate_tron_address
from services.aml_trongrid_integration import AMLTronGridIntegration

logger = logging.getLogger("aml_api")
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s")

AMLGraphAnalyzer = None
try:
    from services.aml_graph_analyzer import AMLGraphAnalyzer
except ImportError:
    logger.warning("aml_graph_analyzer not available, PDF and graph summary will be skipped")

app = FastAPI(title="AML Risk API", version="1.0")


class AMLCheckRequest(BaseModel):
    """
    Модель запроса для проверки AML

    Attributes:
        address: TRON-адрес для проверки
        include_pdf: Включить генерацию PDF-отчета (если доступно)
    """
    address: str = Field(..., description="TRON-адрес для проверки")
    include_pdf: bool = Field(False, description="Включить генерацию PDF-отчета")


class AMLCheckResponse(BaseModel):
    ok: bool
    address: str
    risk_score: int
    risk_level: str
    summary: str
    transaction_count: int
    unique_sources: int
    graph: Optional[dict] = None
    risk_factors: list = []
    pdf_base64: Optional[str] = None
    error: Optional[str] = None


def _build_summary(analysis: dict, graph_analysis: Optional[dict]) -> str:
    parts = []
    parts.append(f"Risk: {analysis.get('risk_score', 0)}/100 ({analysis.get('risk_level', 'UNKNOWN')})")
    parts.append(f"Transactions: {analysis.get('transaction_count', 0)}, sources: {analysis.get('unique_sources', 0)}")
    if graph_analysis:
        parts.append(
            f"Graph: {graph_analysis.get('num_nodes', 0)} nodes, "
            f"{graph_analysis.get('num_edges', 0)} edges"
        )
    return " | ".join(parts)


@app.post("/aml-check", response_model=AMLCheckResponse)
async def aml_check(body: AMLCheckRequest):
    """Проверка TRON-адреса: AML анализ + граф, опционально PDF в base64."""
    raw = (body.address or "").strip()
    if not raw:
        raise HTTPException(status_code=400, detail="address is required")

    try:
        normalized = normalize_tron_address(raw)
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Invalid TRON address: {e}")

    if not validate_tron_address(normalized):
        raise HTTPException(status_code=400, detail="Invalid TRON address format")

    trongrid_client = TronGridClient()
    aml_integration = AMLTronGridIntegration()

    try:
        # 1. История транзакций
        transactions = await trongrid_client.get_complete_transaction_history(
            normalized, limit=1000, include_trx=True, include_trc20=True
        )
        if not transactions:
            return AMLCheckResponse(
                ok=True,
                address=normalized,
                risk_score=0,
                risk_level="UNKNOWN",
                summary="No transactions found for this address.",
                transaction_count=0,
                unique_sources=0,
            )

        # 2. AML анализ
        analysis = await aml_integration.analyze_address_with_history(
            normalized, check_depth=2, max_transactions=1000
        )

        graph_analysis = None
        pdf_base64 = None

        if AMLGraphAnalyzer:
            graph_analyzer = AMLGraphAnalyzer()
            graph = graph_analyzer.build_transaction_graph(transactions, normalized)
            graph_analysis = graph_analyzer.analyze_graph(graph, target_address=normalized)

            if body.include_pdf:
                try:
                    pdf_path = graph_analyzer.generate_pdf_report(
                        normalized, analysis, graph_analysis, output_path=None
                    )
                    if pdf_path and os.path.isfile(pdf_path):
                        with open(pdf_path, "rb") as f:
                            pdf_base64 = base64.b64encode(f.read()).decode("utf-8")
                        try:
                            os.remove(pdf_path)
                        except Exception:
                            pass
                except Exception as e:
                    logger.warning("PDF generation failed: %s", e)

        summary = _build_summary(analysis, graph_analysis)
        risk_factors = analysis.get("risk_factors", [])[:10]

        graph_payload = None
        if graph_analysis:
            graph_payload = {
                "num_nodes": graph_analysis.get("num_nodes", 0),
                "num_edges": graph_analysis.get("num_edges", 0),
                "total_volume": graph_analysis.get("total_volume", 0),
                "graph_density": graph_analysis.get("graph_density", 0),
            }

        return AMLCheckResponse(
            ok=True,
            address=normalized,
            risk_score=analysis.get("risk_score", 0),
            risk_level=analysis.get("risk_level", "UNKNOWN"),
            summary=summary,
            transaction_count=analysis.get("transaction_count", 0),
            unique_sources=analysis.get("unique_sources", 0),
            graph=graph_payload,
            risk_factors=risk_factors,
            pdf_base64=pdf_base64,
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.exception("AML check failed")
        raise HTTPException(status_code=500, detail=str(e)[:200])
    finally:
        await trongrid_client.close()
        await aml_integration.close()


@app.get("/health")
async def health():
    return {"status": "ok", "service": "aml-api"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
