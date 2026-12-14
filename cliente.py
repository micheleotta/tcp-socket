from socket import *
import hashlib
import threading
import os

BUFFER_SIZE = 4096

ativo = True
arquivo_atual = ""
sha_servidor = ""

os.makedirs("recebidos", exist_ok=True)


def checksum(data):
    return hashlib.sha256(data).hexdigest()


def sha256_arquivo(caminho):
    sha = hashlib.sha256()

    with open(caminho, "rb") as f:
        while True:
            chunk = f.read(BUFFER_SIZE)
            if not chunk:
                break
            sha.update(chunk)
    return sha.hexdigest()


def receber_linha(sock):
    dados = b""
    while not dados.endswith(b"\n"):
        byte = sock.recv(1)
        if not byte:
            raise ConnectionError
        dados += byte
    return dados.decode().strip()


def receber_segmentos(sock):

    recebidos = {}

    while True:
        linha = receber_linha(sock)

        if linha == "FIM":
            break
        if not linha.startswith("FILE|"):
            continue

        partes = linha.split("|")

        seq = int(partes[1])
        recv_checksum = partes[2]
        tamanho = int(partes[3])

        chunk = b""

        while len(chunk) < tamanho:

            dados = sock.recv(tamanho - len(chunk))

            if not dados:
                raise ConnectionError

            chunk += dados

        if checksum(chunk) != recv_checksum:
            print(f"Segmento {seq} corrompido")
            continue

        recebidos[seq] = chunk
        print(f"Recebido segmento {seq}")

    return recebidos


def montar_arquivo(nome, recebidos):

    destino = (f"recebidos/{nome}")

    with open(destino, "wb") as f:
        for seq in sorted(recebidos.keys()):
            f.write(recebidos[seq])
    return destino


def receber_mensagens(sock):
    global ativo
    global arquivo_atual
    global sha_servidor

    while ativo:
        try:
            msg = receber_linha(sock)

            if msg == "ERRO_DIR":
                print("\nERRO: Path Traversal bloqueado")

            elif msg == "ERRO_ARQ":
                print("\nERRO: Arquivo inexistente")

            elif msg.startswith("CHAT|"):
                chat = msg.split("|",1)[1]
                print(f"\n[BROADCAST] {chat}")

            elif msg.startswith("META|"):
                partes = msg.split("|")
                arquivo_atual = partes[1]
                tamanho = int(partes[2])
                sha_servidor = partes[3]

                print(f"\nArquivo: {arquivo_atual}")
                print(f"Tamanho: {tamanho} bytes")
                print("Recebendo...")

                recebidos = (receber_segmentos(sock))
                destino = (montar_arquivo(arquivo_atual, recebidos))
                sha_local = (sha256_arquivo(destino))

                print("\nDownload concluído")
                print(f"SHA Servidor: {sha_servidor}")
                print(f"SHA Cliente : {sha_local}")

                if (sha_local == sha_servidor):
                    print("Integridade OK")
                else:
                    print("ARQUIVO CORROMPIDO")

        except Exception as e:
            print(f"\nERRO: {e}")
            ativo = False
            break


entrada = input("Digite @IP:PORTA: ")
try:
    entrada = entrada.replace("@", "")
    ip, porta = (entrada.split(":"))
    porta = int(porta)
except:
    print("Formato inválido")
    exit()

clientSocket = socket(AF_INET, SOCK_STREAM)

try:
    clientSocket.connect((ip, porta))
except:
    print("Não foi possível conectar")
    exit()

thread_recv = threading.Thread(target=receber_mensagens, args=(clientSocket,), daemon = True)
thread_recv.start()

while ativo:

    print("\n==== MENU ==== \n1 - Arquivo \n2 - Mensagem \n3 - Sair")

    try:
        opcao = int(input("Insira o comando: "))
    except ValueError:
        print("Comando inválido")
        continue

    match opcao:
        case 1:
            arquivo = input("Arquivo: ")
            clientSocket.sendall(f"GET /{arquivo}".encode())
        
        case 2:
            msg = input("Mensagem: ")
            clientSocket.sendall(f"CHAT|{msg}".encode())
        
        case 3:
            ativo = False
            try:
                clientSocket.sendall(b"SAIR")
            except:
                pass

            clientSocket.close()
            print("Saindo...")
            exit()
        
        case _:
            print("Comando inválido")