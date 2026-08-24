from financas.categoria_gasto import CategoriaGasto


class Gasto:

    def __init__(
        self, nome: str, valor: float, quantidade_parcelas: int, categoria: CategoriaGasto, descricao=None
    ) -> None:
        self.nome = nome
        self.valor = valor
        self.quantidade_parcelas = quantidade_parcelas
        self.categoria = categoria
        self.descricao = descricao

    def esta_pendente(self) -> bool:
        return self.quantidade_parcelas > 0

    def aplicar_desconto(self, percentual: float) -> None:
        if not 0 <= percentual <= 100:
            raise ValueError("Percentual deve estar entre 0 e 100")
        self.valor -= self.valor * (percentual / 100)

    def reajustar_valor(self, novo_valor: float) -> None:
        if novo_valor <= 0:
            raise ValueError("Valor deve ser positivo")
        self.valor = novo_valor


if __name__ == "__main__":
    from financas.categoria_gasto import CategoriaGasto

    cat = CategoriaGasto("Necessidades")
    aluguel = Gasto("Aluguel", 900.0, 12, cat)
    print(f"Gasto: {aluguel.nome}, Valor: {aluguel.valor}, Pendente: {aluguel.esta_pendente()}")

    aluguel.aplicar_desconto(5)
    print(f"Com 5% de desconto por pagamento a vista: {aluguel.valor}")

    aluguel.reajustar_valor(950.0)
    print(f"Valor reajustado: {aluguel.valor}")
