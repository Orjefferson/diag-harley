# Infraestrutura Docker — DiagHarley

Dois containers. O Prolog **não** tem serviço próprio: roda dentro do backend (pyswip + SWI-Prolog).

```mermaid
flowchart LR
  Browser[Browser]
  FE[frontend nginx :8080]
  BE[backend FastAPI+Prolog :8000]
  Browser --> FE
  FE -->|proxy /saude /sessoes| BE
  Browser -->|opcional direto| BE
```

## Subir

Na raiz do projeto:

```bash
docker compose up --build
```

- UI: http://localhost:8080  
- API: http://localhost:8000/saude  

Parar: `Ctrl+C` ou `docker compose down`.

## Logs (prints do servidor)

Com o Compose no ar, os logs **não** aparecem sozinhos no browser. Em **outro terminal**, na raiz do projeto:

```bash
docker compose logs -f backend
```

Aí saem as quatro linhas de cada mensagem (`frase`, `sinais`, `prolog`, `resposta`) — as mesmas do Uvicorn local. Use esse terminal + a tela em `:8080` nos prints da disciplina e na demo.

Outros comandos úteis:

```bash
docker compose logs -f              # backend + frontend
docker compose logs -f frontend     # só nginx
docker compose logs --tail=50 backend   # últimas 50 linhas, sem acompanhar
```

`-f` acompanha em tempo real (`Ctrl+C` só para de seguir o log; os containers continuam rodando).

## Serviços

| Serviço | Imagem | Porta no host | Papel |
| --- | --- | --- | --- |
| `backend` | Python 3.11 + SWI-Prolog + FastAPI | 8000 | Interface + cérebro |
| `frontend` | Node build → nginx | 8080 | Cliente React; nginx faz proxy da API |

`VITE_API_URL` no build do frontend fica **vazio**: o browser chama `/saude` e `/sessoes` no mesmo host; o nginx encaminha ao `backend`.

## Observações

- Sessão continua em memória: reiniciar o container zera as conversas.
- Desenvolvimento local (sem Docker) continua válido: `uvicorn` + `npm run dev` (API em :8000, UI em :5173). Sem Docker, os logs saem no próprio terminal do `uvicorn`.
