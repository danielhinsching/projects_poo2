from financas.categoria_gasto import CategoriaGasto
from financas.gasto import Gasto
from financas.item_orcamento import ItemOrcamento


class TestItemOrcamento:

    def setup_method(self) -> None:
        cat = CategoriaGasto("Necessidades")
        self.aluguel = Gasto("Aluguel", 900.0, 12, cat)

    def test_cria_item_com_gasto_e_quantidade(self) -> None:
        item = ItemOrcamento(self.aluguel, 2)
        assert item.gasto is self.aluguel
        assert item.quantidade == 2

    def test_valor_no_momento_igual_valor_do_gasto(self) -> None:
        item = ItemOrcamento(self.aluguel, 2)
        assert item.valor_no_momento == 900.0

    def test_valor_no_momento_congela_valor_da_criacao(self) -> None:
        item = ItemOrcamento(self.aluguel, 2)
        self.aluguel.reajustar_valor(950.0)
        assert item.valor_no_momento == 900.0

    def test_calcular_subtotal(self) -> None:
        item = ItemOrcamento(self.aluguel, 2)
        assert item.calcular_subtotal() == 1800.0

    def test_subtotal_com_quantidade_um(self) -> None:
        item = ItemOrcamento(self.aluguel, 1)
        assert item.calcular_subtotal() == 900.0
