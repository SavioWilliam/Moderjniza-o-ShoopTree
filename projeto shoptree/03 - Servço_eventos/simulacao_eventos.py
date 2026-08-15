"""
Simulação de Arquitetura Orientada a Eventos (Event-Driven Architecture)
Demonstração dos componentes Producer, EventBus e Consumer/Subscribers.
Suporta Modo Automático (para Vídeo Pitch) e Modo Interativo.
"""

import time
from typing import Callable, Dict, List


# --- BARRAMENTO DE EVENTOS (EVENT BUS) ---
class EventBus:

    def __init__(self):
        # Mapeia nome do evento para lista de funções consumidoras
        self._subscribers: Dict[str, List[Callable]] = {}

    def subscribe(self, event_type: str, handler: Callable):
        """Inscreve um consumidor em um tópico de evento."""
        if event_type not in self._subscribers:
            self._subscribers[event_type] = []
        self._subscribers[event_type].append(handler)
        print(
            f"[EVENT BUS] Consumidor '{handler.__name__}' inscrito no topico '{event_type}'."
        )

    def publish(self, event_type: str, payload: dict):
        """Publica um evento para todos os consumidores inscritos."""
        print(f"\n[EVENT BUS] Evento publicado: {event_type}")
        print(f"[EVENT BUS] Dados: {payload}")

        if event_type in self._subscribers:
            for handler in self._subscribers[event_type]:
                handler(payload)
        else:
            print(f"[EVENT BUS] Nenhum consumidor para o evento '{event_type}'.")


# --- CONSUMIDORES (CONSUMERS) ---
def servico_pagamento_consumer(event_data: dict):
    """Consumidor: Recebe a compra gerada e inicia a cobrança."""
    print(
        f"\n  -> [CONSUMER: PAGAMENTO] Evento recebido para o Pedido #{event_data['pedido_id']}"
    )
    print(
        f"     Iniciando reserva e cobranca no valor total de R$ {event_data['valor_total']:.2f}..."
    )
    time.sleep(0.4)
    print("     STATUS: Pagamento processado com sucesso!")


def servico_notificacao_consumer(event_data: dict):
    """Consumidor: Recebe a compra gerada e envia e-mail ao cliente."""
    print(
        f"\n  -> [CONSUMER: NOTIFICACAO] Evento recebido para o Pedido #{event_data['pedido_id']}"
    )
    print(
        f"     Enviando e-mail de confirmacao para {event_data['cliente_email']}..."
    )
    time.sleep(0.4)
    print("     STATUS: Notificacao enviada!")


# --- PRODUTOR (PRODUCER) ---
class ServicoPedidosProducer:

    def __init__(self, bus: EventBus):
        self.bus = bus

    def criar_pedido(
        self, pedido_id: int, cliente_email: str, valor_total: float
    ):
        print("\n" + "=" * 55)
        print(f"[PRODUCER: PEDIDOS] Criando Novo Pedido #{pedido_id}...")
        evento_payload = {
            "pedido_id": pedido_id,
            "cliente_email": cliente_email,
            "valor_total": valor_total,
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
        }

        # Dispara o evento no barramento
        self.bus.publish("PEDIDO_CRIADO", evento_payload)


# --- MODOS DE EXECUÇÃO ---
def modo_automatico(pedidos_service: ServicoPedidosProducer):
    print("\n--- INICIANDO DEMONSTRACAO AUTOMATICA ---")
    pedidos_service.criar_pedido(
        pedido_id=1050, cliente_email="savio@email.com", valor_total=299.90
    )
    print("\n" + "=" * 55)
    print("=== FLUXO DE EVENTOS AUTOMATICO CONCLUIDO CON SUCESSO ===")


def modo_interativo(pedidos_service: ServicoPedidosProducer):
    print("\n--- INICIANDO MODO INTERATIVO ---")
    contador_id = 2001

    while True:
        print("\n" + "-" * 40)
        print("MENU DE PEDIDOS:")
        print("1 - Inserir novo pedido manualmente")
        print("2 - Voltar / Sair")

        opcao = input("Escolha uma opcao (1 ou 2): ").strip()

        if opcao == "1":
            try:
                email = input("Digite o e-mail do cliente: ").strip()
                if not email:
                    email = "cliente@email.com"

                valor = float(input("Digite o valor do pedido (ex: 150.50): R$ "))

                # Dispara o evento com os dados digitados
                pedidos_service.criar_pedido(
                    pedido_id=contador_id,
                    cliente_email=email,
                    valor_total=valor,
                )
                contador_id += 1
            except ValueError:
                print(
                    "\n[ERRO]: Valor invalido! Por favor digite um numero (ex: 99.90)."
                )

        elif opcao == "2":
            print("\nSaindo do modo interativo...")
            break
        else:
            print("\n[ERRO]: Opcao invalida! Escolha 1 ou 2.")


# --- PROGRAMA PRINCIPAL ---
def main():
    print("=======================================================")
    print("===   SHOOPTREE - SIMULACAO DE EVENTOS (EDA)        ===")
    print("=======================================================")

    # 1. Instancia o barramento
    barramento = EventBus()

    # 2. Inscreve os consumidores
    barramento.subscribe("PEDIDO_CRIADO", servico_pagamento_consumer)
    barramento.subscribe("PEDIDO_CRIADO", servico_notificacao_consumer)

    # 3. Instancia o produtor
    pedidos_service = ServicoPedidosProducer(barramento)

    # 4. Seleção de modo
    print("\n" + "-" * 55)
    print("Escolha como deseja rodar a simulacao:")
    print("1 - Modo Automatico (Demonstracao rapida para o Video Pitch)")
    print("2 - Modo Interativo (Inserir múltiplos pedidos manualmente)")

    escolha = input("Digite a opcao desejada (1 ou 2): ").strip()

    if escolha == "2":
        modo_interativo(pedidos_service)
    else:
        modo_automatico(pedidos_service)


if __name__ == "__main__":
    try:
        main()
    except Exception as erro:
        print(f"\n[ERRO NA EXECUCAO]: {erro}")
    finally:
        print("\n" + "=" * 55)
        input("Pressione ENTER para encerrar o programa...")