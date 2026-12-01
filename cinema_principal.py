
class Ingresso:
    def __init__(self, ticket_id: int, cliente: str, assento: str):
        self.ticket_id = ticket_id
        self.cliente = cliente
        self.assento = assento


class NoFila:
    def __init__(self, dado: str):
        self.dado = dado
        self.proximo: NoFila | None = None


class FilaAtendimento:
    def __init__(self):
        self.inicio: NoFila | None = None
        self.fim: NoFila | None = None
        self.tamanho: int = 0

    def esta_vazia(self) -> bool:
        return self.tamanho == 0

    def enfileirar(self, dado: str) -> None:
        novo_no = NoFila(dado)
        if self.esta_vazia():
            self.inicio = novo_no
            self.fim = novo_no
        else:
            self.fim.proximo = novo_no
            self.fim = novo_no
        self.tamanho += 1

    def desenfileirar(self) -> str | None:
        if self.esta_vazia():
            return None

        valor = self.inicio.dado
        self.inicio = self.inicio.proximo
        self.tamanho -= 1

        if self.tamanho == 0:
            self.fim = None

        return valor

    def espiar_primeiro(self) -> str | None:
        if self.esta_vazia():
            return None
        return self.inicio.dado

    def formatar_fila(self) -> str:
        if self.esta_vazia():
            return "[Vazia]"
        atual = self.inicio
        texto = ""
        while atual is not None:
            texto += atual.dado
            if atual.proximo is not None:
                texto += " -> "
            atual = atual.proximo
        return texto


class NoHash:
    def __init__(self, chave: str, valor: Ingresso):
        self.chave = chave
        self.valor = valor
        self.proximo: NoHash | None = None


class TabelaHashAssentos:
    def __init__(self, capacidade: int = 97):
        self.capacidade = capacidade
        self.buckets: list[NoHash | None] = [None] * capacidade
        self.quantidade: int = 0

    def _calcular_hash(self, chave: str) -> int:
        hash_acumulado = 0
        primo = 31
        for i in range(len(chave)):
            codigo_ascii = ord(chave[i])
            hash_acumulado = (hash_acumulado * primo + codigo_ascii) % self.capacidade
        return hash_acumulado

    def inserir(self, chave: str, valor: Ingresso) -> None:
        indice = self._calcular_hash(chave)
        atual = self.buckets[indice]

        while atual is not None:
            if atual.chave == chave:
                atual.valor = valor
                return
            atual = atual.proximo

        novo_no = NoHash(chave, valor)
        novo_no.proximo = self.buckets[indice]
        self.buckets[indice] = novo_no
        self.quantidade += 1

    def buscar(self, chave: str) -> Ingresso | None:
        indice = self._calcular_hash(chave)
        atual = self.buckets[indice]

        while atual is not None:
            if atual.chave == chave:
                return atual.valor
            atual = atual.proximo

        return None

    def contem(self, chave: str) -> bool:
        return self.buscar(chave) is not None

    def remover(self, chave: str) -> Ingresso | None:
        indice = self._calcular_hash(chave)
        atual = self.buckets[indice]
        anterior: NoHash | None = None

        while atual is not None:
            if atual.chave == chave:
                if anterior is None:
                    self.buckets[indice] = atual.proximo
                else:
                    anterior.proximo = atual.proximo
                self.quantidade -= 1
                return atual.valor
            anterior = atual
            atual = atual.proximo

        return None


class SistemaCinema:
    def __init__(self, nome_filme: str, num_fileiras: int = 5, num_colunas: int = 8):
        self.nome_filme = nome_filme
        self.num_fileiras = num_fileiras
        self.num_colunas = num_colunas
        self.total_assentos = num_fileiras * num_colunas

        self.fila_clientes = FilaAtendimento()
        self.assentos_ocupados = TabelaHashAssentos(capacidade=97)
        self._sequencial_ticket = 1000

    def _normalizar_texto(self, texto: str) -> str:
        inicio = 0
        fim = len(texto) - 1
        while inicio <= fim and texto[inicio] == " ":
            inicio += 1
        while fim >= inicio and texto[fim] == " ":
            fim -= 1

        resultado = ""
        for i in range(inicio, fim + 1):
            codigo = ord(texto[i])
            if 97 <= codigo <= 122:
                resultado += chr(codigo - 32)
            else:
                resultado += texto[i]
        return resultado

    def _assento_existe_na_sala(self, codigo: str) -> bool:
        if len(codigo) < 2:
            return False

        letra_ascii = ord(codigo[0])
        limite_fileira = 65 + self.num_fileiras - 1
        if not (65 <= letra_ascii <= limite_fileira):
            return False

        numero_coluna = 0
        for i in range(1, len(codigo)):
            digito = ord(codigo[i]) - 48
            if not (0 <= digito <= 9):
                return False
            numero_coluna = numero_coluna * 10 + digito

        return 1 <= numero_coluna <= self.num_colunas

    def entrar_na_fila(self, nome_cliente: str) -> None:
        self.fila_clientes.enfileirar(nome_cliente)
        print(f"[FILA] {nome_cliente} entrou na fila. Posição: {self.fila_clientes.tamanho}")

    def exibir_mapa(self) -> None:
        print(f"\n=== SALA: {self.nome_filme} ===")
        print("         [ T E L A ]\n")

        cabecalho = "    "
        for c in range(1, self.num_colunas + 1):
            cabecalho += f"{c:02d}  "
        print(cabecalho)

        for f in range(self.num_fileiras):
            letra = chr(65 + f)
            linha = f"{letra}  "
            for c in range(1, self.num_colunas + 1):
                codigo = f"{letra}{c}"
                if self.assentos_ocupados.contem(codigo):
                    linha += "[X] "
                else:
                    linha += "[ ] "
            print(linha)

        livres = self.total_assentos - self.assentos_ocupados.quantidade
        print(f"\nLivres: {livres} | Ocupados: {self.assentos_ocupados.quantidade}")
        print("=" * 36)

    def _separar_entradas(self, entrada_bruta: str) -> FilaAtendimento:
        fila_codigos = FilaAtendimento()
        buffer = ""
        for i in range(len(entrada_bruta)):
            caractere = entrada_bruta[i]
            if caractere == ",":
                limpo = self._normalizar_texto(buffer)
                if len(limpo) > 0:
                    fila_codigos.enfileirar(limpo)
                buffer = ""
            else:
                buffer += caractere

        limpo = self._normalizar_texto(buffer)
        if len(limpo) > 0:
            fila_codigos.enfileirar(limpo)
        return fila_codigos

    def atender_proximo_cliente(self, entrada_assentos: str) -> None:
        if self.fila_clientes.esta_vazia():
            print("[AVISO] Nenhum cliente na fila.")
            return

        cliente = self.fila_clientes.desenfileirar()
        print(f"\n[ATENDIMENTO] Atendendo: {cliente}")

        fila_desejados = self._separar_entradas(entrada_assentos)
        compras_realizadas = 0

        while not fila_desejados.esta_vazia():
            assento = fila_desejados.desenfileirar()

            if not self._assento_existe_na_sala(assento):
                print(f"  -> Erro: Assento '{assento}' não existe na sala.")
            elif self.assentos_ocupados.contem(assento):
                print(f"  -> Erro: Assento '{assento}' já está ocupado.")
            else:
                self._sequencial_ticket += 1
                ingresso = Ingresso(self._sequencial_ticket, cliente, assento)
                self.assentos_ocupados.inserir(assento, ingresso)
                compras_realizadas += 1
                print(f"  -> Confirmado: Assento {assento} | Ticket #{ingresso.ticket_id}")

        if compras_realizadas == 0:
            print(f"  -> Atendimento encerrado sem compras efetivadas para {cliente}.")

    def consultar_assento(self, assento_bruto: str) -> None:
        assento = self._normalizar_texto(assento_bruto)
        if not self._assento_existe_na_sala(assento):
            print(f"[ERRO] Assento '{assento}' inválido.")
            return

        ingresso = self.assentos_ocupados.buscar(assento)
        if ingresso is not None:
            print(f"[OCUPADO] Assento {assento} | Ticket #{ingresso.ticket_id} | Titular: {ingresso.cliente}")
        else:
            print(f"[DISPONÍVEL] Assento {assento} está livre.")

    def cancelar_reserva(self, assento_bruto: str) -> None:
        assento = self._normalizar_texto(assento_bruto)
        removido = self.assentos_ocupados.remover(assento)
        if removido is not None:
            print(f"[ESTORNO] Ticket #{removido.ticket_id} ({removido.cliente}) cancelado. Assento {assento} liberado.")
        else:
            print(f"[ERRO] Assento '{assento}' não possui reserva ativa.")


def executar_sistema():
    cinema = SistemaCinema("Duna: Parte Dois - IMAX", num_fileiras=5, num_colunas=8)

    cinema.entrar_na_fila("Rodolfo Cavalcante")
    cinema.entrar_na_fila("Anthony Cauê")
    cinema.entrar_na_fila("João Pedro")

    while True:
        print("\n--- BILHETERIA (ESTRUTURAS RAIZ) ---")
        print(f"Fila ({cinema.fila_clientes.tamanho}): {cinema.fila_clientes.formatar_fila()}")
        print("1. Exibir mapa da sala")
        print("2. Adicionar cliente na fila")
        print("3. Atender próximo da fila")
        print("4. Consultar assento")
        print("5. Cancelar reserva")
        print("0. Sair")

        opcao = input("Opção: ")

        if opcao == "1":
            cinema.exibir_mapa()
        elif opcao == "2":
            nome = input("Nome do cliente: ")
            if len(nome) > 0:
                cinema.entrar_na_fila(nome)
        elif opcao == "3":
            if cinema.fila_clientes.esta_vazia():
                print("[AVISO] A fila está vazia.")
                continue
            cinema.exibir_mapa()
            print(f"Cliente na vez: {cinema.fila_clientes.espiar_primeiro()}")
            assentos = input("Assentos desejados (ex: C4, C5): ")
            cinema.atender_proximo_cliente(assentos)
        elif opcao == "4":
            assento = input("Código do assento: ")
            cinema.consultar_assento(assento)
        elif opcao == "5":
            assento = input("Código do assento para cancelar: ")
            cinema.cancelar_reserva(assento)
        elif opcao == "0":
            break
        else:
            print("Opção inválida.")


if __name__ == "__main__":
    executar_sistema()