"""
Serviço de Produtos - ShoopTree
Framework: FastAPI
Rotas: GET /produtos, POST /produtos
"""

import uvicorn
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Optional

app = FastAPI(
    title="ShoopTree - Serviço de Produtos",
    description="API responsável pela gestão e catálogo de produtos.",
    version="1.0.0",
)

# Banco de dados em memória para simulação
banco_produtos = [
    {"id": 1, "nome": "Mouse Gamer RGB", "preco": 150.00, "estoque": 25},
    {"id": 2, "nome": "Teclado Mecânico", "preco": 350.00, "estoque": 10},
]


# Schemas / DTOs
class ProdutoInput(BaseModel):
    nome: str
    preco: float
    estoque: int


class ProdutoOutput(BaseModel):
    id: int
    nome: str
    preco: float
    estoque: int


# Rotas da API
@app.get(
    "/produtos", response_model=List[ProdutoOutput], summary="Listar Produtos"
)
def listar_produtos():
    """Retorna todos os produtos cadastrados no catálogo."""
    return banco_produtos


@app.post(
    "/produtos",
    response_model=ProdutoOutput,
    status_code=201,
    summary="Cadastrar Produto",
)
def criar_produto(produto: ProdutoInput):
    """Cadastra um novo produto no catálogo."""
    novo_id = (
        len(banco_produtos) + 1 if banco_produtos else 1
    )  # Gera um novo ID simples
    novo_produto = {
        "id": novo_id,
        "nome": produto.nome,
        "preco": produto.preco,
        "estoque": produto.estoque,
    }
    banco_produtos.append(novo_produto)
    return novo_produto


if __name__ == "__main__":
    # Permite rodar o serviço apertando F5 no IDLE
    uvicorn.run(app, host="127.0.0.1", port=8001)
