from datetime import date

import pytest
from financeiro.categoria import Categoria
from financeiro.conta import Conta
from financeiro.lancamento import Lancamento


class TestLancamento:

    def setup_method(self) -> None:
        self.moradia = Categoria("Moradia")
        self.renda = Categoria("Renda")
        self.data = date(2026, 11, 5)

    def test_cria_lancamento_debito(self) -> None:
        lanc = Lancamento("Aluguel", 900.0, self.data, self.moradia, Lancamento.DEBITO)
        assert lanc.descricao == "Aluguel"
        assert lanc.valor == 900.0
        assert lanc.data == self.data
        assert lanc.categoria is self.moradia
        assert lanc.tipo == "debito"
        assert lanc.eh_debito() is True
        assert lanc.eh_credito() is False

    def test_cria_lancamento_credito(self) -> None:
        lanc = Lancamento("Bolsa", 700.0, self.data, self.renda, Lancamento.CREDITO)
        assert lanc.eh_credito() is True
        assert lanc.eh_debito() is False

    def test_valor_com_sinal_debito_e_negativo(self) -> None:
        lanc = Lancamento("Aluguel", 900.0, self.data, self.moradia, Lancamento.DEBITO)
        assert lanc.valor_com_sinal() == -900.0

    def test_valor_com_sinal_credito_e_positivo(self) -> None:
        lanc = Lancamento("Bolsa", 700.0, self.data, self.renda, Lancamento.CREDITO)
        assert lanc.valor_com_sinal() == 700.0

    def test_alterar_valor_valido(self) -> None:
        lanc = Lancamento("Aluguel", 900.0, self.data, self.moradia, Lancamento.DEBITO)
        lanc.valor = 950.0
        assert lanc.valor == 950.0

    def test_valor_zero(self) -> None:
        with pytest.raises(ValueError, match="positivo"):
            Lancamento("Aluguel", 0, self.data, self.moradia, Lancamento.DEBITO)

    def test_valor_negativo(self) -> None:
        with pytest.raises(ValueError, match="positivo"):
            Lancamento("Aluguel", -900.0, self.data, self.moradia, Lancamento.DEBITO)

    def test_setter_rejeita_valor_invalido(self) -> None:
        lanc = Lancamento("Aluguel", 900.0, self.data, self.moradia, Lancamento.DEBITO)
        with pytest.raises(ValueError):
            lanc.valor = -1.0
        assert lanc.valor == 900.0

    def test_tipo_invalido(self) -> None:
        with pytest.raises(ValueError, match="Tipo inválido"):
            Lancamento("Aluguel", 900.0, self.data, self.moradia, "saque")

    def test_tipo_com_maiuscula_e_invalido(self) -> None:
        with pytest.raises(ValueError):
            Lancamento("Aluguel", 900.0, self.data, self.moradia, "DEBITO")

    def test_descricao_vazia(self) -> None:
        with pytest.raises(ValueError, match="Descrição"):
            Lancamento("", 900.0, self.data, self.moradia, Lancamento.DEBITO)

    def test_descricao_so_espacos(self) -> None:
        with pytest.raises(ValueError):
            Lancamento("   ", 900.0, self.data, self.moradia, Lancamento.DEBITO)

    def test_data_invalida(self) -> None:
        with pytest.raises(ValueError, match="Data"):
            Lancamento("Aluguel", 900.0, "2026-11-05", self.moradia, Lancamento.DEBITO)

    def test_categoria_invalida(self) -> None:
        with pytest.raises(ValueError, match="Categoria"):
            Lancamento("Aluguel", 900.0, self.data, "Moradia", Lancamento.DEBITO)

    def test_tipo_e_somente_leitura(self) -> None:
        lanc = Lancamento("Aluguel", 900.0, self.data, self.moradia, Lancamento.DEBITO)
        with pytest.raises(AttributeError):
            lanc.tipo = Lancamento.CREDITO

    @pytest.mark.parametrize("valor", [float("nan"), float("inf"), float("-inf")])
    def test_valor_nao_finito_na_criacao(self, valor: float) -> None:
        with pytest.raises(ValueError, match="finito"):
            Lancamento("Aluguel", valor, self.data, self.moradia, Lancamento.DEBITO)

    @pytest.mark.parametrize("valor", [float("nan"), float("inf")])
    def test_setter_rejeita_valor_nao_finito(self, valor: float) -> None:
        lanc = Lancamento("Aluguel", 900.0, self.data, self.moradia, Lancamento.DEBITO)
        with pytest.raises(ValueError, match="finito"):
            lanc.valor = valor
        assert lanc.valor == 900.0

    @pytest.mark.parametrize("valor", ["10", None, True])
    def test_valor_de_tipo_invalido(self, valor: object) -> None:
        with pytest.raises(ValueError):
            Lancamento("Aluguel", valor, self.data, self.moradia, Lancamento.DEBITO)

    # --- travamento ---

    def test_novo_lancamento_nao_esta_travado(self) -> None:
        lanc = Lancamento("Aluguel", 900.0, self.data, self.moradia, Lancamento.DEBITO)
        assert lanc.travado is False

    def test_travado_rejeita_alteracao_de_valor_e_descricao(self) -> None:
        lanc = Lancamento("Aluguel", 900.0, self.data, self.moradia, Lancamento.DEBITO)
        lanc.travar()
        assert lanc.travado is True
        with pytest.raises(ValueError, match="período fechado"):
            lanc.valor = 1.0
        with pytest.raises(ValueError, match="período fechado"):
            lanc.descricao = "Outro"
        assert (lanc.valor, lanc.descricao) == (900.0, "Aluguel")

    def test_travado_continua_legivel(self) -> None:
        lanc = Lancamento("Aluguel", 900.0, self.data, self.moradia, Lancamento.DEBITO)
        lanc.travar()
        assert lanc.valor_com_sinal() == -900.0

    # --- conta ---

    def test_conta_padrao_e_none(self) -> None:
        lanc = Lancamento("Aluguel", 900.0, self.data, self.moradia, Lancamento.DEBITO)
        assert lanc.conta is None

    def test_conta_informada(self) -> None:
        conta = Conta("Nubank")
        lanc = Lancamento("Aluguel", 900.0, self.data, self.moradia, Lancamento.DEBITO, conta)
        assert lanc.conta is conta

    def test_conta_invalida(self) -> None:
        with pytest.raises(ValueError, match="Conta"):
            Lancamento("Aluguel", 900.0, self.data, self.moradia, Lancamento.DEBITO, "Nubank")

    def test_conta_e_somente_leitura(self) -> None:
        lanc = Lancamento("Aluguel", 900.0, self.data, self.moradia, Lancamento.DEBITO)
        with pytest.raises(AttributeError):
            lanc.conta = Conta("Nubank")
