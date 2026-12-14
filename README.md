# tcp-socket

Servidor TCP multithread, que atende múltiplos clientes simultaneamente e oferece transferência de arquivos com verificação de integridade (SHA) e um serviço de chat, orientado a conexão TCP

### Fluxo
1. Inicialização do **servidor**
2. Inicialização do(s) **cliente(s)**
3. **Cliente** envia uma requisição de arquivo ao **servidor**
4. **Servidor** verifica se o arquivo existe (em `/arquivos`) → se sim, envia chunks do arquivo
5. **Cliente** aguarda o recebimento de todos os chunks do arquivo, realizando a verificação de integridade por SHA
6. **Cliente** salva e monta o arquivo localmente (`/recebidos`)

## Servidor multithread (`servidor.py`)
* **Gerenciamento de Conexões:** Aceita conexões e, para cada cliente (`accept`), cria uma **thread dedicada**
* **Funcionalidades da Thread:**
    - Loop de recepção de comandos (Sair, Arquivo, Chat)
    - Cálculo de Hash SHA-256 em tempo real (lendo em chunks para eficiência)
    - Envio de mensagens de chat iniciadas pelo servidor (Broadcast para os clientes)
* **Manipulação de arquivos:**
    - O servidor valida se o arquivo solicitado pelo cliente existe no diretório específico (`/arquivos`) antes de iniciar a transferência, enviando um erro padronizado caso contrário
    - Proteção contra ataques de **Path Injection / Traversal**

## Cliente (`cliente.py`)
* **Interface:** Menu interativo (Sair, Arquivo, Chat)
* **Integridade:** Compara o SHA recebido do servidor com o SHA calculado localmente após o download
* **Concorrência no Cliente:** O cliente pode receber mensagens de chat mesmo enquanto aguarda uma entrada de teclado do usuário

## Como rodar:
* `python servidor.py`
* `python cliente.py`
