from socket import *
import threading
from pathlib import Path
from datetime import datetime

ip = "127.0.0.1"
porta = 11000

BUFFER_SIZE = 4096
ROOT_DIR = Path("arquivos").resolve()


def obter_data_http():
    return datetime.utcnow().strftime(
        "%a, %d %b %Y %H:%M:%S GMT"
    )


def verificar_caminho(caminho):
    try:
        arquivo = (ROOT_DIR / caminho).resolve()

        if not str(arquivo).startswith(str(ROOT_DIR)):
            return None
        return arquivo
    except:
        return None


def content_type(arquivo):
    ext = arquivo.suffix.lower()
    match ext:
        case ".html":
            return "text/html; charset=utf-8"
        case ".jpg" | ".jpeg":
            return "image/jpeg"
        case ".png":
            return "image/png"
        case ".gif":
            return "image/gif"
        case ".pdf":
            return "application/pdf"
        case _:
            return "text/plain"


def enviar_resposta_erro(clientSocket, codigo, status):
    arquivo = ROOT_DIR / f"{codigo}.html"

    with open(arquivo, "rb") as f:
        conteudo = f.read()

    enviar_resposta(
        clientSocket,
        status,
        "text/html; charset=utf-8",
        conteudo
    )


def enviar_resposta(clientSocket, status, tipo, conteudo):
    header = (
        f"HTTP/1.1 {status}\r\n"
        f"Date: {obter_data_http()}\r\n"
        f"Server: ServidorSocket/1.0\r\n"
        f"Content-Type: {tipo}\r\n"
        f"Content-Length: {len(conteudo)}\r\n"
        f"Connection: keep-alive\r\n"
        f"\r\n"
    )
    
    clientSocket.sendall(header.encode())
    clientSocket.sendall(conteudo)


def conexao_cliente(clientSocket, addr):

    cid = f"{addr[0]}:{addr[1]}"
    print(f"[{cid}] -> NOVA CONEXÃO")

    while True:
        try:
            data = b""
            while b"\r\n\r\n" not in data:
                parte = clientSocket.recv(BUFFER_SIZE)
                if not parte:
                    clientSocket.close()
                    print(f"[{cid}] -> CONEXÃO ENCERRADA")
                    return
                data += parte

            if not data:
                break
            
            data = data.decode(errors="ignore")
            req = data.split("\r\n")[0]
                
            print(f"[{cid}] {req}")
            
            partes = req.split()
            if len(partes) < 3:
                break
                
            method = partes[0]
            caminho = partes[1]

            if method == "GET":
                if caminho == "/":
                    caminho = "/index.html"
                caminho = caminho.lstrip("/")
                
                arquivo = verificar_caminho(caminho)
                if not arquivo:
                    enviar_resposta_erro(clientSocket, 403, "403 Forbidden")
                    continue
                if not arquivo.exists():
                    enviar_resposta_erro(clientSocket, 404, "404 Not Found")
                    continue
                
                with open(arquivo, "rb") as f:
                    conteudo = f.read()
                    
                tipo = content_type(arquivo)
                enviar_resposta(clientSocket, "200 OK", tipo, conteudo)
                
                print(f"[{cid}] Enviado {arquivo.name}")
                
                if "connection: close" in data.lower():
                    break
            
            else:
                enviar_resposta_erro(clientSocket, 405, "405 Method Not Allowed")
                continue

        except Exception as e:
            print(f"[{cid}] ERRO {e}")
            break

    clientSocket.close()
    print(f"[{cid}] -> CONEXÃO ENCERRADA")


def clientes():
    while True:
        clientSocket, addr = serverSocket.accept()
        clientThread = threading.Thread(target=conexao_cliente, args=(clientSocket, addr))
        clientThread.start()

serverSocket = socket(AF_INET, SOCK_STREAM)
serverSocket.bind((ip, porta))
serverSocket.listen(10)
print(f"Servidor HTTP iniciado em http://{ip}:{porta}")
clientes()