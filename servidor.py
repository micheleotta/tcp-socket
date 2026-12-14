from socket import *
import os
import hashlib
import threading
from pathlib import Path

ip = "127.0.0.1"
porta = 11000

BUFFER_SIZE = 4096
CLIENTES = []
ROOT_DIR = Path("arquivos").resolve()


def checksum(data):
    return hashlib.sha256(data).hexdigest()


def calcular_sha256(arquivo):
    sha = hashlib.sha256()

    with open(arquivo, "rb") as f:
        while True:
            chunk = f.read(BUFFER_SIZE)

            if not chunk:
                break
            sha.update(chunk)
    return sha.hexdigest()


def verificar_arq(user_input):
    try:
        requested_path = (ROOT_DIR / user_input).resolve()

        if not str(requested_path).startswith(str(ROOT_DIR)):
            return None
        return requested_path
    except:
        return None


def separar_arq(arquivo):
    with open(arquivo, "rb") as f:
        while True:
            chunk = f.read(BUFFER_SIZE)
            if not chunk:
                break
            yield chunk


def conexao_cliente(clientSocket, addr):

    cid = f"{addr[0]}:{addr[1]}"
    CLIENTES.append({
        "socket": clientSocket,
        "addr": addr
    })
    print(f"[{cid}] -> NOVA CONEXÃO")

    while True:
        try:
            data = clientSocket.recv(BUFFER_SIZE).decode().strip()

            if not data:
                break

            if data.startswith("GET /"):
                caminho = data.split(" ", 1)[1].lstrip("/")
                arquivo = verificar_arq(caminho)
                if not arquivo:
                    clientSocket.sendall(b"ERRO_DIR\n")
                    continue

                if not arquivo.exists():
                    clientSocket.sendall(b"ERRO_ARQ\n")
                    continue

                tamanho = arquivo.stat().st_size
                sha = calcular_sha256(arquivo)
                print(f"[{cid}] Enviando {arquivo.name}")
                cabecalho = (f"META|{arquivo.name}|{tamanho}|{sha}\n")
                clientSocket.sendall(cabecalho.encode())
                
                segmentos = list(separar_arq(arquivo))
                for seq, chunk in enumerate(segmentos):
                    chk = checksum(chunk)
                    header = f"FILE|{seq}|{chk}|{len(chunk)}\n".encode()
                    clientSocket.sendall(header)
                    clientSocket.sendall(chunk)
                    print(f"[{cid}] Enviado {seq}")
                clientSocket.sendall(b"FIM\n")
                print(f"[{cid}] Arquivo enviado!")

            elif data.startswith("CHAT|"):
                mensagem = data.split("|", 1)[1]
                print(f"[{cid}] CHAT: {mensagem}")

            elif data == "SAIR":
                break

        except Exception as e:
            print(f"[{cid}] ERRO {e}")
            break

    CLIENTES[:] = [
        c for c in CLIENTES
        if c["socket"] != clientSocket
    ]
    clientSocket.close()
    print(f"[{cid}] -> CONEXÃO ENCERRADA")


def clientes():
    while True:
        clientSocket, addr = serverSocket.accept()
        clientThread = threading.Thread(target=conexao_cliente, args=(clientSocket, addr))
        clientThread.start()

def broadcast():
    while True:
        mensagem = input()
        if mensagem:
            if mensagem == "SAIR":
                print("\nEncerrando servidor...")
                for cliente in CLIENTES:
                    try:
                        cliente["socket"].close()
                    except:
                        pass
                serverSocket.close()
                os._exit(0)
            else:
                for cliente in CLIENTES:
                    try:
                        clientSocket = cliente["socket"]
                        clientSocket.sendall(f"CHAT|{mensagem}\n".encode())
                    except:
                        pass

serverSocket = socket(AF_INET, SOCK_STREAM)
serverSocket.bind((ip, porta))
serverSocket.listen(5)
print(f"Servidor TCP @{ip}:{porta} aguardando conexões...")
print('Digite mensagens para broadcast: ')

threading.Thread(target=broadcast, daemon=True).start()
clientes()