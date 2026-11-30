import pytest
from financeiro.conta import Conta


class TestConta:

    def test_cria_conta_com_saldo_padrao(self) -> None:
        conta = Conta("Nubank")
        assert conta.nome == "Nubank"
        assert conta.saldo == 0.0

    def test_cria_conta_com_saldo_inicial(self) -> None:
        conta = Conta("Carteira", 150.0)
        assert conta.saldo == 150.0

    def test_creditar(self) -> None:
        conta = Conta("Nubank", 100.0)
        conta.creditar(50.0)
        assert conta.saldo == 150.0

    def test_debitar(self) -> None:
        conta = Conta("Nubank", 100.0)
        conta.debitar(30.0)
        assert conta.saldo == 70.0

    def test_saldo_e_somente_leitura(self) -> None:
        conta = Conta("Nubank")
        with pytest.raises(AttributeError):
            conta.saldo = 1000.0

    def test_nome_vazio(self) -> None:
        with pytest.raises(ValueError, match="não pode ser vazio"):
            Conta("")

    def test_creditar_valor_zero(self) -> None:
        conta = Conta("Nubank", 100.0)
        with pytest.raises(ValueError, match="positivo"):
            conta.creditar(0)
        assert conta.saldo == 100.0

    def test_creditar_valor_negativo(self) -> None:
        conta = Conta("Nubank")
        with pytest.raises(ValueError):
            conta.creditar(-10.0)

    def test_debitar_valor_zero(self) -> None:
        conta = Conta("Nubank", 100.0)
        with pytest.raises(ValueError):
            conta.debitar(0)
        assert conta.saldo == 100.0

    def test_debitar_valor_negativo(self) -> None:
        conta = Conta("Nubank", 100.0)
        with pytest.raises(ValueError):
            conta.debitar(-5.0)

    @pytest.mark.parametrize("valor", [float("nan"), float("inf")])
    def test_creditar_valor_nao_finito(self, valor: float) -> None:
        conta = Conta("Nubank", 100.0)
        with pytest.raises(ValueError, match="finito"):
            conta.creditar(valor)
        assert conta.saldo == 100.0

    @pytest.mark.parametrize("valor", [float("nan"), float("inf")])
    def test_debitar_valor_nao_finito(self, valor: float) -> None:
        conta = Conta("Nubank", 100.0)
        with pytest.raises(ValueError, match="finito"):
            conta.debitar(valor)
        assert conta.saldo == 100.0

    @pytest.mark.parametrize("saldo", [float("nan"), float("inf"), float("-inf")])
    def test_saldo_inicial_nao_finito(self, saldo: float) -> None:
        with pytest.raises(ValueError, match="finito"):
            Conta("Nubank", saldo)

    def test_saldo_inicial_negativo_e_valido(self) -> None:
        assert Conta("Cartão", -200.0).saldo == -200.0
