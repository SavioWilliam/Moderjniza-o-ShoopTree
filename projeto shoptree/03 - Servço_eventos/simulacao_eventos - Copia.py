"""
ShoopTree - Simulação de Arquitetura Orientada a Eventos (EDA)
Integração Completa: Seleção de Produtos -> Escolha de Pagamento (Strategy) -> Disparo do Evento
"""

from abc import ABC, abstractmethod
import time
from typing import Callable, Dict, List

# -------------------------------------------------------------
# 1. DESIGN PATTERN: STRATEGY (Formas de Pagamento)
# -------------------------------------------------------------


class EstrategiaPagamento(ABC):

    @abstractmethod
    def processar(self, valor: float) -> str:
        pass


class PagamentoPIX(EstrategiaPagamento):

    def processar(self, valor: float) -> str:
        return f"R$ {valor:.2f} aprovado instantaneamente via PIX."


class PagamentoCartao(EstrategiaPagamento):

    def processar(self, valor: float) -> str:
        return f"R$ {valor:.2f} aprovado no Cartão de Crédito."


class PagamentoBoleto(EstrategiaPagamento):

    def processar(self, valor: float) -> str:
        return f"Boleto emitido no valor de R$ {valor:.2f}."


# -------------------------------------------------------------
# 2. BARRAMENTO DE EVENTOS (EVENT BUS)
# -------------------------------------------------------------


class EventBus:

    def __init__(self):
        self._subscribers: Dict[str, List[Callable]] = {}

    def subscribe(self, event_type: str, handler: Callable):
        if event_type not in self._subscribers:
            self._subscribers[event_type] = []
        self._subscribers[event_type].append(handler)

    def publish(self, event_type: str, payload: dict):
        print(f"\n[EVENT BUS] Evento publicado: '{event_type}'")
        print(f"[EVENT BUS] Payload: {payload}")

        if event_type in self._subscribers:
            for handler in self._subscribers[event_type]:
                handler(payload)


# -------------------------------------------------------------
# 3. CONSUMIDORES DE EVENTOS (CONSUMERS)
# -------------------------------------------------------------


def servico_pagamento_consumer(event_data: dict):
    print(
        f"\n  -> [CONSUMER: PAGAMENTO] Processando pedido #{event_data['pedido_id']}"
    )
    print(
        f"     Item: {event_data['produto_nome']} (Qtd: {event_data['quantidade']})"
    )
    print(f"     Status financeiro: {event_data['detalhes_pagamento']}")


def servico_notificacao_consumer(event_data: dict):
    print(
        f"\n  -> [CONSUMER: NOTIFICACAO] Enviando e-mail para {event_data['cliente_email']}"
    )
    print(
        f"     Confirmacao de compra no valor total de R$ {event_data['valor_total']:.2f} enviada!"
    )


# -------------------------------------------------------------
# 4. PRODUTOR DE EVENTOS (PRODUCER)
# -------------------------------------------------------------


class ServicoPedidosProducer:

    def __init__(self, bus: EventBus):
        self.bus = bus

    def fechar_compra(
        self,
        pedido_id: int,
        cliente_email: str,
        produto_nome: str,
        qtd: int,
        valor_total: float,
        metodo_pagamento: str,
        detalhes_pagamento: str,
    ):

        print("\n" + "=" * 60)
        print(f"[PRODUCER: PEDIDOS] Fechando Compra do Pedido #{pedido_id}...")

        evento_payload = {
            "pedido_id": pedido_id,
            "cliente_email": cliente_email,
            "produto_nome": produto_nome,
            "quantidade": qtd,
            "valor_total": valor_total,
            "metodo_pagamento": metodo_pagamento,
            "detalhes_pagamento": detalhes_pagamento,
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
        }

        # Publica o evento no barramento
        self.bus.publish("PEDIDO_CRIADO", evento_payload)


# -------------------------------------------------------------
# 5. FLUXO INTERATIVO COMPLETO (Sua ideia na prática!)
# -------------------------------------------------------------

# Catálogo simulado do Serviço de Produtos
CATALOGO = {
    "1": {"nome": "Mouse Gamer RGB", "preco": 150.00},
    "2": {"nome": "Teclado Mecanico", "preco": 350.00},
    "3": {"nome": "Monitor 144Hz", "preco": 1200.00},
}


def fluxo_interativo(
    pedidos_service: ServicoPedidosProducer, contador_id: int
):
    print("\n--- ETAPA 1: SELECAO DE PRODUTOS ---")
    print("Produtos disponiveis no catalogo:")
    for key, prod in CATALOGO.items():
        print(f"  {key} - {prod['nome']} (R$ {prod['preco']:.2f})")

    opcao_prod = input("\nEscolha o numero do produto (1, 2 ou 3): ").strip()
    if opcao_prod not in CATALOGO:
        print("[ERRO]: Opcao de produto invalida. Usando Produto 1 por padrao.")
        opcao_prod = "1"

    prod_selecionado = CATALOGO[opcao_prod]

    try:
        qtd = int(input(f"Digite a quantidade de '{prod_selecionado['nome']}': "))
        if qtd <= 0:
            qtd = 1
    except ValueError:
        qtd = 1

    valor_total = prod_selecionado["preco"] * qtd
    print(
        f"-> Total calculado: {qtd}x {prod_selecionado['nome']} = R$ {valor_total:.2f}"
    )

    print("\n--- ETAPA 2: FORMA DE PAGAMENTO (Strategy Pattern) ---")
    print("1 - PIX")
    print("2 - Cartao de Credito")
    print("3 - Boleto")

    opcao_pag = input("Escolha a forma de pagamento (1, 2 ou 3): ").strip()

    if opcao_pag == "1":
        estrategia = PagamentoPIX()
        nome_metodo = "PIX"
    elif opcao_pag == "2":
        estrategia = PagamentoCartao()
        nome_metodo = "CARTAO"
    else:
        estrategia = PagamentoBoleto()
        nome_metodo = "BOLETO"

    # Aplicação do Strategy Pattern
    detalhes_pagamento = estrategia.processar(valor_total)

    email = input("\n--- ETAPA 3: Digite seu e-mail para notificacao: ").strip()
    if not email:
        email = "savio@email.com"

    # Dispara a simulação de eventos
    pedidos_service.fechar_compra(
        pedido_id=contador_id,
        cliente_email=email,
        produto_nome=prod_selecionado["nome"],
        qtd=qtd,
        valor_total=valor_total,
        metodo_pagamento=nome_metodo,
        detalhes_pagamento=detalhes_pagamento,
    )


def main():
    print("=======================================================")
    print("===  SHOOPTREE - SIMULACAO INTEGRADORA DE EVENTOS   ===")
    print("=======================================================")

    barramento = EventBus()
    barramento.subscribe("PEDIDO_CRIADO", servico_pagamento_consumer)
    barramento.subscribe("PEDIDO_CRIADO", servico_notificacao_consumer)

    pedidos_service = ServicoPedidosProducer(barramento)

    contador = 1001
    while True:
        fluxo_interativo(pedidos_service, contador)
        contador += 1

        print("\n" + "-" * 50)
        continuar = (
            input("Deseja simular outra compra? (s/n): ").strip().lower()
        )
        if continuar != "s":
            break


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"\n[ERRO]: {e}")
    finally:
        print("\n" + "=" * 50)
        input("Pressione ENTER para encerrar...")