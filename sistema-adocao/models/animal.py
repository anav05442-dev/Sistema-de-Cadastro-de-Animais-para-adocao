"""Modelo e validações de domínio para um animal."""


class ErroValidacao(ValueError):
    """Erro apresentado quando os dados do animal são inválidos."""


class Animal:
    ESPECIES = ("Cachorro", "Gato")
    PORTES = ("Pequeno", "Médio", "Grande")

    def __init__(
        self, nome, especie, idade, porte, descricao="", adotado=False, id=None,
        usuario_publicador_id=None, usuario_adotante_id=None, data_adocao=None,
        publicador_nome=None,
    ):
        self.id = id
        self.nome = str(nome).strip()
        self.especie = str(especie).strip()
        self.porte = str(porte).strip()
        self.descricao = str(descricao).strip()
        try:
            self.idade = int(idade)
        except (TypeError, ValueError) as erro:
            raise ErroValidacao("Informe a idade em anos como um número inteiro.") from erro
        self.adotado = bool(adotado)
        self.usuario_publicador_id = usuario_publicador_id
        self.usuario_adotante_id = usuario_adotante_id
        self.data_adocao = data_adocao
        self.publicador_nome = publicador_nome
        self.validar()

    @property
    def situacao(self):
        return "Adotado" if self.adotado else "Disponível"

    def validar(self):
        if not self.nome or len(self.nome) > 80:
            raise ErroValidacao("O nome é obrigatório e deve ter até 80 caracteres.")
        if self.especie not in self.ESPECIES:
            raise ErroValidacao("Selecione Cachorro ou Gato como espécie.")
        if not 0 <= self.idade <= 100:
            raise ErroValidacao("A idade deve estar entre 0 e 100 anos.")
        if self.porte not in self.PORTES:
            raise ErroValidacao("Selecione um porte válido.")
        if len(self.descricao) > 500:
            raise ErroValidacao("A descrição deve ter até 500 caracteres.")
