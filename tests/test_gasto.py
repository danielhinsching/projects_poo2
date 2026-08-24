from financas.categoria_gasto import CategoriaGasto
from financas.gasto import Gasto


class TestGasto:

    def setup_method(self) -> None:
        self.cat = CategoriaGasto("Necessidades")

    def test_cria_gasto_com_atributos(self) -> None:
        g = Gasto("Aluguel", 900.0, 12, self.cat)
        assert g.nome == "Aluguel"
        assert g.valor == 900.0
        assert g.quantidade_parcelas == 12
        assert g.categoria is self.cat

    def test_gasto_pendente_com_parcelas(self) -> None:
        g = Gasto("Aluguel", 900.0, 12, self.cat)
        assert g.esta_pendente() is True

    def test_gasto_nao_pendente_sem_parcelas(self) -> None:
        g = Gasto("Aluguel", 900.0, 0, self.cat)
        assert g.esta_pendente() is False

    def test_gasto_nao_pendente_com_parcelas_negativas(self) -> None:
        g = Gasto("Aluguel", 900.0, -1, self.cat)
        assert g.esta_pendente() is False

    def test_aplicar_desconto_valido(self) -> None:
        g = Gasto("Aluguel", 900.0, 12, self.cat)
        g.aplicar_desconto(10)
        assert g.valor == 810.0

    def test_aplicar_desconto_invalido_abaixo_de_zero(self) -> None:
        g = Gasto("Aluguel", 900.0, 12, self.cat)
        try:
            g.aplicar_desconto(-5)
            assert False, "Deveria ter lançado exceção"
        except ValueError:
            pass

    def test_aplicar_desconto_invalido_acima_de_cem(self) -> None:
        g = Gasto("Aluguel", 900.0, 12, self.cat)
        try:
            g.aplicar_desconto(150)
            assert False, "Deveria ter lançado exceção"
        except ValueError:
            pass

    def test_reajustar_valor_valido(self) -> None:
        g = Gasto("Aluguel", 900.0, 12, self.cat)
        g.reajustar_valor(950.0)
        assert g.valor == 950.0

    def test_reajustar_valor_invalido_negativo(self) -> None:
        g = Gasto("Aluguel", 900.0, 12, self.cat)
        try:
            g.reajustar_valor(-100)
            assert False, "Deveria ter lançado exceção"
        except ValueError:
            pass

    def test_reajustar_valor_invalido_zero(self) -> None:
        g = Gasto("Aluguel", 900.0, 12, self.cat)
        try:
            g.reajustar_valor(0)
            assert False, "Deveria ter lançado exceção"
        except ValueError:
            pass

    def test_verificando_valor_descricao(self) -> None:
        g = Gasto("Internet", 120.0, 12, self.cat, "Plano 500 mega")
        assert g.descricao == "Plano 500 mega"
