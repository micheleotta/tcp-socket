# tcp-socket

Servidor Web (HTTP) simplificado sobre TCP, interpretando requisições HTTP de transferência de arquivos enviadas pelo navegador e respondendo com o cabeçalho HTTP correto seguido pelo conteúdo do arquivo, tratando múltiplas conexões simultâneas, recursos binários e situações de erro

## Servidor HTTP (`servidor.py`)
* **Inicialização**: O servidor deve ser executado primeiro, aguardando conexões na porta `11000`
* **Gerenciamento de Conexões:**
    - Aceita conexões e, para cada cliente (`accept`), cria uma **thread dedicada**
    - A thread lê os dados enviados pelo Browser e realiza o **parsing da requisição HTTP**
* **Manipulação de arquivos:**
    - O servidor valida se o arquivo solicitado pelo cliente existe no diretório específico (`/arquivos`) antes de iniciar a transferência, enviando um erro padronizado caso contrário
    - Proteção contra ataques de **Path Injection / Traversal**
* **Resposta:** O servidor responde com o cabeçalho HTTP correto seguido pelo conteúdo do arquivo

## Cliente (*Browser*)
* **Cliente:** o navegador
* **Teste:** digitar a URL `http://[IP_do_Servidor]:[Porta]/arquivo.html`
* **Resposta esperada:** o servidor deve responder com o cabeçalho HTTP correto seguido pelo conteúdo do arquivo, renderizado pelo navegador

## Como rodar:
* `python servidor.py`
* acessar no navegador: `http://localhost:11000/arquivo`
