class CategoriaGasto:

    def __init__(self, nome: str) -> None:
        self.nome = nome


if __name__ == "__main__":
    necessidades = CategoriaGasto("Necessidades")
    print(f"Categoria: {necessidades.nome}")
