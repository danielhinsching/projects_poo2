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

    def test_snapshot_mostra_pendencia(self) -> None:
        self.estado.acao("lancamento", lancamento(valor="100"))
        s = self.estado.snapshot()
        assert s["conciliada"] is False
        assert s["diferenca"] == 100.0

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
