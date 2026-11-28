# Guia para a equipe apresentar — DiagHarley

Documento para **colegas de turma** entenderem o código e ensaiar a apresentação (8–12 min). Linguagem direta. Detalhe técnico fino fica em [`documentacao-codigo.md`](documentacao-codigo.md) e na [`especificacao.md`](especificacao.md).

---

## 1. Em uma frase

O piloto descreve o problema da Harley em português. O **React** só mostra a conversa. O **Python** entende a frase e fala com o Prolog. O **Prolog** (`harley.pl`) é o cérebro: ranqueia defeitos, explica e sugere o que verificar.

> Frase só indica sinais. **Conclusão vem das regras.**

---

## 2. As três caixas (slide de arquitetura)

```
┌─────────────┐     JSON      ┌──────────────────┐     query      ┌────────────┐
│   React     │ ───────────► │  Python (FastAPI) │ ────────────► │  Prolog    │
│  conversa   │ ◄─────────── │  NLU + sessão     │ ◄──────────── │  harley.pl │
│  + painel   │   resposta   │  MotorProlog      │  hipóteses    │ diagnosticar│
└─────────────┘              └──────────────────┘               └────────────┘
     cliente                      interface                         cérebro
```

| Camada | O que dizer na apresentação | Arquivo para abrir |
| --- | --- | --- |
| React | “O usuário digita; a tela mostra chat, sinais e diagnóstico. Não calcula defeito.” | `frontend/src/App.tsx` |
| Python | “Traduz português → sinais, guarda a sessão, chama o Prolog, monta a resposta.” | `backend/app/main.py` |
| Prolog | “Aqui estão os defeitos, pesos e o predicado que decide confiança e pergunta.” | `backend/app/prolog/harley.pl` |

---

## 3. O que acontece quando o usuário envia uma frase

Exemplo: *“A Harley não liga, faz um clique rápido e o farol está fraco.”*

| Passo | Onde | O que ocorre |
| --- | --- | --- |
| 1 | React (`api.ts`) | `POST /sessoes/{id}/mensagens` com `{ "texto": "..." }` |
| 2 | NLU (`lexico` + `extrator`) | Reconhece: `nao_liga`, `clique_rapido`, `luzes_fracas` (presentes) |
| 3 | Sessão (`sessao.py`) | Acumula esses sinais na conversa |
| 4 | Motor (`motor.py`) | Chama `diagnosticar([nao_liga, clique_rapido, luzes_fracas], [], H, P)` |
| 5 | Prolog (`harley.pl`) | Soma pesos → **Bateria descarregada** fecha (confiança alta) |
| 6 | API (`main.py`) | Estado `diagnosticado` + mensagem + verificações |
| 7 | React | Balão no chat + painel “Diagnóstico” com o que medir |

No terminal do servidor aparecem **4 linhas** (print da disciplina):

```
frase = ...
sinais = presentes:[...] ausentes:[...]
prolog = diagnosticar(...)
resposta = estado:diagnosticado melhor:bateria_descarregada pergunta:nenhuma
```

**Com Docker**, abra outro terminal na raiz e rode:

```bash
docker compose logs -f backend
```

(Sem Docker, as linhas saem no terminal do `uvicorn`.) Detalhes: [`infraestrutura-docker.md`](infraestrutura-docker.md).

Mostrem o terminal **e** a tela juntos: prova de que o Python só transporta o que o Prolog devolveu.

---

## 4. Glossário rápido (usar os mesmos termos)

| Termo | Significado |
| --- | --- |
| **Sinal** | O que o piloto observa (`nao_liga`, `clique_rapido`…) |
| **Defeito** | Hipótese de diagnóstico (`bateria_descarregada`…) |
| **Confiança** | Pesos dos sinais presentes ÷ total de pesos daquele defeito |
| **Fechada** | Obrigatórios ok e confiança ≥ 0,60 → diagnóstico |
| **Parcial** | Ainda compatível, sem fechar |
| **Pergunta** | Próximo sinal que o Prolog pede para desempatar (máx. 3 na sessão) |

---

## 5. Arquivos que cada um precisa conhecer

### 5.1 Cérebro — `harley.pl` (~10 min de leitura)

Abrir e apontar na tela compartilhada:

1. `sinal(...)` — perguntas em português  
2. `defeito(...)` — os ~30 diagnósticos  
3. `indica(Defeito, Sinal, Peso)` — quanto cada sinal pesa (1–3)  
4. `obrigatorio` / `exclui` — o que precisa existir / o que mata a hipótese  
5. `verificacao(...)` — o que o piloto deve checar depois  
6. `diagnosticar/4` — predicado único que o Python chama  

**Exemplo bom para o slide:** bateria

- `indica(bateria_descarregada, nao_liga, 3).`
- `indica(bateria_descarregada, clique_rapido, 3).`
- `indica(bateria_descarregada, luzes_fracas, 2).`
- `obrigatorio(bateria_descarregada, nao_liga).`
- `exclui(bateria_descarregada, motor_gira_nao_pega).` ← se o motor gira, não é bateria “morta” no mesmo sentido

**Fala sugerida:**  
“Se a moto não liga, clica rápido e o farol está fraco, a soma dos pesos fecha bateria. Se o motor de partida gira, essa hipótese é excluída.”

### 5.2 Ponte — `motor.py`

Uma classe `MotorProlog`: carrega `harley.pl`, expõe `diagnosticar` e `saude`.  
Modo normal: **pyswip**. Se falhar, tenta `swipl` por linha de comando.  
**Fala:** “O Python não inventa o ranking; só pergunta ao Prolog e traduz a lista.”

### 5.3 Linguagem natural — `lexico.py` + `extrator.py`

- **Léxico:** frase comum → id do sinal (“não liga” → `nao_liga`).  
- **Extrator:** normaliza texto, ignora “a Harley”, trata negação (“não acendeu a luz do óleo”), prefere expressão mais longa.  

**Fala:** “Sem o léxico o Prolog não entende português. Sem o Prolog o léxico não diagnostica.”

### 5.4 API — `main.py` + `sessao.py`

- Sessão em memória: sinais acumulados + no máximo 3 perguntas.  
- Decisão de estado (`coletando` / `perguntando` / `diagnosticado` / `inconclusivo`) no Python, **depois** do resultado do Prolog.  
- Rotas: `/saude`, criar sessão, mandar mensagem, remover sinal.

### 5.5 Cliente — pasta `frontend/src`

| Arquivo | Em uma linha |
| --- | --- |
| `App.tsx` | Cria sessão, envia texto/Sim/Não, evita misturar respostas ao clicar “Nova sessão” |
| `api.ts` | `fetch` para a API |
| `Conversa.tsx` | Chat + Sim/Não |
| `EstadoVazio.tsx` | Eixos (partida, freios, elétrica…) com sugestões |
| `Painel.tsx` | Sinais + hipóteses ou diagnóstico fechado |

**Fala:** “A UI é só cliente. Se a API cair, a tela desabilita o envio.”

---

## 6. Roteiro ao vivo (ensaiar antes)

Subir (Docker ou local):

```bash
# recomendado
docker compose up --build
# UI http://localhost:8080
```

Ou local: API `:8000` + `npm run dev` `:5173` — ver [`roteiro-integracao.md`](roteiro-integracao.md).

Usem **Nova sessão** entre os casos.

| # | O que fazer | O que destacar na fala |
| --- | --- | --- |
| **Caso 1** | Eixo **Partida e carga** → 1ª sugestão → Enviar | Fecha **Bateria descarregada** sem menu de sintomas; mostrar verificações |
| **Caso 2** | “A moto não liga.” → responder **Sim** à pergunta | Pergunta veio do Prolog; ranking muda com Sim/Não |
| **Caso 3** | Eixo **Óleo e motor** → luz do óleo + batida **ou** tic-tic sem luz do óleo | Gravidade alta (parar a moto) **ou** tensionador do comando |

Opcional (30 s): digitar algo sem sentido → “Não reconheci sinais” (NLU sem chamar Prolog).

---

## 7. Divisão sugerida na apresentação (PPT)

| Minuto | Quem | Conteúdo |
| --- | --- | --- |
| 0–1 | Todos / 1 pessoa | Problema: diagnóstico Harley por linguagem natural |
| 1–3 | Integrante A | Arquitetura (3 caixas) + “quem conclui é o Prolog” |
| 3–5 | Integrante B | Abrir `harley.pl`: um defeito com `indica` / `exclui` |
| 5–8 | Integrante C | Demo ao vivo casos 1 e 2 (+ print do terminal) |
| 8–10 | Integrante D | Caso 3 ou NLU/negação; limitações (léxico, sessão em memória) |
| 10–12 | Qualquer | Conclusão: o que funciona, o que melhorariam |

Ajustem nomes A–D aos integrantes reais.

---

## 8. Perguntas que o professor pode fazer

| Pergunta | Resposta curta |
| --- | --- |
| O React decide o diagnóstico? | Não. Só exibe o JSON da API. |
| Onde está a confiança? | Em `harley.pl` (`confianca/3`), pesos `indica/3`. |
| Por que Python? | Interface: NL, sessão, HTTP; disciplina pede Prolog + Python. |
| E se o Prolog cair? | `/saude` → `prolog: erro`; UI não envia. |
| Quantos defeitos? | 30, em eixos (partida, freios, transmissão, elétrica, combustível, óleo). |
| Aprende sozinho? | Não. Regras escritas na base. |
| Por que “Nova sessão”? | Sinais ficam na memória da conversa; limpa o estado. |

---

## 9. Checklist 15 minutos antes

- [ ] Docker Desktop ligado **ou** venv + Node ok  
- [ ] `http://localhost:8080` (ou `:5173`) abre e `/saude` mostra `prolog: ok`  
- [ ] Terminal com `docker compose logs -f backend` (ou uvicorn) visível para os 4 logs  
- [ ] Alguém ensaiou caso 1 e caso 2 sem travar  
- [ ] Arquivo `harley.pl` aberto na seção da bateria (ou tensionador)  
- [ ] Plano B: prints salvos se a rede/demo falhar  

---

## 10. Onde aprofundar depois deste guia

| Documento | Use quando… |
| --- | --- |
| [documentacao-codigo.md](documentacao-codigo.md) | Precisar de mapa completo de funções e rotas |
| [especificacao.md](especificacao.md) | Montar o PDF (arquitetura, JSON, critérios) |
| [roteiro-integracao.md](roteiro-integracao.md) | Repetir os 3 casos de teste |
| [infraestrutura-docker.md](infraestrutura-docker.md) | Subir tudo com `docker compose` |

---

## 11. Mensagens-chave (decorar)

1. **Prolog = cérebro; Python = interface; React = apresentação.**  
2. **A frase vira sinais; as regras viram diagnóstico.**  
3. **Pergunta Sim/Não também nasce do Prolog**, não de um if solto no React.  
4. **Gravidade alta** (óleo, freio mole…) → aviso para parar a moto.  
5. Sistema especialista clássico: **conhecimento explícito em regras**, sem aprendizado automático.
