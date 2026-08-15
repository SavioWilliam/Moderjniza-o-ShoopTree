"""
Serviço de Pagamentos - ShoopTree
Framework: FastAPI
Pattern Utilizado: Strategy Pattern (Processamento de diferentes formas de pagamento)
Rotas: GET /pagamentos, POST /pagamentos
"""

from abc import ABC, abstractmethod
import uvicorn
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Optional

app = FastAPI(
    title="ShoopTree - Serviço de Pagamentos",
    description="API responsável pelo processamento de transações de pagamento.",
    version="1.0.0",
)

# -------------------------------------------------------------
# DESIGN PATTERN: STRATEGY
# -------------------------------------------------------------


class EstrategiaPagamento(ABC):

    @abstractmethod
    def processar(self, valor: float) -> str:
        pass


class PagamentoPIX(EstrategiaPagamento):

    def processar(self, valor: float) -> str:
        return f"Pagamento de R$ {valor:.2f} aprovado instantaneamente via PIX."


class PagamentoCartaoCredito(EstrategiaPagamento):

    def processar(self, valor: float) -> str:
        return (
            f"Pagamento de R$ {valor:.2f} aprovado no Cartão de Crédito em 1x."
        )


class PagamentoBoleto(EstrategiaPagamento):

    def processar(self, valor: float) -> str:
        return f"Boleto bancário emitido no valor de R$ {valor:.2f}. Aguardando compensação."


class ContextoPagamento:

    def __init__(self, estrategia: EstrategiaPagamento):
        self._estrategia = estrategia

    def executar_pagamento(self, valor: float) -> str:
        return self._estrategia.processar(valor)


# -------------------------------------------------------------
# DADOS EM MEMÓRIA & ENDPOINTS
# -------------------------------------------------------------

banco_pagamentos = [
    {
        "id": 1,
        "pedido_id": 101,
        "valor": 150.00,
        "metodo": "PIX",
        "status": "Aprovado",
        "detalhes": "Pagamento de R$ 150.00 aprovado instantaneamente via PIX.",
    }
]


class PagamentoInput(BaseModel):
    pedido_id: int
    valor: float
    metodo: str  # Opções: "PIX", "CARTAO", "BOLETO"


class PagamentoOutput(BaseModel):
    id: int
    pedido_id: int
    valor: float
    metodo: str
    status: str
    detalhes: str


@app.get(
    "/pagamentos",
    response_model=List[PagamentoOutput],
    summary="Listar Pagamentos",
)
def listar_pagamentos():
    """Retorna o histórico de transações de pagamento."""
    return banco_pagamentos


@app.post(
    "/pagamentos",
    response_model=PagamentoOutput,
    status_code=201,
    summary="Processar Pagamento",
)
def criar_pagamento(pagamento: PagamentoInput):
    """Processa uma cobrança aplicando o Design Pattern Strategy para selecionar o método de pagamento."""
    metodo_upper = pagamento.metodo.upper()

    # Aplicação do Strategy conforme a entrada
    if metodo_upper == "PIX":
        estrategia = PagamentoPIX()
    elif metodo_upper == "CARTAO":
        estrategia = PagamentoCartaoCredito()
    elif metodo_upper == "BOLETO":
        estrategia = PagamentoBoleto()
    else:
        raise HTTPException(
            status_code=400,
            detail="Método de pagamento inválido. Use: PIX, CARTAO ou BOLETO.",
        )

    contexto = ContextoPagamento(estrategia)
    mensagem_status = contexto.executar_pagamento(pagamento.valor)

    novo_id = len(banco_pagamentos) + 1 if banco_pagamentos else 1
    novo_pagamento = {
        "id": novo_id,
        "pedido_id": pagamento.pedido_id,
        "valor": pagamento.valor,
        "metodo": metodo_upper,
        "status": "Processado",
        "detalhes": mensagem_status,
    }

    banco_pagamentos.append(novo_pagamento)
    return novo_pagamento


if __name__ == "__main__":
    # Roda na porta 8002 para não conflitar com o serviço de produtos
    uvicorn.run(app, host="127.0.0.1", port=8002)

