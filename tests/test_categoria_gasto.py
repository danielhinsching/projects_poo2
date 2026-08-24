from financas.categoria_gasto import CategoriaGasto


class TestCategoriaGasto:

    def test_cria_categoria_com_nome(self) -> None:
        cat = CategoriaGasto("Necessidades")
        assert cat.nome == "Necessidades"
