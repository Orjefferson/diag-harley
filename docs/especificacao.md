# Sistema especialista de diagnóstico Harley-Davidson

Especificação de arquitetura e comportamento da aplicação.

Disciplina: Sistemas Especialistas 2026.2  
Entrega: 7 de dezembro de 2026, 23:59  
Apresentação: 9 de dezembro de 2026, pelo Teams  
Equipe: 4 a 6 integrantes. Um integrante envia os três arquivos.

Este documento descreve o sistema que será construído. Ele é a base da documentação em PDF. Nomes e matrículas entram na capa no momento da entrega.

---

## 1. O que o sistema é

O usuário descreve, em português, o que a moto Harley-Davidson está fazendo. O sistema entende essa frase, confirma os sinais que reconheceu, faz poucas perguntas quando ainda há dúvida e devolve um diagnóstico ordenado por confiança, com a explicação das regras que levaram à conclusão e com o que verificar em seguida.

Exemplo:

> “A Harley não liga, faz um clique rápido e o farol está fraco.”

Resposta esperada: hipótese principal **bateria descarregada**, com as verificações de tensão e partida auxiliar. Se a descrição for curta demais (“a moto não liga”), o sistema pergunta o que distingue bateria, solenoide de partida, ignição e combustível.

O produto se chama **DiagHarley**.

O domínio cobre motos Harley-Davidson de uso comum (Touring, Softail, Sportster e similares), com foco em sinais que o piloto observa sem scanner: partida, carga, ignição, combustível, óleo, freio e admissão. Não diferencia ano a ano; a base trata o que é recorrente na marca.

---

## 2. Como o enunciado está coberto

| Pedido da disciplina | Onde mora no sistema |
| --- | --- |
| Prolog como cérebro | Base `harley.pl`: fatos, regras e o predicado que ranqueia hipóteses |
| Python como interface | API que recebe o texto, traduz para sinais e consulta o Prolog |
| Linguagem natural | Extrator de sinais em português, com sinônimos e negação |
| Sugestão de solução | Cada defeito tem verificações ordenadas, devolvidas junto com o diagnóstico |
| Servidor e cliente | Servidor: API Python + Prolog. Cliente: aplicação React |
| ZIP, PDF e PPT | Seção 18 |

A tela é React. O Python continua sendo a interface do sistema especialista: é ele que conduz a sessão, interpreta a frase e fala com o Prolog. O React só apresenta a conversa e o raciocínio.

---

## 3. Escopo

Entra nesta entrega:

- um domínio: defeito de moto Harley-Davidson a partir de sinais observáveis pelo piloto;
- conversa em português, com confirmação do que foi entendido;
- perguntas de desempate quando duas hipóteses continuam viáveis;
- diagnóstico com confiança, explicação e verificações sugeridas;
- execução local, com servidor e cliente separados, para os prints da documentação.

Hipóteses para futuro:

- cadastro, login e histórico permanente;
- oficina, peças, preços e agendamento;
- vários domínios ao mesmo tempo (carro, outra marca);
- aprendizado automático de regras novas;
- diagnóstico que dependa de scanner Harley Davidson Diagnostic System, OBD ou de medição feita pelo próprio programa;
- diferenciação fina por modelo, ano ou motor Milwaukee-Eight versus Twin Cam.

A sessão vive em memória. Reiniciar o servidor apaga as conversas. Isso basta para a demonstração.

---

## 4. Quem usa

| Ator | O que faz |
| --- | --- |
| Piloto | Descreve o problema da Harley, responde perguntas e lê o diagnóstico |
| Equipe | Carrega a base, sobe servidor e cliente e apresenta o raciocínio |
| Professor | Acompanha a conversa na tela e os logs do servidor |

Não há perfil de administrador.

---

## 5. Requisitos

### Funcionais

1. O cliente envia uma frase livre em português.
2. O sistema devolve os sinais que reconheceu, separados em presentes e ausentes.
3. O usuário pode corrigir um sinal (remover ou marcar como ausente) sem recomeçar a frase.
4. O sistema faz no máximo três perguntas por sessão, sempre sobre um sinal que muda o ranking.
5. Com evidência suficiente, devolve até três hipóteses, cada uma com nome, confiança, sinais que pesaram e verificações em ordem.
6. Com evidência insuficiente depois das perguntas, devolve o estado inconclusivo e diz qual informação faltou.
7. Cada resposta explica a conclusão com os sinais usados. A regra permanece visível.
8. O servidor registra, em log, a frase, os sinais extraídos, a consulta ao Prolog e as hipóteses devolvidas.

### De qualidade

- A conclusão sai do Prolog. Python e React não reimplementam as regras.
- Uma frase típica responde em menos de dois segundos na máquina local.
- O cliente funciona no navegador em tela larga e em tela estreita.
- A base inicial cobre os trinta defeitos da seção 10.
- Subir o sistema usa os comandos da seção 16, sem passo manual além de instalar Prolog, Python e Node.

---

## 6. Decisões

| ID | Decisão | Efeito |
| --- | --- | --- |
| D1 | SWI-Prolog guarda fatos, pesos, exclusões e o cálculo das hipóteses | O “cérebro” do enunciado é um arquivo só, legível na apresentação |
| D2 | Python (FastAPI) é a interface do especialista | Recebe texto, mantém a sessão, chama o Prolog e monta a resposta |
| D3 | React (Vite) é o cliente visual | Conversa, sinais confirmados e hipóteses na mesma tela |
| D4 | A linguagem natural é um léxico de expressões (a mais longa/específica ganha), com remoção de ruído (“está”, “bem”, “muito”…) e matching flexível entre tokens | Sinônimos e conjugações entram na tabela; fillers não precisam de cadastro extra |
| D5 | Sinal tem três valores: presente, ausente, desconhecido | “Não acende a luz do óleo” elimina hipótese em vez de ser ignorado |
| D6 | Confiança é a soma dos pesos dos sinais presentes dividida pela soma de todos os pesos daquele defeito | O número mostrado na tela sai do Prolog |
| D7 | pyswip é a ponte Python–Prolog. A chamada passa por um módulo único, `MotorProlog` | Se a biblioteca falhar na máquina da apresentação, esse módulo troca a chamada por `swipl` em subprocesso sem mudar a API |
| D8 | Sessão em memória, identificada por UUID | Não há banco para instalar |
| D9 | O cliente fala com o servidor só por HTTP JSON | O print do servidor mostra o pedido; o print do cliente mostra a conversa |
| D10 | O domínio é Harley-Davidson, não moto genérica | A base usa termos da marca (estator, regulador-retificador, tensionador de corrente do comando) e o léxico aceita “Harley”, “a moto” e “a bike” como sujeito |

---

## 7. Arquitetura

```mermaid
flowchart LR
    subgraph cliente [Cliente]
        React[React]
    end
    subgraph servidor [Servidor]
        API[FastAPI]
        NL[Extrator de linguagem natural]
        Sessao[Sessão em memória]
        Motor[MotorProlog]
    end
    subgraph cerebro [Cérebro]
        PL[harley.pl]
    end
    React -->|HTTP JSON| API
    API --> NL
    API --> Sessao
    API --> Motor
    Motor --> PL
```

| Componente | Responsabilidade | Não faz |
| --- | --- | --- |
| React | Conversa, correção de sinais, exibição de hipóteses, explicação e verificações | Não interpreta regra nem escolhe o defeito |
| FastAPI | Rotas, validação, CORS, log e formato da resposta | Não contém peso de sintoma |
| Extrator | Normaliza a frase, aplica o léxico, marca negação e devolve sinais mais o trecho não reconhecido | Não ranqueia defeito |
| Sessão | Guarda sinais já conhecidos e quantas perguntas já foram feitas | Não persiste em disco |
| MotorProlog | Monta a consulta, lê hipóteses, explicação e próxima pergunta | Não lê português |
| harley.pl | Catálogo, regras e inferência | Não conhece HTTP |

Contexto de implantação na entrega: os dois processos na mesma máquina. O React em `http://localhost:5173`. A API em `http://localhost:8000`. O Prolog é carregado dentro do processo da API.

---

## 8. Conversa de uma sessão

Estados da sessão: `coletando`, `perguntando`, `diagnosticado`, `inconclusivo`.

```mermaid
sequenceDiagram
    participant U as Piloto
    participant R as React
    participant A as API Python
    participant N as Extrator
    participant P as Prolog
    U->>R: frase em português
    R->>A: POST /sessoes/{id}/mensagens
    A->>N: texto
    N-->>A: sinais presentes, ausentes e trechos ignorados
    A->>A: funde com o que a sessão já sabia
    A->>P: diagnosticar(presentes, ausentes)
    P-->>A: hipóteses e sinais que ainda desempatam
    A-->>R: sinais, hipóteses, uma pergunta ou o diagnóstico
    R-->>U: conversa atualizada e painel de raciocínio
```

Regras da condução, nesta ordem:

1. Fundir os sinais novos com os da sessão. Um sinal dito de novo não duplica. Uma correção do usuário substitui o valor anterior.
2. Consultar o Prolog.
3. Se existir hipótese com todos os sinais obrigatórios presentes, nenhuma exclusão e confiança maior ou igual a 0,60, encerrar como `diagnosticado`.
4. Se ainda couber pergunta (menos de três) e houver um sinal desconhecido que separe as duas primeiras hipóteses, ou um sinal obrigatório ainda desconhecido, responder com esse sinal e o estado `perguntando`.
5. Se a melhor confiança ficou abaixo de 0,35 e não há pergunta útil, encerrar como `inconclusivo`.
6. Nos demais casos, devolver as hipóteses parciais e permanecer em `coletando`, convidando o usuário a descrever mais algum sinal.

A pergunta é sim/não na interface, e o cliente envia a resposta como sinal presente ou ausente. O usuário também pode responder com outra frase; o extrator trata os dois jeitos.

---

## 9. Linguagem natural

Pipeline, sempre nesta ordem:

1. Minúsculas, remoção de pontuação excedente, troca de quebra de linha por espaço.
2. Unificação de acentos só na comparação. O texto original permanece no log.
3. Quebra da frase em trechos por “e”, “mas”, “porém” e vírgula.
4. Em cada trecho, detecção de negação: “não”, “nao”, “sem”, “nenhum”, “nunca”. A negação vale até o fim do trecho.
5. Busca no léxico pela expressão mais longa. “Gira mas não pega” vira `motor_gira_nao_pega`, e não a soma de “não pega” com outra coisa.
6. Sinal já extraído no mesmo texto não entra duas vezes.
7. Trecho sem casamento volta em `nao_reconhecido`, para a tela dizer o que ficou de fora.

O léxico mora em `backend/app/nlu/lexico.py`, como lista de pares (expressão → id do sinal). A ordem de inserção não importa: o extrator ordena pelo tamanho da expressão.

Antes da busca por sinais, o extrator descarta sujeitos genéricos sem valor diagnóstico: “harley”, “a harley”, “a moto”, “minha moto”, “a bike”, “sportster”, “softail”, “touring”. Assim “a Harley não liga” e “a moto não liga” produzem o mesmo sinal.

Expressões iniciais, por sinal:

| Sinal | Expressões |
| --- | --- |
| `nao_liga` | não liga, nao liga, não pega, nao pega, não dá partida, nao da partida, não parte, não está ligando, não está pegando |
| `motor_gira_nao_pega` | gira mas não pega, gira e não pega, o motor gira mas não liga, arranque gira e não pega, o motor de partida gira sem pegar |
| `clique_rapido` | clique rápido, cliques rápidos, tec tec, vários cliques, clica várias vezes |
| `clique_unico` | um clique, clique seco, só um estalo, um estalo, um único clique |
| `luzes_fracas` | farol fraco, faróis fracos, farois fracos, luzes fracas, luz fraca, painel apagando |
| `luz_bateria` | luz da bateria, luzinha da bateria, luz de carga, luz de bateria acesa |
| `morre_em_marcha` | morre andando, morre em marcha, funciona e morre, apaga sozinha, apaga sozinho, corta andando |
| `falha_aceleracao` | falha ao acelerar, engasga, falha quando acelero, corta na aceleração, engasga no giro |
| `motor_falhando` | falha na lenta, marcha lenta irregular, motor falhando parado, irregular na marcha lenta |
| `perda_potencia` | perdeu força, perda de potência, não anda, sem força, sem puxada, sem torque |
| `nao_ouve_bomba` | não ouço a bomba, não escuto a bomba, sem zunido ao ligar a chave, bomba não liga |
| `cheiro_gasolina` | cheiro de gasolina, cheiro de combustível |
| `oleo_quente` | óleo quente, temperatura do óleo alta, óleo no vermelho, overheat de óleo |
| `luz_temperatura` | luz de temperatura, luz da temperatura, aviso de temperatura |
| `vapor_motor` | vapor no motor, fumaça branca no motor, cheiro de óleo queimado forte |
| `luz_oleo` | luz do óleo, luz de óleo, luzinha do óleo, pressão do óleo acesa |
| `barulho_motor` | batida no motor, barulho metálico, motor batendo |
| `consumo_alto` | consumo alto, gastando muita gasolina, bebe demais |
| `fumaca_preta` | fumaça preta, escapamento preto, fumaça escura |
| `embreagem_patina` | embreagem patina, embreagem escorrega, giro sobe e a moto não anda, rpm sobe sem puxar |
| `barulho_comando` | barulho de corrente do comando, tic tic na lenta, tick tick na marcha lenta, corrente do comando |

Negação pronta no léxico longo continua valendo: a expressão “gira mas não pega” já é o sinal positivo `motor_gira_nao_pega`. A negação automática não reaplica em cima de uma expressão que casou por inteiro.

Frase sem nenhum sinal reconhecido produz uma resposta pedindo um novo relato e mostra três exemplos do léxico. A sessão não muda de estado.

---

## 10. Base de conhecimento

### Sinais

Cada sinal tem `id` e a pergunta que a interface usa quando precisa confirmá-lo.

| id | Pergunta |
| --- | --- |
| `nao_liga` | A Harley não liga quando você aciona a partida? |
| `motor_gira_nao_pega` | O motor de partida gira, mas a moto não pega? |
| `clique_rapido` | Você ouve vários cliques rápidos ao tentar ligar? |
| `clique_unico` | Você ouve um único clique seco? |
| `luzes_fracas` | O farol ou as luzes do painel ficam fracos? |
| `luz_bateria` | A luz da bateria ou de carga fica acesa com o motor ligado? |
| `morre_em_marcha` | A moto funciona um pouco e depois morre? |
| `falha_aceleracao` | A moto falha ou engasga quando você acelera? |
| `motor_falhando` | O motor falha mesmo parado, em marcha lenta? |
| `perda_potencia` | A moto perdeu força ou torque? |
| `nao_ouve_bomba` | Ao ligar a chave, você deixa de ouvir o zunido da bomba de combustível? |
| `cheiro_gasolina` | Há cheiro de gasolina? |
| `oleo_quente` | A temperatura do óleo está alta ou no vermelho? |
| `luz_temperatura` | A luz ou o aviso de temperatura acendeu? |
| `vapor_motor` | Sai vapor ou cheiro forte de óleo queimado no motor? |
| `luz_oleo` | A luz do óleo acendeu? |
| `barulho_motor` | Você ouve batida metálica no motor? |
| `consumo_alto` | O consumo de combustível aumentou? |
| `fumaca_preta` | Sai fumaça preta do escapamento? |
| `embreagem_patina` | A embreagem patina (o giro sobe e a moto não puxa)? |
| `barulho_comando` | Há um tic-tic metálico forte na marcha lenta, típico de corrente do comando? |
| `chiado_freio` | O freio chia quando é acionado? |
| `vibracao_freio` | O guidão ou a moto vibra na frenagem? |
| `pedal_freio_mole` | O pedal ou a manete de freio está mole / sem pressão? |
| `curso_freio_longo` | O curso do freio ficou longo demais? |
| `moto_puxa_lado` | A moto puxa para um lado em linha reta? |
| `vibracao_velocidade` | Há vibração que aumenta com a velocidade? |
| `folga_guidon` | Há folga excessiva no guidão / rolamento de direção? |
| `trepidacao_curva` | A moto trepida ou balança em curva? |
| `barulho_transmissao` | Há barulho anormal na transmissão / correia / corrente? |
| `estalo_aceleracao` | Estala ao acelerar ou ao soltar o acelerador? |
| `tranco_aceleracao` | Dá tranco ao acelerar? |
| `batida_engate` | Bate ao engatar a marcha? |
| `vibracao_cardan` | Há vibração sob carga típica de cardã / cruzeta? |
| `estalo_marcha` | Estala em marcha / sob tração? |
| `marcha_nao_entra` | A marcha não entra ou entra com dificuldade? |
| `oleo_primario_vazando` | Há vazamento de óleo no cárter primário / na correia? |
| `circuito_morto` | Algum circuito ficou totalmente morto (sem energia)? |
| `farol_morto` | O farol ou um acessório principal ficou sem energia? |
| `corta_no_guidon` | A moto corta ao mexer no guidão / kill switch / chave? |
| `liga_e_morre` | Liga e morre logo em seguida de forma intermitente? |
| `sem_chispa` | Não há faísca nas velas? |
| `silencio_partida` | Ao acionar a partida, não há clique nem giro (silêncio total)? |
| `falha_eletrica_intermitente` | Há falha elétrica intermitente (liga e desliga sozinha)? |
| `luzes_piscando` | As luzes do painel ou o farol piscam sem motivo? |
| `falta_combustivel_linha` | Falta combustível na linha / a moto parece secar a alimentação? |
| `morre_volta_descanso` | Morre e volta a funcionar após um tempo de descanso? |
| `cheiro_gasolina_estragada` | Há cheiro de gasolina estragada / contaminada? |
| `pressao_combustivel_baixa` | A pressão de combustível está baixa (EFI)? |

A base cobre **30 defeitos** (10 originais + 20 nos eixos freios/pneus/direção, transmissão, elétrica e combustível fino). Detalhe completo dos pesos e verificações está em `backend/app/prolog/harley.pl`.

### Defeitos, pesos e verificações

Peso 3 é sinal forte. Peso 1 é reforço. A confiança é `soma dos pesos presentes / soma de todos os pesos do defeito`. Sinal ausente não entra no numerador. Sinal desconhecido também não.

Um defeito só pode ser conclusão final se:

- nenhum sinal de exclusão estiver presente;
- todo sinal obrigatório estiver presente;
- a confiança for maior ou igual a 0,60.

| Defeito | Obrigatório | Exclusão se presente | Indícios (peso) | Verificações, nesta ordem |
| --- | --- | --- | --- | --- |
| Bateria descarregada | `nao_liga` | `motor_gira_nao_pega` | `nao_liga` 3, `clique_rapido` 3, `luzes_fracas` 2 | Medir a tensão em repouso. Abaixo de 12,4 V, recarregar com carregador adequado à bateria da Harley. Tentar partida auxiliar. Se não sustentar carga, substituir a bateria (comum em Harleys com muitos acessórios elétricos) |
| Solenoide ou motor de partida | `nao_liga` | `motor_gira_nao_pega`, `clique_rapido` | `nao_liga` 3, `clique_unico` 3 | Confirmar que o farol continua forte. Ouvir um único clique. Verificar solenoide, cabo positivo e motor de arranque |
| Estator ou regulador-retificador | `luz_bateria` | — | `luz_bateria` 3, `morre_em_marcha` 3, `luzes_fracas` 2 | Com o motor ligado, medir a tensão na bateria. Abaixo de cerca de 13,5 V, o sistema de carga não está alimentando. Testar estator e regulador-retificador antes de trocar a bateria de novo |
| Falha de ignição | `motor_gira_nao_pega` | `cheiro_gasolina`, `nao_ouve_bomba` | `motor_gira_nao_pega` 3, `motor_falhando` 3, `falha_aceleracao` 2, `perda_potencia` 1 | Inspecionar velas, bobinas e cabos. Verificar se há faísca nos dois cilindros antes de trocar o conjunto |
| Bomba de combustível | `motor_gira_nao_pega` | — | `motor_gira_nao_pega` 3, `nao_ouve_bomba` 3, `morre_em_marcha` 2, `falha_aceleracao` 2, `perda_potencia` 1 | Ao ligar a chave, escutar o zunido da bomba por cerca de dois segundos. Verificar fusível, relé e pressão na linha (modelos EFI) |
| Superaquecimento do óleo | `oleo_quente` | — | `oleo_quente` 3, `luz_temperatura` 3, `vapor_motor` 2, `morre_em_marcha` 1 | Parar a moto e deixar esfriar. Conferir nível de óleo, radiador de óleo (se houver), ventoinha e vazamentos. Não abrir o cárter quente |
| Óleo baixo ou sem pressão | `luz_oleo` | — | `luz_oleo` 3, `barulho_motor` 3, `perda_potencia` 1 | Desligar o motor na hora. Conferir o nível na vareta ou janela. Se o nível estiver certo e a luz permanecer, não continuar rodando: a pressão do óleo precisa ser medida |
| Tensionador de corrente do comando | `barulho_comando` | `luz_oleo` | `barulho_comando` 3, `motor_falhando` 1 | Com o motor frio, ouvir o tic-tic na marcha lenta. Em motores Twin Cam e similares, inspecionar o tensionador (hidráulico ou mecânico) e a corrente do comando em oficina especializada Harley |
| Embreagem patinando | `embreagem_patina` | `nao_liga` | `embreagem_patina` 3, `perda_potencia` 2 | Verificar folga do cabo ou do atuador. Inspecionar discos e mola da embreagem. Se o giro sobe e a velocidade não acompanha sob carga, não forçar a marcha |
| Filtro de ar obstruído | `perda_potencia` | `nao_liga`, `luz_oleo`, `luz_temperatura`, `oleo_quente` | `perda_potencia` 2, `consumo_alto` 2, `fumaca_preta` 2, `falha_aceleracao` 1 | Abrir o filtro (muitos modelos Harley usam filtro circular sob a capa lateral). Elemento saturado de óleo ou poeira deve ser limpo ou trocado |
| Pastilha de freio gasta | `chiado_freio` | `vibracao_freio` | `chiado_freio` 3 | Inspecionar pastilhas; trocar se no limite |
| Disco de freio empenado | `vibracao_freio` | — | `vibracao_freio` 3 | Verificar empeno do disco |
| Fluido de freio baixo | `pedal_freio_mole` | — | `pedal_freio_mole` 3, `curso_freio_longo` 2 | Nível do reservatório e vazamentos |
| Pneu descalibrado ou danificado | `moto_puxa_lado` | — | `moto_puxa_lado` 3, `vibracao_velocidade` 2 | Calibragem e inspeção do pneu |
| Folga / rolamento de direção | `folga_guidon` | — | `folga_guidon` 3, `trepidacao_curva` 2 | Folga axial do guidão |
| Correia/corrente secundária frouxa | `barulho_transmissao` | — | `barulho_transmissao` 3, `estalo_aceleracao` 2 | Deflexão da correia/corrente |
| Cubo compensador / primária | `tranco_aceleracao` | — | `tranco_aceleracao` 3, `batida_engate` 2 | Inspeção do cubo compensador |
| Cruzeta / eixo cardã | `vibracao_cardan` | — | `vibracao_cardan` 3, `estalo_marcha` 2 | Folga da cruzeta (Touring) |
| Seletor / marcha dura | `marcha_nao_entra` | — | `marcha_nao_entra` 3, `tranco_aceleracao` 1 | Ajuste de embreagem e seletor |
| Vazamento no cárter primário | `oleo_primario_vazando` | — | `oleo_primario_vazando` 3 | Junta/retentor do primário |
| Fusível / disjuntor queimado | `circuito_morto` | — | `circuito_morto` 3, `farol_morto` 2 | Caixa de fusíveis |
| Kill switch / chave falhando | `corta_no_guidon` | — | `corta_no_guidon` 3, `liga_e_morre` 2 | Interruptor e conectores do guidão |
| Sensor CKP / rotação | `motor_gira_nao_pega`, `sem_chispa` | `nao_ouve_bomba` | `sem_chispa` 3, `motor_gira_nao_pega` 2 | Teste do CKP |
| Relé de partida | `nao_liga`, `silencio_partida` | `clique_rapido`, `clique_unico` | `silencio_partida` 3 | Relé e alimentação |
| Mau contato de massa | `falha_eletrica_intermitente` | — | `falha_eletrica_intermitente` 3, `luzes_piscando` 2 | Terminais de massa |
| Filtro de combustível obstruído | `falha_aceleracao`, `perda_potencia` | `nao_liga` | `falha_aceleracao` 3, `perda_potencia` 2, `morre_em_marcha` 2 | Troca do filtro |
| Injetor sujo / falhando | `motor_falhando` | — | `motor_falhando` 3, `consumo_alto` 2, `fumaca_preta` 1 | Limpeza/teste dos injetores |
| Torneira / respirador / tanque | `falta_combustivel_linha` | — | `falta_combustivel_linha` 3, `morre_volta_descanso` 2 | Torneira e respirador |
| Combustível contaminado | `cheiro_gasolina_estragada` | — | `cheiro_gasolina_estragada` 3, `falha_aceleracao` 2, `consumo_alto` 1 | Drenar e limpar tanque |
| Regulador de pressão EFI | `pressao_combustivel_baixa` | — | `pressao_combustivel_baixa` 3, `motor_gira_nao_pega` 2, `falha_aceleracao` 1 | Medir pressão da linha |

A exclusão `clique_rapido` separa bateria de solenoide. Se o piloto disser que o farol está fraco, a bateria sobe; o solenoide só permanece forte com `clique_unico` presente.

O tensionador de corrente do comando é típico de Harley (especialmente Twin Cam). O sinal `barulho_comando` não deve ser confundido com batida de mancal por falta de óleo: a exclusão `luz_oleo` evita fechar tensionador quando a luz do óleo está acesa.

### Próxima pergunta

O Prolog recebe as duas listas e devolve, além das hipóteses, o sinal que mais separa as duas primeiras:

- entre os sinais ainda desconhecidos que aparecem nos indícios dessas duas hipóteses, escolher o de maior diferença absoluta de peso;
- se alguma hipótese líder tiver sinal obrigatório desconhecido, esse sinal vem antes do desempate.

Assim a pergunta sobre clique rápido ou motor girando sem pegar aparece quando a frase foi só “a Harley não liga”.

### Forma das regras

Esboço que a base deve seguir. Os números são os da tabela.

```prolog
sinal(nao_liga, 'A Harley não liga quando você aciona a partida?').

defeito(bateria_descarregada, 'Bateria descarregada', media).

obrigatorio(bateria_descarregada, nao_liga).
exclui(bateria_descarregada, motor_gira_nao_pega).

indica(bateria_descarregada, nao_liga, 3).
indica(bateria_descarregada, clique_rapido, 3).
indica(bateria_descarregada, luzes_fracas, 2).

verificacao(bateria_descarregada, 1, 'Medir a tensão da bateria em repouso. Abaixo de 12,4 V, recarregar.').
verificacao(bateria_descarregada, 2, 'Tentar partida auxiliar.').
verificacao(bateria_descarregada, 3, 'Se não sustentar carga, substituir a bateria.').
```

Predicado de consulta, contrato estável com o Python:

```prolog
diagnosticar(Presentes, Ausentes, Hipoteses, ProximaPergunta).
```

Cada hipótese devolvida traz: id do defeito, nome, confiança com duas casas, lista dos sinais que pontuaram, lista das verificações já ordenadas, e se a hipótese está `fechada` ou `parcial`.

`ProximaPergunta` é o id de um sinal, ou a lista vazia.

O cálculo da confiança fica inteiro nesse predicado. O Python apenas formata.

Gravidade (`baixa`, `media`, `alta`) vai na resposta para a tela destacar óleo e superaquecimento. Ela não entra na conta da confiança.

---

## 11. Contrato HTTP

Base: `http://localhost:8000`

Cabeçalhos: `Content-Type: application/json`. CORS liberado para `http://localhost:5173`.

### `POST /sessoes`

Cria uma sessão vazia.

Resposta `201`:

```json
{ "id": "uuid", "estado": "coletando" }
```

### `POST /sessoes/{id}/mensagens`

Corpo, um dos dois:

```json
{ "texto": "a harley não liga e o farol está fraco" }
```

```json
{ "sinal": "clique_rapido", "valor": "presente" }
```

`valor` aceita `presente` ou `ausente`.

Resposta `200`:

```json
{
  "estado": "perguntando",
  "reconhecidos": [
    { "id": "nao_liga", "valor": "presente", "trecho": "não liga" }
  ],
  "nao_reconhecido": [],
  "sinais": [
    { "id": "nao_liga", "valor": "presente", "rotulo": "A Harley não liga" }
  ],
  "hipoteses": [
    {
      "id": "bateria_descarregada",
      "nome": "Bateria descarregada",
      "gravidade": "media",
      "confianca": 0.62,
      "situacao": "parcial",
      "explicacao": ["nao_liga", "luzes_fracas"],
      "verificacoes": ["Medir a tensão da bateria em repouso. Abaixo de 12,4 V, recarregar."]
    }
  ],
  "pergunta": {
    "id": "clique_rapido",
    "texto": "Você ouve vários cliques rápidos ao tentar ligar?"
  },
  "mensagem": "Entendi que a Harley não liga e que o farol está fraco. Falta um sinal para separar bateria e solenoide de partida."
}
```

`pergunta` vem `null` quando o estado é `diagnosticado` ou `inconclusivo`. Em `diagnosticado`, a primeira hipótese tem `situacao: "fechada"`. A `mensagem` é a frase que o balão do sistema mostra; o painel usa `sinais` e `hipoteses`.

### `DELETE /sessoes/{id}/sinais/{sinal_id}`

Remove o sinal da sessão e recalcula. Mesmo corpo de resposta da mensagem.

### `GET /sessoes/{id}`

Devolve o último estado, sem criar interpretação nova.

### `GET /saude`

```json
{ "api": "ok", "prolog": "ok", "base": "harley.pl" }
```

Se o Prolog não carregar, `prolog` vem `erro` e as rotas de mensagem respondem `503` com `{ "detalhe": "Base de conhecimento indisponível." }`.

Sessão inexistente: `404`. Corpo sem `texto` e sem `sinal`: `422`.

---

## 12. Cliente React

Aplicação Vite + React + TypeScript, sem biblioteca de componentes. Estilo próprio em CSS, tipografia de sistema, fundo claro, uma coluna de conversa e um painel lateral.

### Telas

Uma única rota, `/`.

- Cabeçalho: nome DiagHarley e a frase “A conclusão vem das regras. A frase só indica os sinais.”
- Coluna da conversa: balões do usuário e do sistema, campo de texto, botão Enviar.
- Quando existe `pergunta`, dois botões Sim e Não além do campo livre.
- Painel: sinais com o valor (presente ou ausente) e um controle para remover; hipóteses com barra proporcional à confiança; no estado `diagnosticado`, cartão da hipótese fechada com explicação em linguagem de sinais e a lista numerada de verificações.
- Gravidade `alta` (óleo e superaquecimento) usa um aviso visível no cartão: parar a moto antes de seguir as verificações.
- Trechos não reconhecidos aparecem numa linha discreta acima do campo: “Não usei esta parte: …”.
- Estado vazio, antes da primeira frase: convite para descrever o problema **ou** escolher um eixo (partida/carga, freios/pneus/direção, transmissão, elétrica, combustível, óleo/motor). Ao escolher o eixo, aparecem sugestões que preenchem o campo.
- Largura menor que 800 px: o painel vai para baixo da conversa, na mesma página.

### Componentes

```
src/
  App.tsx                 layout
  api.ts                  fetch das rotas da seção 11
  tipos.ts                tipos iguais ao JSON
  componentes/
    Conversa.tsx
    Balao.tsx
    Campo.tsx
    EstadoVazio.tsx
    Painel.tsx
    Sinal.tsx
    Hipotese.tsx
    Diagnostico.tsx
  estilos.css
```

(O arquivo do balão no código é `Balao.tsx`, sem acento, para evitar problema de path.)

O estado da tela é a última resposta da API mais a lista de mensagens. Não há segunda fonte de verdade para sinais ou hipóteses. Criar a sessão no carregamento da página. Se o `GET /saude` falhar, o campo de texto fica desabilitado e a conversa mostra que o servidor está indisponível.

---

## 13. Servidor Python

Python 3.11+.

```
backend/
  requirements.txt        fastapi, uvicorn, pydantic, pyswip
  app/
    main.py               rotas, CORS, log
    sessao.py             dicionário id → sinais e contagem de perguntas
    nlu/
      lexico.py
      extrator.py
    prolog/
      motor.py            classe MotorProlog
      harley.pl
```

`MotorProlog` expõe um método:

```python
def diagnosticar(self, presentes: list[str], ausentes: list[str]) -> ResultadoProlog:
    ...
```

Nenhuma rota importa pyswip direto.

Log de cada mensagem, uma linha por etapa, para o print do servidor:

```
frase = a harley não liga e o farol está fraco
sinais = presentes:[nao_liga, luzes_fracas] ausentes:[]
prolog = diagnosticar([nao_liga, luzes_fracas], [], Hipoteses, Pergunta)
resposta = estado:perguntando melhor:bateria_descarregada pergunta:clique_rapido
```

---

## 14. Pastas do repositório

```
sistemas-especialistas/
  docs/
    especificacao.md
  backend/
    requirements.txt
    app/
      main.py
      sessao.py
      nlu/lexico.py
      nlu/extrator.py
      prolog/motor.py
      prolog/harley.pl
  frontend/
    package.json
    index.html
    src/...
  README.md
```

O ZIP da entrega contém essa árvore, sem `node_modules` e sem `.venv`. O README repete os comandos da seção 16 e a frase de exemplo da seção 15.

---

## 15. Roteiro de demonstração

Três casos, nesta ordem, cobrem o comportamento visível.

**Caso 1 — conclusão direta.**  
Frase: “A Harley não liga, faz um clique rápido e o farol está fraco.”  
Esperado: `diagnosticado`, hipótese fechada “Bateria descarregada”, explicação com os três sinais, verificações de tensão e partida auxiliar.

**Caso 2 — pergunta de desempate.**  
Frase: “A moto não liga.”  
Esperado: `perguntando`, pergunta sobre clique rápido ou sobre o motor girar sem pegar. Responder Sim para clique rápido e, se a confiança ainda não fechar, informar farol fraco. A hipótese de bateria fecha; solenoide fica de fora por causa da exclusão `clique_rapido`.

**Caso 3 — negação, gravidade e domínio Harley.**  
Frase: “Acendeu a luz do óleo e o motor está batendo.”  
Esperado: hipótese fechada de óleo, gravidade alta, primeira verificação “desligar o motor”. Em seguida, numa sessão nova: “Não acendeu a luz do óleo. Só tem um tic-tic forte na marcha lenta.”  
Esperado: óleo descartado; tensionador de corrente do comando como hipótese principal.

Um quarto momento, curto, mostra o `GET /saude` (base `harley.pl`) e o log do servidor ao lado da tela.

---

## 16. Como executar

Pré-requisitos: SWI-Prolog, Python 3.11 ou superior, Node 20 ou superior.

Servidor, num terminal:

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

Cliente, noutro terminal:

```bash
cd frontend
npm install
npm run dev
```

Abrir `http://localhost:5173`. Conferir `http://localhost:8000/saude` antes da primeira frase.

Variável do cliente: `VITE_API_URL`, padrão `http://localhost:8000`.

No macOS, o Prolog entra com `brew install swi-prolog`. No Ubuntu, com `sudo apt install swi-prolog`.

---

## 17. Limites conhecidos

- O léxico só reconhece as expressões cadastradas. Gíria fora da tabela cai em `nao_reconhecido` e o sistema diz isso.
- Dez defeitos. Um relato verdadeiro pode apontar para outro problema (ABS, TTS, sensor MAP, etc.); o estado `inconclusivo` existe para esse caso.
- As verificações são orientação de inspeção. O texto de óleo e de superaquecimento manda parar a moto. A interface repete que o resultado apoia a conversa com um mecânico Harley.
- Duas falhas ao mesmo tempo aparecem como ranking, não como um defeito composto.
- A sessão some quando o processo da API encerra.
- A base não distingue Sportster, Softail e Touring; aceita esses nomes só como sujeito da frase.

---

## 18. Entregáveis

Três arquivos separados, enviados por um integrante.

### ZIP

Código do backend, do frontend, esta especificação e o README. Sem dependências instaladas. Quem descompactar segue a seção 16.

### PDF

1. Capa com nome e matrícula de cada integrante.
2. Explicação geral, contexto (Harley-Davidson) e arquitetura: seções 1, 3, 7 e 8 deste documento, mais o diagrama.
3. Código comentado de `harley.pl`, do extrator, de `MotorProlog` e das rotas. Comentário no ponto da regra e no ponto em que o Python só transporta o resultado.
4. Prints comentados. Servidor: terminal do Uvicorn com as quatro linhas de log de um caso. Cliente: a mesma frase na tela do React, com o painel de hipóteses. Incluir o caso da pergunta e o caso da negação.
5. Conclusões: o que o sistema distingue bem, o que o léxico ainda perde, e o que a equipe mudaria na base se houvesse outra iteração. Escrever depois da demonstração real, com o resultado observado.

### PPT

Apresentação de 8 a 12 minutos no Teams, em 9 de dezembro.

1. Problema e exemplo de frase com Harley.
2. Arquitetura em três caixas: React, Python, Prolog.
3. Um defeito aberto no arquivo `harley.pl`, com pesos e exclusão (preferência: bateria ou tensionador de corrente do comando).
4. Caso 1 ao vivo, ou print se a rede falhar.
5. Caso 2, para mostrar a pergunta nascendo do Prolog.
6. Conclusão em três frases.

---

## 19. Divisão sugerida

| Pacote | Trabalho | Depende de |
| --- | --- | --- |
| Base | `harley.pl` completo, com os dez defeitos e o predicado `diagnosticar/4` | Tabela da seção 10 |
| Ponte | `MotorProlog`, carga da base e teste do predicado no terminal do Prolog e pelo Python | Base |
| Linguagem | Léxico e extrator, incluindo negação, sujeito Harley e expressão mais longa | Lista de sinais |
| API | Rotas, sessão, mensagens, log e `/saude` | Ponte e linguagem |
| Cliente | Telas da seção 12 contra o JSON da seção 11 | Contrato; a API pode ser simulada com o JSON de exemplo até a rota existir |
| Entrega | README, PDF, PPT e o ensaio dos três casos | Tudo acima |

A ponte e o cliente começam no mesmo dia em que a base e o contrato estão escritos. Este documento é esse contrato.

---

## 20. Critérios de aceite

O sistema está pronto para entrega quando:

- o caso 1 fecha em “Bateria descarregada” só com a frase sobre a Harley, sem clique em menu de sintomas;
- o caso 2 faz uma pergunta cujo id existe na base, e a resposta Sim/Não muda o ranking;
- o caso 3 marca `luz_oleo` como ausente e sobe o tensionador de corrente do comando;
- o log do servidor mostra a lista passada ao Prolog;
- parar o Prolog (ou apontar a base para um arquivo ausente) faz `/saude` reportar erro e a tela desabilitar o envio;
- o PDF contém capa, arquitetura, código comentado, prints dos dois processos e conclusão;
- o ZIP roda com os comandos da seção 16 numa máquina com Prolog, Python e Node.

---

## 21. Glossário

| Termo | Significado neste sistema |
| --- | --- |
| Sinal | Fato observável pelo piloto, com id estável |
| Defeito | Conclusão possível da base |
| Confiança | Pesos presentes divididos pelos pesos do defeito |
| Hipótese fechada | Defeito que passou obrigatórios, exclusões e o limite 0,60 |
| Hipótese parcial | Defeito ainda compatível, sem evidência para encerrar |
| Sessão | Conjunto de sinais acumulados de uma conversa |
| Servidor | Processo da API, com o Prolog carregado |
| Cliente | Aplicação React no navegador |
| Estator / regulador-retificador | Sistema de carga típico das Harley (no lugar do alternador de carro) |
| Tensionador de corrente do comando | Peça recorrente em falha de motores Twin Cam e afins; gera tic-tic na lenta |
