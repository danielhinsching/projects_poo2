class ItemOrcamento:

    def __init__(self, gasto: "Gasto", quantidade: int) -> None:
        self.gasto = gasto
        self.quantidade = quantidade
        self.valor_no_momento = gasto.valor

    def calcular_subtotal(self) -> float:
        return self.valor_no_momento * self.quantidade


if __name__ == "__main__":
    from financas.categoria_gasto import CategoriaGasto
    from financas.gasto import Gasto

    cat = CategoriaGasto("Necessidades")
    aluguel = Gasto("Aluguel", 900.0, 12, cat)
    item = ItemOrcamento(aluguel, 1)
    print(f"Subtotal: R$ {item.calcular_subtotal():.2f}")
