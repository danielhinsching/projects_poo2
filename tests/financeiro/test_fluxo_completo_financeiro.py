import re
from datetime import date

import pytest
from financeiro.categoria import Categoria
from financeiro.conciliacao import Conciliacao
from financeiro.conta import Conta
from financeiro.extrato import Extrato
from financeiro.fechamento import Fechamento
from financeiro.lancamento import Lancamento


class TestFluxoFinanceiro:

    def setup_method(self) -> None:
        self.renda = Categoria("Renda")
        self.moradia = Categoria("Moradia")
        self.alimentacao = Categoria("Alimentação")
        self.lazer = Categoria("Lazer")

        self.conta = Conta("Conta corrente", 500.0)

        # 1ª quinzena de novembro/2026 (ligada à conta corrente)
        self.bolsa = Lancamento(
            "Bolsa de pesquisa", 1200.0, date(2026, 11, 5), self.renda, Lancamento.CREDITO,
            self.conta,
        )
        self.aluguel = Lancamento(
            "Aluguel", 1100.0, date(2026, 11, 5), self.moradia, Lancamento.DEBITO, self.conta
        )
        self.mercado_1 = Lancamento(
            "Mercado", 400.0, date(2026, 11, 8), self.alimentacao, Lancamento.DEBITO, self.conta
        )

        # 2ª quinzena de novembro/2026
        self.aulas = Lancamento(
            "Aulas particulares", 800.0, date(2026, 11, 20), self.renda, Lancamento.CREDITO
        )
        self.mercado_2 = Lancamento(
            "Mercado", 250.0, date(2026, 11, 22), self.alimentacao, Lancamento.DEBITO
        )
        self.cinema = Lancamento(
            "Cinema e jantar", 250.0, date(2026, 11, 28), self.lazer, Lancamento.DEBITO
        )

        # já é dezembro: está no 2º fechamento, mas não pode entrar no extrato de novembro
        self.bolsa_dezembro = Lancamento(
            "Bolsa de pesquisa", 1200.0, date(2026, 12, 1), self.renda, Lancamento.CREDITO
        )

    def _montar_fechamentos(self) -> tuple[Fechamento, Fechamento]:
        primeira = Fechamento([self.bolsa, self.aluguel, self.mercado_1])
        segunda = Fechamento()
        segunda.adicionar(self.aulas)
        segunda.adicionar(self.mercado_2)
        segunda.adicionar(self.cinema)
        segunda.adicionar(self.bolsa_dezembro)
        return primeira, segunda

    def test_fluxo_completo_do_mes(self) -> None:
        primeira, segunda = self._montar_fechamentos()

        # totais de cada fechamento
        assert primeira.quantidade() == 3
        assert primeira.total_creditos() == 1200.0
        assert primeira.total_debitos() == 1500.0
        assert primeira.saldo() == -300.0

        assert segunda.quantidade() == 4
        assert segunda.total_creditos() == 2000.0
        assert segunda.total_debitos() == 500.0
        assert segunda.saldo() == 1500.0

        # fecha e garante que não dá mais para alterar
        primeira.fechar()
        segunda.fechar()
        assert primeira.fechado and segunda.fechado
        with pytest.raises(ValueError, match="fechado"):
            primeira.adicionar(self.cinema)
        with pytest.raises(ValueError, match="fechado"):
            segunda.remover(self.bolsa_dezembro)

        # a conciliação do fechamento só olha transferências; aqui não há nenhuma,
        # então cada quinzena fica conciliada mesmo com débitos ≠ créditos
        assert Conciliacao.de_fechamento(primeira).esta_conciliada() is True
        assert Conciliacao.de_fechamento(segunda).esta_conciliada() is True

        # ...mas o mês de novembro, sem o lançamento de dezembro, fecha certinho
        extrato = Extrato(11, 2026, [primeira, segunda])
        assert extrato.resumo() == {
            "periodo": "11/2026",
            "total_lancamentos": 6,
            "total_debitos": 2000.0,
            "total_creditos": 2000.0,
            "saldo_final": 0.0,
            "conciliacao_pendente": False,
        }
        assert self.bolsa_dezembro not in extrato.lancamentos
        extrato.conciliacao().validar()  # não lança erro

        # o extrato de dezembro só enxerga a bolsa de dezembro
        dezembro = Extrato(12, 2026, [primeira, segunda])
        assert dezembro.resumo() == {
            "periodo": "12/2026",
            "total_lancamentos": 1,
            "total_debitos": 0.0,
            "total_creditos": 1200.0,
            "saldo_final": 1200.0,
            "conciliacao_pendente": True,
        }

    def test_mes_com_conciliacao_pendente(self) -> None:
        primeira, segunda = self._montar_fechamentos()
        farmacia = Lancamento(
            "Farmácia", 75.5, date(2026, 11, 25), self.alimentacao, Lancamento.DEBITO
        )
        segunda.adicionar(farmacia)
        primeira.fechar()
        segunda.fechar()

        extrato = Extrato(11, 2026, [primeira, segunda])
        assert extrato.resumo() == {
            "periodo": "11/2026",
            "total_lancamentos": 7,
            "total_debitos": 2075.5,
            "total_creditos": 2000.0,
            "saldo_final": -75.5,
            "conciliacao_pendente": True,
        }
        mensagem = (
            "Conciliação falhou: débitos R$ 2075.50 ≠ créditos R$ 2000.00 "
            "(diferença R$ 75.50)"
        )
        with pytest.raises(ValueError, match=re.escape(mensagem)):
            extrato.conciliacao().validar()

    def test_conta_e_atualizada_no_fechamento(self) -> None:
        primeira, segunda = self._montar_fechamentos()

        # antes de fechar, a conta não muda; o efeito do período é só uma previsão
        assert self.conta.saldo == 500.0
        assert primeira.saldo_por_conta() == {self.conta: -300.0}
        assert segunda.saldo_por_conta() == {}  # lançamentos da 2ª quinzena não têm conta

        primeira.fechar()
        assert self.conta.saldo == 200.0  # 500 + 1200 - 1100 - 400
        assert self.conta.saldo == 500.0 + primeira.saldo()

        segunda.fechar()
        assert self.conta.saldo == 200.0  # sem conta nos lançamentos, nada muda
