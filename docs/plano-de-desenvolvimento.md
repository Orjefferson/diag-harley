# Plano de desenvolvimento — DiagHarley

Disciplina: Sistemas Especialistas 2026.2  
Entrega: **7 de dezembro de 2026**, 23:59 (ZIP + PDF + PPT)  
Apresentação: **9 de dezembro de 2026**, Teams  
Equipe: 4 a 6 integrantes

Este documento é o **plano de trabalho**. **Modo desenvolvimento liberado em 25/nov/2026.** A arquitetura (React · Python/FastAPI · Prolog) e o domínio Harley-Davidson estão em `docs/especificacao.md` (produto **DiagHarley**, base `harley.pl`, ator **piloto**, 10 defeitos).

**Status atual:** Fases 0–7 ✅ (inclui Docker) · Base Prolog com 30 defeitos · Fase 8 (entrega PDF/PPT/ZIP) em seguida. Detalhe em `docs/status-desenvolvimento.md`.

---

## 1. Objetivo e premissas

**Objetivo:** entregar o **DiagHarley**, sistema especialista em que o piloto descreve, em português, sintomas de uma Harley-Davidson; o Python extrai sinais; o Prolog (`harley.pl`) ranqueia hipóteses com explicação e verificações; o React mostra a conversa e o raciocínio.

**Premissas:**

1. Spec e plano estáveis o bastante para implementar. Mudança de contrato HTTP, sinais ou defeitos exige atualizar `docs/especificacao.md` no mesmo trabalho.
2. Conclusão sempre sai do **Prolog** (`harley.pl`). Python não recalcula pesos; React não escolhe defeito.
3. Sessão **em memória**, sem banco — suficiente para demo e prints.
4. Execução principal da demo: **`docker compose up --build`** (UI :8080, API :8000). Local (venv + npm) continua válido para desenvolvimento.
5. Um domínio só (Harley-Davidson / DiagHarley). Sem login, oficina, OBD ou ML.
6. Docs (`docs/`) e pasta `entrega/` acompanham cada marco relevante (não só no fim).

---

## 2. Entregáveis e marcos

| Entregável | Conteúdo | Prazo duro |
| --- | --- | --- |
| ZIP | Código + README + spec; sem `node_modules` / `.venv` | 7/dez 23:59 |
| PDF | Capa, arquitetura, código comentado, prints, conclusões | 7/dez 23:59 |
| PPT | 8–12 min: problema, arquitetura, regra no `.pl`, 2 casos ao vivo | 9/dez |

### Marcos sugeridos (hoje ≈ 25/nov)

| Marco | Data sugerida | Resultado |
| --- | --- | --- |
| M0 — Plano + domínio fechados | **25/nov ✅** | Spec DiagHarley alinhada; modo desenvolvimento liberado |
| M1 — Cérebro Prolog | **25/nov ✅** | `harley.pl` com `diagnosticar/4` testado no `swipl` |
| M2a — Ponte + NLU | **25/nov ✅** | `MotorProlog` + léxico/extrator; smoke `scripts/testar_fase2_3.py` |
| M2b — API | **28/nov ✅** | FastAPI responde JSON; logs; `/saude`; `scripts/testar_fase4.py` |
| M3a — React | **28/nov ✅** | UI conversa + painel (`frontend/`) |
| M3b — Integração | **28/nov ✅** | Casos 1–3 OK; roteiro em `docs/roteiro-integracao.md` |
| M4 — Docs e ensaio | **5–7/dez** | README, prints, PDF, PPT; ensaio cronometrado |
| M5 — Apresentação | **8–9/dez** | Backup (vídeo/prints) se a rede falhar; um integrante envia os três arquivos |

Folga intencional em 5–6/dez para bugs de pyswip e ajuste de léxico.

---

## 3. Fases ordenadas

```mermaid
flowchart LR
    F0[0 Domínio e spec] --> F1[1 Base Prolog]
    F1 --> F2[2 MotorProlog]
    F0 --> F3[3 NLU léxico]
    F2 --> F4[4 API FastAPI]
    F3 --> F4
    F4 --> F5[5 React]
    F5 --> F6[6 Integração]
    F6 --> F7[7 Docker opcional]
    F6 --> F8[8 PDF PPT ensaio]
    F7 --> F8
```

| Fase | O quê | Depende de |
| --- | --- | --- |
| **0. Domínio / spec** | Tabela Harley da spec: sinais, perguntas, 10 defeitos (obrigatórios, exclusões, pesos, verificações); 3 casos de demo; arquivo canônico `harley.pl` | — |
| **1. Base Prolog** | `harley.pl`: fatos + regras + `diagnosticar(Presentes, Ausentes, Hipoteses, ProximaPergunta)` | Fase 0 |
| **2. MotorProlog** | pyswip (fallback `swipl` subprocesso); contrato estável com a API | Fase 1 |
| **3. NLU** | Léxico PT + extrator (expressão mais longa, negação, `nao_reconhecido`) | Fase 0 (lista de sinais) |
| **4. API** | Sessão em memória, rotas HTTP, CORS, log em 4 linhas, `GET /saude` | Fases 2 e 3 |
| **5. React** | Conversa, Sim/Não, painel de sinais/hipóteses; `VITE_API_URL` | Contrato JSON (pode mockar até a API existir) |
| **6. Integração** | Três casos ponta a ponta; CORS; responsivo | Fases 4 e 5 |
| **7. Docker (opcional)** | Dois serviços: `frontend` + `backend` (SWI-Prolog **na mesma imagem** do backend). Sem container Prolog separado. Só se sobrar tempo / facilitar a demo | Fase 6 estável |
| **8. Entrega** | README, PDF, PPT, prints de servidor e cliente, ensaio 8–12 min | Fase 6 (7 se feito) |

**Ordem de coding (quando liberar):** 0 → 1 e 3 em paralelo → 2 → 4 → 5 (paralelo ao fim de 4) → 6 → 7 opcional → 8.

---

## 4. Pacotes de trabalho e paralelismo

| Pacote | Entrega | Pode começar em paralelo com | Bloqueia |
| --- | --- | --- | --- |
| **Domínio** | Tabelas Harley + roteiro de 3 frases | — | Quase tudo |
| **Base `.pl`** | Arquivo Prolog completo | NLU (mesma lista de sinais) | Motor e API |
| **Ponte** | `MotorProlog` + teste | Depois da base mínima (1–2 defeitos) | Rotas de mensagem |
| **Linguagem** | `lexico` + `extrator` | Base Prolog | API completa |
| **API** | Rotas + sessão + log | Ponte + NLU mínimos | Integração real |
| **Cliente** | Telas React | Contrato JSON (mock) | Integração real |
| **Entrega** | README, PDF, PPT, ensaio | Assim que houver 1 caso estável | — |
| **Docker** | Compose 2 serviços | Só pós-integração | Nada crítico |

Na equipe de 4–6: domínio fecha em reunião curta; em seguida **Base ∥ NLU ∥ esqueleto React**; depois **Ponte + API**; por fim **cola + docs**.

---

## 5. Critérios de pronto por fase

| Fase | Pronto quando |
| --- | --- |
| 0 | Equipe concorda com os 10 defeitos Harley da spec, sinais, 3 frases de demo e `harley.pl`; spec DiagHarley como contrato |
| 1 | No `swipl`, as 3 frases (sinais manuais) produzem ranking/pergunta esperados |
| 2 | Python chama `diagnosticar` e devolve hipóteses sem a API |
| 3 | Frases com sinônimo e negação batem nos ids corretos; trecho estranho vai para `nao_reconhecido` |
| 4 | `POST /sessoes`, mensagens, delete de sinal, `GET /saude` com `prolog: ok`; log das 4 linhas |
| 5 | UI mostra conversa, pergunta Sim/Não, painel e estado vazio com exemplos |
| 6 | Casos 1–3 do roteiro passam sem mock; tela desabilita se `/saude` falhar |
| 7 | `docker compose up` sobe API + UI **ou** equipe documenta “não usamos Docker” e segue venv+npm |
| 8 | ZIP roda pelos comandos do README; PDF com prints; PPT ensaiado ≤ 12 min |

Aceite final da disciplina (espelho da spec): caso 1 fecha hipótese; caso 2 faz pergunta útil; caso 3 usa ausência/negação; log mostra lista ao Prolog; PDF e ZIP completos.

---

## 6. Riscos e mitigação

| Risco | Impacto | Mitigação |
| --- | --- | --- |
| Drift de nomes (ex. base fora de `harley.pl` ou UI sem DiagHarley) | Retrabalho de léxico e Prolog | Fase 0 obrigatória antes de código; um dono da spec DiagHarley |
| `pyswip` falha no macOS / na máquina da demo | API quebrada ao vivo | Fallback `swipl` no `MotorProlog`; testar `/saude` no dia anterior; backup em vídeo |
| Léxico pobre / gíria de moto | Muitos `nao_reconhecido` | Começar pelas 3 frases da demo; expandir sinônimos só delas |
| Escopo inchando (oficina, peças, multi-domínio) | Não entrega | Fora de escopo explícito (seção 8) |
| Tempo da apresentação (8–12 min) | Corte no ar | PPT com 6 slides; ensaiar 2 casos; prints se a rede cair |
| Docker consumindo dias | Atrasa PDF/PPT | Fase 7 opcional; caminho oficial = local |
| Integração deixada para a última noite | Demo quebrada | Caso 1 ponta a ponta até **3/dez** |

---

## 7. Divisão sugerida (4 a 6 pessoas)

| Papel | Responsável por | Ideal |
| --- | --- | --- |
| **Domínio / regras** | Tabelas Harley + `harley.pl` + predicado | 1–2 pessoas |
| **Ponte Prolog** | `MotorProlog`, pyswip, fallback, `/saude` Prolog | 1 pessoa |
| **NLU** | Léxico e extrator | 1 pessoa |
| **API** | FastAPI, sessão, log, CORS | 1 pessoa (pode ser a mesma da ponte se equipe = 4) |
| **Cliente** | React Vite, layout conversa + painel | 1–2 pessoas |
| **Entrega** | README, PDF, PPT, prints, ensaio; ZIP final | 1 pessoa (ou rodízio); **um** integrante envia |

Equipe de **4:** Domínio+Prolog · NLU+API · React · Entrega (todos ajudam no ensaio).  
Equipe de **6:** separar Domínio, Prolog, Ponte, NLU, React, Entrega/API.

---

## 8. Fora de escopo (permanece)

- Detalhamento longo de infraestrutura Docker antes da Fase 6 (ver stub em `docs/infraestrutura-docker.md`).
- Banco de dados, autenticação, histórico persistente.
- App mobile, deploy em nuvem, CI/CD.
- Segundo domínio (outro veículo, doença, outra marca) ao mesmo tempo.
- Treinar ML / gerar regras automaticamente.
- Integração OBD, sensores ou hardware.

---

## 9. Próximo passo (modo desenvolvimento)

1. **Fase 8:** montar PDF (capa com matrículas), PPT e prints; ensaiar 8–12 min.  
2. Gerar ZIP sem `.venv` / `node_modules`.  
3. Docker (Fase 7) só se sobrar tempo.

Caminho canônico até a entrega: **local** (SWI-Prolog + Python + Node). Docker só se a Fase 6 estiver verde e sobrar tempo.
