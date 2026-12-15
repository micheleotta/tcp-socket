## [v2.0] -- TCP + HTTP
### Adicionado
- Cliente browser HTTP.
### Alterado
- Remoção do script de cliente (`cliente.py`).
- Remoção da pasta `/recebidos` com os arquivos reconstruídos.
- Remoção da verificação de integridade com Hash SHA-256
- Remoção do Chat entre servidor e cliente

## [v1.0] -- TCP + Chat + FTP

Servidor TCP multithread, que atende múltiplos clientes simultaneamente e oferece transferência de arquivos com verificação de integridade (SHA) e um serviço de chat, orientado a conexão TCP