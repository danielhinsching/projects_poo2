from financas.item_orcamento import ItemOrcamento


class Orcamento:

    def __init__(self) -> None:
        self.itens: list[ItemOrcamento] = []

    def adicionar_item(self, gasto: "Gasto", quantidade: int) -> None:
        if quantidade <= 0:
            raise ValueError("Quantidade deve ser positiva")
        self.itens.append(ItemOrcamento(gasto, quantidade))

    def remover_item(self, gasto: "Gasto") -> None:
        self.itens = [i for i in self.itens if i.gasto is not gasto]

    def calcular_total(self) -> float:
        return sum(item.calcular_subtotal() for item in self.itens)

    def quantidade_itens(self) -> int:
        return len(self.itens)

    def esvaziar(self) -> None:
        if self.quantidade_itens() <= 0:
            raise ValueError("Orcamento vazio")
        else:
            self.itens.clear()


if __name__ == "__main__":
    from financas.categoria_gasto import CategoriaGasto
    from financas.gasto import Gasto

    cat = CategoriaGasto("Necessidades")
    aluguel = Gasto("Aluguel", 900.0, 12, cat)
    mercado = Gasto("Mercado", 450.0, 12, cat)

    orcamento = Orcamento()
    orcamento.adicionar_item(aluguel, 1)
    orcamento.adicionar_item(mercado, 1)

    print(f"Itens no orcamento: {orcamento.quantidade_itens()}")
    print(f"Total: R$ {orcamento.calcular_total():.2f}")
    orcamento.esvaziar()
    print(f"Quantidade: {orcamento.quantidade_itens()}")
