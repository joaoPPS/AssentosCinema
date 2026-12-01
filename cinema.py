from contextlib import redirect_stdout
from http.server import BaseHTTPRequestHandler, HTTPServer
import io
import json

from cinema_principal import SistemaCinema

cinema = SistemaCinema("Duna: Parte Dois - IMAX", num_fileiras=5, num_colunas=8)

for cliente_inicial in ("Mariana Alves", "Lucas Ferreira", "Rafael Gomes"):
    cinema.entrar_na_fila(cliente_inicial)


def serializar_estado() -> dict:
    nos_fila = []
    atual_fila = cinema.fila_clientes.inicio
    while atual_fila is not None:
        nos_fila.append(atual_fila.dado)
        atual_fila = atual_fila.proximo

    buckets_ativos = []
    for idx in range(cinema.assentos_ocupados.capacidade):
        atual_hash = cinema.assentos_ocupados.buckets[idx]
        if atual_hash is not None:
            cadeia = []
            while atual_hash is not None:
                cadeia.append({
                    "chave": atual_hash.chave,
                    "ticket_id": atual_hash.valor.ticket_id,
                    "cliente": atual_hash.valor.cliente,
                    "assento": atual_hash.valor.assento,
                })
                atual_hash = atual_hash.proximo
            buckets_ativos.append({"bucket": idx, "cadeia": cadeia})

    return {
        "nome_filme": cinema.nome_filme,
        "num_fileiras": cinema.num_fileiras,
        "num_colunas": cinema.num_colunas,
        "total_assentos": cinema.total_assentos,
        "fila": {
            "inicio": cinema.fila_clientes.inicio.dado if cinema.fila_clientes.inicio else None,
            "fim": cinema.fila_clientes.fim.dado if cinema.fila_clientes.fim else None,
            "tamanho": cinema.fila_clientes.tamanho,
            "nos": nos_fila,
        },
        "hash": {
            "capacidade": cinema.assentos_ocupados.capacidade,
            "quantidade": cinema.assentos_ocupados.quantidade,
            "buckets_ativos": buckets_ativos,
        },
    }


def executar_com_stdout(funcao, *args) -> list[str]:
    buffer = io.StringIO()
    with redirect_stdout(buffer):
        funcao(*args)
    linhas = [linha for linha in buffer.getvalue().splitlines() if linha.strip()]
    return linhas


class BilheteriaHTTPHandler(BaseHTTPRequestHandler):
    def _responder_json(self, payload: dict, status: int = 200):
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(json.dumps(payload, ensure_ascii=False).encode("utf-8"))

    def do_GET(self):
        if self.path == "/" or self.path == "/index.html":
            with open("index.html", "rb") as arquivo:
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.end_headers()
                self.wfile.write(arquivo.read())
        elif self.path == "/api/estado":
            self._responder_json({"estado": serializar_estado(), "logs": []})
        else:
            self.send_error(404)

    def do_POST(self):
        tamanho = int(self.headers.get("Content-Length", 0))
        corpo = json.loads(self.rfile.read(tamanho).decode("utf-8")) if tamanho > 0 else {}
        logs = []

        if self.path == "/api/fila":
            nome = corpo.get("nome", "")
            if len(nome) > 0:
                logs = executar_com_stdout(cinema.entrar_na_fila, nome)
        elif self.path == "/api/atender":
            assentos = corpo.get("assentos", "")
            logs = executar_com_stdout(cinema.atender_proximo_cliente, assentos)
        elif self.path == "/api/consultar":
            assento = corpo.get("assento", "")
            logs = executar_com_stdout(cinema.consultar_assento, assento)
        elif self.path == "/api/cancelar":
            assento = corpo.get("assento", "")
            logs = executar_com_stdout(cinema.cancelar_reserva, assento)

        self._responder_json({"estado": serializar_estado(), "logs": logs})


if __name__ == "__main__":
    porta = 8000
    print(f"Servidor Bilheteria Express rodando em http://localhost:{porta}")
    HTTPServer(("localhost", porta), BilheteriaHTTPHandler).serve_forever()