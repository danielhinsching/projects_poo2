from financas.categoria_gasto import CategoriaGasto
from financas.gasto import Gasto
from financas.orcamento import Orcamento


class TestOrcamento:

    def setup_method(self) -> None:
        cat = CategoriaGasto("Necessidades")
        self.aluguel = Gasto("Aluguel", 900.0, 12, cat)
        self.mercado = Gasto("Mercado", 450.0, 12, cat)

    def test_orcamento_vazio(self) -> None:
        orcamento = Orcamento()
        assert orcamento.quantidade_itens() == 0

    def test_adicionar_item_ao_orcamento(self) -> None:
        orcamento = Orcamento()
        orcamento.adicionar_item(self.aluguel, 1)
        assert orcamento.quantidade_itens() == 1

    def test_adicionar_multiplos_itens(self) -> None:
        orcamento = Orcamento()
        orcamento.adicionar_item(self.aluguel, 1)
        orcamento.adicionar_item(self.mercado, 1)
        assert orcamento.quantidade_itens() == 2

    def test_remover_item_do_orcamento(self) -> None:
        orcamento = Orcamento()
        orcamento.adicionar_item(self.aluguel, 1)
        orcamento.adicionar_item(self.mercado, 1)
        orcamento.remover_item(self.aluguel)
        assert orcamento.quantidade_itens() == 1

    def test_calcular_total_com_um_item(self) -> None:
        orcamento = Orcamento()
        orcamento.adicionar_item(self.aluguel, 1)
        assert orcamento.calcular_total() == 900.0

    def test_calcular_total_com_varios_itens(self) -> None:
        orcamento = Orcamento()
        orcamento.adicionar_item(self.aluguel, 1)
        orcamento.adicionar_item(self.mercado, 1)
        assert orcamento.calcular_total() == 1350.0

    def test_calcular_total_orcamento_vazio(self) -> None:
        orcamento = Orcamento()
        assert orcamento.calcular_total() == 0.0

    def test_adicionar_quantidade_invalida(self) -> None:
        orcamento = Orcamento()
        try:
            orcamento.adicionar_item(self.aluguel, 0)
            assert False, "Deveria ter lançado exceção"
        except ValueError:
            pass

    def test_esvaziar_orcamento(self) -> None:
        orcamento = Orcamento()
        orcamento.adicionar_item(self.aluguel, 1)
        orcamento.adicionar_item(self.mercado, 1)
        orcamento.esvaziar()
        assert orcamento.quantidade_itens() == 0
