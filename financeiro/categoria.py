class Categoria:

    def __init__(self, nome: str) -> None:
        self.nome = nome

    @property
    def nome(self) -> str:
        return self._nome

    @nome.setter
    def nome(self, valor: str) -> None:
        if not isinstance(valor, str) or not valor.strip():
            raise ValueError("Nome da categoria não pode ser vazio")
        self._nome = valor.strip()

    def __repr__(self) -> str:
        return f"Categoria({self._nome!r})"
