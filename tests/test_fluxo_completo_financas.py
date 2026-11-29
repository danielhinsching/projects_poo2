from financas.categoria_gasto import CategoriaGasto
from financas.gasto import Gasto
from financas.orcamento import Orcamento
from financas.pessoa import Pessoa


class TestFluxoFinancas:

    def setup_method(self) -> None:
        self.necessidades = CategoriaGasto("Necessidades")
        self.desejos = CategoriaGasto("Desejos")
        self.poupanca = CategoriaGasto("Poupança")

        self.aluguel = Gasto("Aluguel", 900.0, 12, self.necessidades)
        self.lazer = Gasto("Streaming e lazer", 150.0, 12, self.desejos)
        self.investimento = Gasto("Aporte investimento", 400.0, 12, self.poupanca)

    def test_fluxo_completo_do_mes(self) -> None:
        daniel = Pessoa("Daniel", "daniel@email.com")

        daniel.receber_bolsa(700.0)
        daniel.dar_aula()
        daniel.dar_aula()
        assert daniel.renda_total == 1400.0

        daniel.orcamento = Orcamento()
        daniel.orcamento.adicionar_item(self.aluguel, 1)
        daniel.orcamento.adicionar_item(self.lazer, 1)
        daniel.orcamento.adicionar_item(self.investimento, 1)

        assert daniel.possui_orcamento() is True
        assert daniel.orcamento.quantidade_itens() == 3
        assert daniel.orcamento.calcular_total() == 1450.0

        assert daniel.saldo() == -50.0

    def test_orcamento_dentro_da_renda(self) -> None:
        daniel = Pessoa("Daniel", "daniel@email.com")
        daniel.receber_bolsa(700.0)
        daniel.dar_aula()
        daniel.dar_aula()
        daniel.dar_aula()

        daniel.orcamento = Orcamento()
        daniel.orcamento.adicionar_item(self.aluguel, 1)
        daniel.orcamento.adicionar_item(self.lazer, 1)
        daniel.orcamento.adicionar_item(self.investimento, 1)

        assert daniel.saldo() == 300.0
