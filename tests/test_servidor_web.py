import pytest
from interface.servidor_web import Estado


def lancamento(descricao: str = "Aluguel", valor: str = "100", tipo: str = "debito",
               categoria: str = "Moradia", data: str = "2026-11-05") -> dict:
    return {"descricao": descricao, "valor": valor, "data": data,
            "categoria": categoria, "tipo": tipo}


class TestEstado:

    def setup_method(self) -> None:
        self.estado = Estado()
        self.estado.acao("categoria", {"nome": "Moradia"})

    # --- categorias ---

    def test_cria_categoria(self) -> None:
        assert self.estado.snapshot()["categorias"] == ["Moradia"]

    def test_categoria_duplicada(self) -> None:
        with pytest.raises(ValueError, match="já existe"):
            self.estado.acao("categoria", {"nome": "Moradia"})

    def test_categoria_vazia(self) -> None:
        with pytest.raises(ValueError):
            self.estado.acao("categoria", {"nome": "   "})

    def test_remove_categoria_sem_uso(self) -> None:
        self.estado.acao("remover_categoria", {"nome": "Moradia"})
        assert self.estado.snapshot()["categorias"] == []

    def test_nao_remove_categoria_em_uso(self) -> None:
        self.estado.acao("lancamento", lancamento())
        with pytest.raises(ValueError, match="possui lançamentos"):
            self.estado.acao("remover_categoria", {"nome": "Moradia"})

    def test_remove_categoria_inexistente(self) -> None:
        with pytest.raises(ValueError, match="não encontrada"):
            self.estado.acao("remover_categoria", {"nome": "Nada"})

    # --- lançamentos ---

    def test_registra_lancamento_e_totais(self) -> None:
        self.estado.acao("lancamento", lancamento(valor="300", tipo="credito"))
        self.estado.acao("lancamento", lancamento(valor="100"))
        s = self.estado.snapshot()
        assert (s["total_creditos"], s["total_debitos"], s["saldo"]) == (300.0, 100.0, 200.0)
        assert len(s["lancamentos"]) == 2

    @pytest.mark.parametrize("valor", ["0", "-5", "abc", "", "nan", "inf"])
    def test_valor_invalido(self, valor: str) -> None:
        with pytest.raises(ValueError):
            self.estado.acao("lancamento", lancamento(valor=valor))
        assert self.estado.snapshot()["lancamentos"] == []

    def test_data_invalida(self) -> None:
        with pytest.raises(ValueError, match="inválidos"):
            self.estado.acao("lancamento", lancamento(data="31/02/2026"))

    def test_categoria_inexistente_no_lancamento(self) -> None:
        with pytest.raises(ValueError, match="não encontrada"):
            self.estado.acao("lancamento", lancamento(categoria="Nada"))

    def test_remove_lancamento(self) -> None:
        self.estado.acao("lancamento", lancamento())
        self.estado.acao("remover", {"indice": 0})
        assert self.estado.snapshot()["lancamentos"] == []

    def test_remove_lancamento_inexistente(self) -> None:
        with pytest.raises(ValueError, match="não encontrado"):
            self.estado.acao("remover", {"indice": 3})

    # --- conciliação e fechamento ---

    def test_despesa_comum_nao_gera_pendencia_de_conciliacao(self) -> None:
        # a conciliação do fechamento só considera transferências
        self.estado.acao("lancamento", lancamento(valor="100"))
        s = self.estado.snapshot()
        assert s["conciliada"] is True
        assert s["diferenca"] == 0.0

    def test_fecha_periodo_mesmo_nao_conciliado(self) -> None:
        self.estado.acao("lancamento", lancamento(valor="100"))
        self.estado.acao("fechar", {})
        s = self.estado.snapshot()
        assert s["fechamentos"] == 1
        assert s["lancamentos"] == []

    def test_extrato_mostra_pendencia_de_periodo_fechado(self) -> None:
        self.estado.acao("lancamento", lancamento(valor="100"))
        self.estado.acao("fechar", {})
        resumo = self.estado.acao("extrato", {"mes": 11, "ano": 2026})["extrato"]
        assert resumo["total_lancamentos"] == 1
        assert resumo["total_debitos"] == 100.0
        assert resumo["conciliacao_pendente"] is True

    def test_extrato_de_mes_sem_lancamentos(self) -> None:
        resumo = self.estado.acao("extrato", {"mes": 1, "ano": 2020})["extrato"]
        assert resumo["total_lancamentos"] == 0
        assert resumo["conciliacao_pendente"] is False

    def test_extrato_mes_invalido(self) -> None:
        with pytest.raises(ValueError, match="Mês inválido"):
            self.estado.acao("extrato", {"mes": 13, "ano": 2026})

    def test_extrato_mes_nao_numerico(self) -> None:
        with pytest.raises(ValueError, match="inválidos"):
            self.estado.acao("extrato", {"mes": "x", "ano": 2026})

    def test_acao_desconhecida(self) -> None:
        with pytest.raises(ValueError, match="desconhecida"):
            self.estado.acao("explodir", {})


class TestContas:

    def setup_method(self) -> None:
        self.estado = Estado()
        self.estado.acao("categoria", {"nome": "Moradia"})
        self.estado.acao("conta", {"nome": "Nubank", "saldo_inicial": "100"})

    def conta(self, nome: str = "Nubank") -> dict:
        return next(c for c in self.estado.snapshot()["contas"] if c["nome"] == nome)

    def test_cria_conta_com_saldo_inicial(self) -> None:
        assert self.conta() == {"nome": "Nubank", "saldo": 100.0, "previsto": 100.0}

    def test_saldo_inicial_padrao_zero(self) -> None:
        self.estado.acao("conta", {"nome": "Carteira"})
        assert self.conta("Carteira")["saldo"] == 0.0

    def test_conta_repetida(self) -> None:
        with pytest.raises(ValueError, match="já existe"):
            self.estado.acao("conta", {"nome": "Nubank"})

    def test_conta_sem_nome(self) -> None:
        with pytest.raises(ValueError):
            self.estado.acao("conta", {"nome": " "})

    @pytest.mark.parametrize("saldo", ["abc", "nan", "inf"])
    def test_saldo_inicial_invalido(self, saldo: str) -> None:
        with pytest.raises(ValueError):
            self.estado.acao("conta", {"nome": "X", "saldo_inicial": saldo})

    def test_lancamento_com_conta(self) -> None:
        self.estado.acao("lancamento", {**lancamento(), "conta": "Nubank"})
        assert self.estado.snapshot()["lancamentos"][0]["conta"] == "Nubank"

    def test_lancamento_sem_conta(self) -> None:
        self.estado.acao("lancamento", {**lancamento(), "conta": ""})
        assert self.estado.snapshot()["lancamentos"][0]["conta"] == ""

    def test_lancamento_com_conta_inexistente(self) -> None:
        with pytest.raises(ValueError, match="Conta 'Nada' não encontrada"):
            self.estado.acao("lancamento", {**lancamento(), "conta": "Nada"})

    def test_previsto_muda_antes_de_fechar_e_saldo_so_depois(self) -> None:
        self.estado.acao("lancamento", {**lancamento(valor="30"), "conta": "Nubank"})
        self.estado.acao("lancamento", {**lancamento(valor="500", tipo="credito"), "conta": "Nubank"})
        assert (self.conta()["saldo"], self.conta()["previsto"]) == (100.0, 570.0)

        self.estado.acao("fechar", {})
        assert (self.conta()["saldo"], self.conta()["previsto"]) == (570.0, 570.0)

    def test_remover_lancamento_recalcula_previsto(self) -> None:
        self.estado.acao("lancamento", {**lancamento(valor="30"), "conta": "Nubank"})
        self.estado.acao("remover", {"indice": 0})
        assert self.conta()["previsto"] == 100.0

    def test_nao_remove_conta_em_uso_no_periodo_aberto(self) -> None:
        self.estado.acao("lancamento", {**lancamento(), "conta": "Nubank"})
        with pytest.raises(ValueError, match="possui lançamentos"):
            self.estado.acao("remover_conta", {"nome": "Nubank"})

    def test_nao_remove_conta_em_uso_em_periodo_fechado(self) -> None:
        self.estado.acao("lancamento", {**lancamento(), "conta": "Nubank"})
        self.estado.acao("fechar", {})
        with pytest.raises(ValueError, match="possui lançamentos"):
            self.estado.acao("remover_conta", {"nome": "Nubank"})

    def test_remove_conta_sem_uso(self) -> None:
        self.estado.acao("remover_conta", {"nome": "Nubank"})
        assert self.estado.snapshot()["contas"] == []

    def test_remove_conta_inexistente(self) -> None:
        with pytest.raises(ValueError, match="não encontrada"):
            self.estado.acao("remover_conta", {"nome": "Nada"})


class TestTransferencia:

    def setup_method(self) -> None:
        self.estado = Estado()
        self.estado.acao("conta", {"nome": "Corrente", "saldo_inicial": "1000"})
        self.estado.acao("conta", {"nome": "Poupança", "saldo_inicial": "200"})

    def transferir(self, **extra: str) -> dict:
        dados = {"origem": "Corrente", "destino": "Poupança", "valor": "300", "data": "2026-11-10"}
        return self.estado.acao("transferencia", {**dados, **extra})

    def conta(self, nome: str) -> dict:
        return next(c for c in self.estado.snapshot()["contas"] if c["nome"] == nome)

    def test_cria_o_par_marcado_como_transferencia(self) -> None:
        self.transferir()
        lancs = self.estado.snapshot()["lancamentos"]
        assert [(l["tipo"], l["conta"], l["transferencia"]) for l in lancs] == [
            ("debito", "Corrente", True),
            ("credito", "Poupança", True),
        ]
        assert all(l["valor"] == 300.0 for l in lancs)

    def test_previsto_muda_e_saldo_so_depois_de_fechar(self) -> None:
        self.transferir()
        assert (self.conta("Corrente")["saldo"], self.conta("Corrente")["previsto"]) == (1000.0, 700.0)
        assert (self.conta("Poupança")["saldo"], self.conta("Poupança")["previsto"]) == (200.0, 500.0)

        self.estado.acao("fechar", {})
        assert self.conta("Corrente")["saldo"] == 700.0
        assert self.conta("Poupança")["saldo"] == 500.0

    def test_periodo_com_transferencia_fica_conciliado(self) -> None:
        self.transferir()
        s = self.estado.snapshot()
        assert s["conciliada"] is True and s["diferenca"] == 0.0

    def test_remover_um_lado_remove_os_dois(self) -> None:
        self.transferir()
        self.estado.acao("remover", {"indice": 1})
        assert self.estado.snapshot()["lancamentos"] == []
        assert self.conta("Corrente")["previsto"] == 1000.0

    def test_mesma_conta_na_origem_e_no_destino(self) -> None:
        with pytest.raises(ValueError, match="contas diferentes"):
            self.transferir(destino="Corrente")
        assert self.estado.snapshot()["lancamentos"] == []

    def test_conta_inexistente(self) -> None:
        with pytest.raises(ValueError, match="não encontrada"):
            self.transferir(origem="Nada")

    @pytest.mark.parametrize("valor", ["0", "-5", "abc", "", "nan", "inf"])
    def test_valor_invalido(self, valor: str) -> None:
        with pytest.raises(ValueError):
            self.transferir(valor=valor)
        assert self.estado.snapshot()["lancamentos"] == []

    def test_data_invalida(self) -> None:
        with pytest.raises(ValueError, match="inválidos"):
            self.transferir(data="2026-13-40")

    def test_conta_com_transferencia_nao_pode_ser_apagada(self) -> None:
        self.transferir()
        with pytest.raises(ValueError, match="possui lançamentos"):
            self.estado.acao("remover_conta", {"nome": "Corrente"})

    def test_extrato_inclui_a_transferencia(self) -> None:
        self.transferir()
        self.estado.acao("fechar", {})
        resumo = self.estado.acao("extrato", {"mes": 11, "ano": 2026})["extrato"]
        assert resumo["total_lancamentos"] == 2
        assert resumo["total_debitos"] == resumo["total_creditos"] == 300.0

    def test_saldo_insuficiente_na_origem(self) -> None:
        with pytest.raises(ValueError, match="Saldo insuficiente na conta 'Poupança'"):
            self.transferir(origem="Poupança", destino="Corrente", valor="200.01")
        assert self.estado.snapshot()["lancamentos"] == []

    def test_segunda_transferencia_considera_a_primeira(self) -> None:
        self.transferir(valor="800")
        with pytest.raises(ValueError, match=r"disponível R\$ 200.00"):
            self.transferir(valor="300")
        assert len(self.estado.snapshot()["lancamentos"]) == 2
