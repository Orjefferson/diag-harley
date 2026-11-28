% DiagHarley — base de conhecimento Harley-Davidson
% Cérebro do sistema especialista. A confiança e a próxima pergunta saem daqui.
% Contrato com o Python: diagnosticar(+Presentes, +Ausentes, -Hipoteses, -ProximaPergunta).

:- use_module(library(lists)).
:- discontiguous obrigatorio/2.
:- discontiguous exclui/2.
:- discontiguous indica/3.
:- discontiguous verificacao/3.

%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%
% Sinais (id, pergunta para a interface)
%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%

sinal(nao_liga, 'A Harley não liga quando você aciona a partida?').
sinal(motor_gira_nao_pega, 'O motor de partida gira, mas a moto não pega?').
sinal(clique_rapido, 'Você ouve vários cliques rápidos ao tentar ligar?').
sinal(clique_unico, 'Você ouve um único clique seco?').
sinal(luzes_fracas, 'O farol ou as luzes do painel ficam fracos?').
sinal(luz_bateria, 'A luz da bateria ou de carga fica acesa com o motor ligado?').
sinal(morre_em_marcha, 'A moto funciona um pouco e depois morre?').
sinal(falha_aceleracao, 'A moto falha ou engasga quando você acelera?').
sinal(motor_falhando, 'O motor falha mesmo parado, em marcha lenta?').
sinal(perda_potencia, 'A moto perdeu força ou torque?').
sinal(nao_ouve_bomba, 'Ao ligar a chave, você deixa de ouvir o zunido da bomba de combustível?').
sinal(cheiro_gasolina, 'Há cheiro de gasolina?').
sinal(oleo_quente, 'A temperatura do óleo está alta ou no vermelho?').
sinal(luz_temperatura, 'A luz ou o aviso de temperatura acendeu?').
sinal(vapor_motor, 'Sai vapor ou cheiro forte de óleo queimado no motor?').
sinal(luz_oleo, 'A luz do óleo acendeu?').
sinal(barulho_motor, 'Você ouve batida metálica no motor?').
sinal(consumo_alto, 'O consumo de combustível aumentou?').
sinal(fumaca_preta, 'Sai fumaça preta do escapamento?').
sinal(embreagem_patina, 'A embreagem patina (o giro sobe e a moto não puxa)?').
sinal(barulho_comando, 'Há um tic-tic metálico forte na marcha lenta, típico de corrente do comando?').

% --- Freios / pneus / direção ---
sinal(chiado_freio, 'O freio chia quando é acionado?').
sinal(vibracao_freio, 'O guidão ou a moto vibra na frenagem?').
sinal(pedal_freio_mole, 'O pedal ou a manete de freio está mole / sem pressão?').
sinal(curso_freio_longo, 'O curso do freio ficou longo demais?').
sinal(moto_puxa_lado, 'A moto puxa para um lado em linha reta?').
sinal(vibracao_velocidade, 'Há vibração que aumenta com a velocidade?').
sinal(folga_guidon, 'Há folga excessiva no guidão / rolamento de direção?').
sinal(trepidacao_curva, 'A moto trepida ou balança em curva?').

% --- Transmissão / correia / eixo ---
sinal(barulho_transmissao, 'Há barulho anormal na transmissão / correia / corrente?').
sinal(estalo_aceleracao, 'Estala ao acelerar ou ao soltar o acelerador?').
sinal(tranco_aceleracao, 'Dá tranco ao acelerar?').
sinal(batida_engate, 'Bate ao engatar a marcha?').
sinal(vibracao_cardan, 'Há vibração sob carga típica de cardã / cruzeta?').
sinal(estalo_marcha, 'Estala em marcha / sob tração?').
sinal(marcha_nao_entra, 'A marcha não entra ou entra com dificuldade?').
sinal(oleo_primario_vazando, 'Há vazamento de óleo no cárter primário / na correia?').

% --- Elétrica ---
sinal(circuito_morto, 'Algum circuito ficou totalmente morto (sem energia)?').
sinal(farol_morto, 'O farol ou um acessório principal ficou sem energia?').
sinal(corta_no_guidon, 'A moto corta ao mexer no guidão / kill switch / chave?').
sinal(liga_e_morre, 'Liga e morre logo em seguida de forma intermitente?').
sinal(sem_chispa, 'Não há faísca nas velas?').
sinal(silencio_partida, 'Ao acionar a partida, não há clique nem giro (silêncio total)?').
sinal(falha_eletrica_intermitente, 'Há falha elétrica intermitente (liga e desliga sozinha)?').
sinal(luzes_piscando, 'As luzes do painel ou o farol piscam sem motivo?').

% --- Combustível fino ---
sinal(falta_combustivel_linha, 'Falta combustível na linha / a moto parece secar a alimentação?').
sinal(morre_volta_descanso, 'Morre e volta a funcionar após um tempo de descanso?').
sinal(cheiro_gasolina_estragada, 'Há cheiro de gasolina estragada / contaminada?').
sinal(pressao_combustivel_baixa, 'A pressão de combustível está baixa (EFI) ou a moto “engasga” como sem pressão?').

%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%
% Defeitos (id, nome, gravidade)
%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%

defeito(bateria_descarregada, 'Bateria descarregada', media).
defeito(solenoide_partida, 'Solenoide ou motor de partida', media).
defeito(estator_regulador, 'Estator ou regulador-retificador', media).
defeito(falha_ignicao, 'Falha de ignição', media).
defeito(bomba_combustivel, 'Bomba de combustível', media).
defeito(superaquecimento_oleo, 'Superaquecimento do óleo', alta).
defeito(oleo_baixo_pressao, 'Óleo baixo ou sem pressão', alta).
defeito(tensionador_comando, 'Tensionador de corrente do comando', media).
defeito(embreagem_patinando, 'Embreagem patinando', media).
defeito(filtro_ar_obstruido, 'Filtro de ar obstruído', baixa).

% Freios / pneus / direção
defeito(pastilha_freio_gasta, 'Pastilha de freio gasta', media).
defeito(disco_freio_empenado, 'Disco de freio empenado', media).
defeito(fluido_freio_baixo, 'Fluido de freio baixo', alta).
defeito(pneu_descalibrado, 'Pneu descalibrado ou danificado', media).
defeito(folga_direcao, 'Folga / rolamento de direção', media).

% Transmissão / correia / eixo
defeito(correia_secundaria_frouxa, 'Correia ou corrente secundária frouxa/gasta', media).
defeito(cubo_compensador, 'Folga no cubo compensador / transmissão primária', media).
defeito(eixo_cardan_cruzeta, 'Cruzeta / eixo cardã', media).
defeito(troca_marcha_dura, 'Seletor / câmbio com marcha dura', media).
defeito(vazamento_primario, 'Vazamento no cárter primário', media).

% Elétrica
defeito(fusivel_queimado, 'Fusível / disjuntor queimado', media).
defeito(kill_switch_ou_chave, 'Kill switch / ignição / chave falhando', media).
defeito(sensor_ckp, 'Sensor CKP / rotação', media).
defeito(rele_partida, 'Relé de partida', media).
defeito(massa_ruim, 'Mau contato de massa', media).

% Combustível fino
defeito(filtro_combustivel, 'Filtro de combustível obstruído', media).
defeito(injetor_sujo, 'Injetor sujo / falhando', media).
defeito(tanque_entupido_torneria, 'Torneira / respirador / linha do tanque', media).
defeito(combustivel_contaminado, 'Combustível contaminado / velho', media).
defeito(regulador_pressao, 'Regulador de pressão / linha EFI', media).

%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%
% Obrigatórios e exclusões
%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%

obrigatorio(bateria_descarregada, nao_liga).
exclui(bateria_descarregada, motor_gira_nao_pega).

obrigatorio(solenoide_partida, nao_liga).
exclui(solenoide_partida, motor_gira_nao_pega).
exclui(solenoide_partida, clique_rapido).

obrigatorio(estator_regulador, luz_bateria).

obrigatorio(falha_ignicao, motor_gira_nao_pega).
exclui(falha_ignicao, cheiro_gasolina).
exclui(falha_ignicao, nao_ouve_bomba).

obrigatorio(bomba_combustivel, motor_gira_nao_pega).

obrigatorio(superaquecimento_oleo, oleo_quente).

obrigatorio(oleo_baixo_pressao, luz_oleo).

obrigatorio(tensionador_comando, barulho_comando).
exclui(tensionador_comando, luz_oleo).

obrigatorio(embreagem_patinando, embreagem_patina).
exclui(embreagem_patinando, nao_liga).

obrigatorio(filtro_ar_obstruido, perda_potencia).
exclui(filtro_ar_obstruido, nao_liga).
exclui(filtro_ar_obstruido, luz_oleo).
exclui(filtro_ar_obstruido, luz_temperatura).
exclui(filtro_ar_obstruido, oleo_quente).

% Freios / pneus / direção
obrigatorio(pastilha_freio_gasta, chiado_freio).
exclui(pastilha_freio_gasta, vibracao_freio).

obrigatorio(disco_freio_empenado, vibracao_freio).

obrigatorio(fluido_freio_baixo, pedal_freio_mole).

obrigatorio(pneu_descalibrado, moto_puxa_lado).

obrigatorio(folga_direcao, folga_guidon).

% Transmissão
obrigatorio(correia_secundaria_frouxa, barulho_transmissao).
obrigatorio(cubo_compensador, tranco_aceleracao).
obrigatorio(eixo_cardan_cruzeta, vibracao_cardan).
obrigatorio(troca_marcha_dura, marcha_nao_entra).
obrigatorio(vazamento_primario, oleo_primario_vazando).

% Elétrica
obrigatorio(fusivel_queimado, circuito_morto).
obrigatorio(kill_switch_ou_chave, corta_no_guidon).
obrigatorio(sensor_ckp, motor_gira_nao_pega).
obrigatorio(sensor_ckp, sem_chispa).
exclui(sensor_ckp, nao_ouve_bomba).
obrigatorio(rele_partida, nao_liga).
obrigatorio(rele_partida, silencio_partida).
exclui(rele_partida, clique_rapido).
exclui(rele_partida, clique_unico).
obrigatorio(massa_ruim, falha_eletrica_intermitente).

% Combustível fino
obrigatorio(filtro_combustivel, falha_aceleracao).
obrigatorio(filtro_combustivel, perda_potencia).
exclui(filtro_combustivel, nao_liga).
obrigatorio(injetor_sujo, motor_falhando).
obrigatorio(tanque_entupido_torneria, falta_combustivel_linha).
obrigatorio(combustivel_contaminado, cheiro_gasolina_estragada).
obrigatorio(regulador_pressao, pressao_combustivel_baixa).

%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%
% Indícios (defeito, sinal, peso)
%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%

indica(bateria_descarregada, nao_liga, 3).
indica(bateria_descarregada, clique_rapido, 3).
indica(bateria_descarregada, luzes_fracas, 2).

indica(solenoide_partida, nao_liga, 3).
indica(solenoide_partida, clique_unico, 3).

indica(estator_regulador, luz_bateria, 3).
indica(estator_regulador, morre_em_marcha, 3).
indica(estator_regulador, luzes_fracas, 2).

indica(falha_ignicao, motor_gira_nao_pega, 3).
indica(falha_ignicao, motor_falhando, 3).
indica(falha_ignicao, falha_aceleracao, 2).
indica(falha_ignicao, perda_potencia, 1).

indica(bomba_combustivel, motor_gira_nao_pega, 3).
indica(bomba_combustivel, nao_ouve_bomba, 3).
indica(bomba_combustivel, morre_em_marcha, 2).
indica(bomba_combustivel, falha_aceleracao, 2).
indica(bomba_combustivel, perda_potencia, 1).

indica(superaquecimento_oleo, oleo_quente, 3).
indica(superaquecimento_oleo, luz_temperatura, 3).
indica(superaquecimento_oleo, vapor_motor, 2).
indica(superaquecimento_oleo, morre_em_marcha, 1).

indica(oleo_baixo_pressao, luz_oleo, 3).
indica(oleo_baixo_pressao, barulho_motor, 3).
indica(oleo_baixo_pressao, perda_potencia, 1).

indica(tensionador_comando, barulho_comando, 3).
indica(tensionador_comando, motor_falhando, 1).

indica(embreagem_patinando, embreagem_patina, 3).
indica(embreagem_patinando, perda_potencia, 2).

indica(filtro_ar_obstruido, perda_potencia, 2).
indica(filtro_ar_obstruido, consumo_alto, 2).
indica(filtro_ar_obstruido, fumaca_preta, 2).
indica(filtro_ar_obstruido, falha_aceleracao, 1).

% Freios / pneus / direção
indica(pastilha_freio_gasta, chiado_freio, 3).
indica(disco_freio_empenado, vibracao_freio, 3).
indica(fluido_freio_baixo, pedal_freio_mole, 3).
indica(fluido_freio_baixo, curso_freio_longo, 2).
indica(pneu_descalibrado, moto_puxa_lado, 3).
indica(pneu_descalibrado, vibracao_velocidade, 2).
indica(folga_direcao, folga_guidon, 3).
indica(folga_direcao, trepidacao_curva, 2).

% Transmissão
indica(correia_secundaria_frouxa, barulho_transmissao, 3).
indica(correia_secundaria_frouxa, estalo_aceleracao, 2).
indica(cubo_compensador, tranco_aceleracao, 3).
indica(cubo_compensador, batida_engate, 2).
indica(eixo_cardan_cruzeta, vibracao_cardan, 3).
indica(eixo_cardan_cruzeta, estalo_marcha, 2).
indica(troca_marcha_dura, marcha_nao_entra, 3).
indica(troca_marcha_dura, tranco_aceleracao, 1).
indica(vazamento_primario, oleo_primario_vazando, 3).

% Elétrica
indica(fusivel_queimado, circuito_morto, 3).
indica(fusivel_queimado, farol_morto, 2).
indica(kill_switch_ou_chave, corta_no_guidon, 3).
indica(kill_switch_ou_chave, liga_e_morre, 2).
indica(sensor_ckp, sem_chispa, 3).
indica(sensor_ckp, motor_gira_nao_pega, 2).
% Só pontua com silêncio na partida (nao_liga é obrigatório, mas sozinho
% não deve rivalizar com bateria/solenoide no caso “a moto não liga”).
indica(rele_partida, silencio_partida, 3).
indica(massa_ruim, falha_eletrica_intermitente, 3).
indica(massa_ruim, luzes_piscando, 2).

% Combustível fino
indica(filtro_combustivel, falha_aceleracao, 3).
indica(filtro_combustivel, perda_potencia, 2).
indica(filtro_combustivel, morre_em_marcha, 2).
indica(injetor_sujo, motor_falhando, 3).
indica(injetor_sujo, consumo_alto, 2).
indica(injetor_sujo, fumaca_preta, 1).
indica(tanque_entupido_torneria, falta_combustivel_linha, 3).
indica(tanque_entupido_torneria, morre_volta_descanso, 2).
indica(combustivel_contaminado, cheiro_gasolina_estragada, 3).
indica(combustivel_contaminado, falha_aceleracao, 2).
indica(combustivel_contaminado, consumo_alto, 1).
indica(regulador_pressao, pressao_combustivel_baixa, 3).
indica(regulador_pressao, motor_gira_nao_pega, 2).
indica(regulador_pressao, falha_aceleracao, 1).

%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%
% Verificações ordenadas
%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%

verificacao(bateria_descarregada, 1, 'Medir a tensão em repouso. Abaixo de 12,4 V, recarregar com carregador adequado à bateria da Harley.').
verificacao(bateria_descarregada, 2, 'Tentar partida auxiliar.').
verificacao(bateria_descarregada, 3, 'Se não sustentar carga, substituir a bateria (comum em Harleys com muitos acessórios elétricos).').

verificacao(solenoide_partida, 1, 'Confirmar que o farol continua forte.').
verificacao(solenoide_partida, 2, 'Ouvir um único clique.').
verificacao(solenoide_partida, 3, 'Verificar solenoide, cabo positivo e motor de arranque.').

verificacao(estator_regulador, 1, 'Com o motor ligado, medir a tensão na bateria.').
verificacao(estator_regulador, 2, 'Abaixo de cerca de 13,5 V, o sistema de carga não está alimentando.').
verificacao(estator_regulador, 3, 'Testar estator e regulador-retificador antes de trocar a bateria de novo.').

verificacao(falha_ignicao, 1, 'Inspecionar velas, bobinas e cabos.').
verificacao(falha_ignicao, 2, 'Verificar se há faísca nos dois cilindros antes de trocar o conjunto.').

verificacao(bomba_combustivel, 1, 'Ao ligar a chave, escutar o zunido da bomba por cerca de dois segundos.').
verificacao(bomba_combustivel, 2, 'Verificar fusível, relé e pressão na linha (modelos EFI).').

verificacao(superaquecimento_oleo, 1, 'Parar a moto e deixar esfriar.').
verificacao(superaquecimento_oleo, 2, 'Conferir nível de óleo, radiador de óleo (se houver), ventoinha e vazamentos.').
verificacao(superaquecimento_oleo, 3, 'Não abrir o cárter quente.').

verificacao(oleo_baixo_pressao, 1, 'Desligar o motor na hora.').
verificacao(oleo_baixo_pressao, 2, 'Conferir o nível na vareta ou janela.').
verificacao(oleo_baixo_pressao, 3, 'Se o nível estiver certo e a luz permanecer, não continuar rodando: a pressão do óleo precisa ser medida.').

verificacao(tensionador_comando, 1, 'Com o motor frio, ouvir o tic-tic na marcha lenta.').
verificacao(tensionador_comando, 2, 'Em motores Twin Cam e similares, inspecionar o tensionador e a corrente do comando em oficina especializada Harley.').

verificacao(embreagem_patinando, 1, 'Verificar folga do cabo ou do atuador.').
verificacao(embreagem_patinando, 2, 'Inspecionar discos e mola da embreagem.').
verificacao(embreagem_patinando, 3, 'Se o giro sobe e a velocidade não acompanha sob carga, não forçar a marcha.').

verificacao(filtro_ar_obstruido, 1, 'Abrir o filtro (muitos modelos Harley usam filtro circular sob a capa lateral).').
verificacao(filtro_ar_obstruido, 2, 'Elemento saturado de óleo ou poeira deve ser limpo ou trocado.').

verificacao(pastilha_freio_gasta, 1, 'Inspecionar a espessura das pastilhas dianteiras e traseiras.').
verificacao(pastilha_freio_gasta, 2, 'Trocar o jogo se estiver no limite ou com desgaste irregular.').

verificacao(disco_freio_empenado, 1, 'Verificar empeno e espessura do disco com relógio comparador.').
verificacao(disco_freio_empenado, 2, 'A vibração só na frenagem separa este caso de problema de roda ou pneu.').

verificacao(fluido_freio_baixo, 1, 'Conferir o nível no reservatório do fluido de freio.').
verificacao(fluido_freio_baixo, 2, 'Procurar vazamento nas mangueiras, pinças e cilindro mestre. Completar com fluido DOT adequado.').

verificacao(pneu_descalibrado, 1, 'Medir a calibragem a frio conforme a placa da Harley.').
verificacao(pneu_descalibrado, 2, 'Inspecionar bolhas, desgaste irregular e deformação; trocar se necessário.').

verificacao(folga_direcao, 1, 'Com a moto no elevador ou cavalete, checar folga axial do rolamento do guidão.').
verificacao(folga_direcao, 2, 'Ajustar ou substituir o conjunto de direção se houver folga ou ruído.').

verificacao(correia_secundaria_frouxa, 1, 'Medir a deflexão da correia (ou folga da corrente) a frio.').
verificacao(correia_secundaria_frouxa, 2, 'Ajustar a tensão ou trocar se houver dentes gastos / desfiamento.').

verificacao(cubo_compensador, 1, 'Ouvir batida/tranco na transmissão primária sob aceleração.').
verificacao(cubo_compensador, 2, 'Inspecionar cubo compensador e amortecedores em oficina Harley.').

verificacao(eixo_cardan_cruzeta, 1, 'Em modelos Touring com cardã, verificar folga e ruído da cruzeta sob carga.').
verificacao(eixo_cardan_cruzeta, 2, 'Substituir cruzeta/juntas se houver folga ou estalo.').

verificacao(troca_marcha_dura, 1, 'Verificar ajuste da embreagem e do cabo/hidráulico antes do câmbio.').
verificacao(troca_marcha_dura, 2, 'Se a marcha não entra com embreagem ok, inspecionar seletor e garfos.').

verificacao(vazamento_primario, 1, 'Localizar o vazamento no cárter primário / tampa / vedação.').
verificacao(vazamento_primario, 2, 'Trocar junta/retentor e completar o óleo do primário com a especificação Harley.').

verificacao(fusivel_queimado, 1, 'Abrir a caixa de fusíveis/disjuntores e inspecionar o circuito afetado.').
verificacao(fusivel_queimado, 2, 'Trocar o fusível pelo amperagem correta e investigar curto se queimar de novo.').

verificacao(kill_switch_ou_chave, 1, 'Testar kill switch, chave de ignição e conectores do guidão.').
verificacao(kill_switch_ou_chave, 2, 'Limpar/substituir o interruptor se a moto cortar ao mexer os cabos.').

verificacao(sensor_ckp, 1, 'Confirmar ausência de faísca com o motor de partida girando.').
verificacao(sensor_ckp, 2, 'Testar o sensor CKP (rotação) e o chicote antes de trocar o módulo.').

verificacao(rele_partida, 1, 'Com a chave ligada, ouvir/medir o relé de partida ao acionar o botão.').
verificacao(rele_partida, 2, 'Trocar o relé ou corrigir alimentação/massa se houver silêncio total.').

verificacao(massa_ruim, 1, 'Inspecionar terminais de massa do motor, chassi e bateria.').
verificacao(massa_ruim, 2, 'Limpar e reapertar; falhas intermitentes e luzes piscando costumam sumir com massa boa.').

verificacao(filtro_combustivel, 1, 'Verificar restrição no filtro de combustível (inline ou na bomba).').
verificacao(filtro_combustivel, 2, 'Substituir o filtro se a moto falhar sob carga e recuperar em marcha leve.').

verificacao(injetor_sujo, 1, 'Observar falha irregular em marcha lenta e sob aceleração.').
verificacao(injetor_sujo, 2, 'Limpar ou testar vazão dos injetores; evitar só “aditivo milagroso” sem diagnóstico.').

verificacao(tanque_entupido_torneria, 1, 'Verificar torneira, tela, respirador do tanque e linhas.').
verificacao(tanque_entupido_torneria, 2, 'Se morre e volta após descanso, priorizar respirador / restrição no tanque.').

verificacao(combustivel_contaminado, 1, 'Drenar amostra do tanque e checar aspecto/cheiro.').
verificacao(combustivel_contaminado, 2, 'Esvaziar, limpar o tanque e reabastecer com combustível fresco.').

verificacao(regulador_pressao, 1, 'Medir a pressão da linha EFI com manômetro adequado.').
verificacao(regulador_pressao, 2, 'Substituir regulador ou corrigir retorno se a pressão estiver fora da faixa Harley.').

%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%
% Inferência
%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%

% Hipótese = [Id, Nome, Gravidade, Confianca, Situacao, Explicacao, Verificacoes]
% (lista aninhada — fácil de ler no Python/pyswip)
% ProximaPergunta = IdDoSinal | []

diagnosticar(Presentes, Ausentes, Hipoteses, ProximaPergunta) :-
    findall(
        C-[Id, Nome, Grav, CRound, Sit, Exp, Vers],
        (
            defeito(Id, Nome, Grav),
            \+ excluido(Id, Presentes),
            confianca(Id, Presentes, C),
            C > 0,
            arredonda2(C, CRound),
            situacao(Id, Presentes, C, Sit),
            sinais_que_pontuaram(Id, Presentes, Exp),
            verificacoes_ordenadas(Id, Vers)
        ),
        Pares
    ),
    keysort(Pares, Asc),
    reverse(Asc, Desc),
    take(3, Desc, Top),
    pares_para_hipoteses(Top, Hipoteses),
    ids_hipoteses(Top, Ids),
    escolher_pergunta(Presentes, Ausentes, Ids, ProximaPergunta).

excluido(Defeito, Presentes) :-
    exclui(Defeito, Sinal),
    memberchk(Sinal, Presentes).

confianca(Defeito, Presentes, C) :-
    findall(W, (indica(Defeito, S, W), memberchk(S, Presentes)), Ws),
    sum_list(Ws, P),
    findall(W2, indica(Defeito, _, W2), Todos),
    sum_list(Todos, T),
    T > 0,
    C is P / T.

arredonda2(C, R) :-
    R is round(C * 100) / 100.

situacao(Defeito, Presentes, C, fechada) :-
    obrigatorios_ok(Defeito, Presentes),
    C >= 0.60, !.
situacao(_, _, _, parcial).

obrigatorios_ok(Defeito, Presentes) :-
    forall(obrigatorio(Defeito, S), memberchk(S, Presentes)).

sinais_que_pontuaram(Defeito, Presentes, Sinais) :-
    findall(S, (indica(Defeito, S, _), memberchk(S, Presentes)), Sinais).

verificacoes_ordenadas(Defeito, Textos) :-
    findall(N-T, verificacao(Defeito, N, T), Pares),
    keysort(Pares, Ordenados),
    findall(T, member(_-T, Ordenados), Textos).

pares_para_hipoteses([], []).
pares_para_hipoteses([_-H|R], [H|T]) :-
    pares_para_hipoteses(R, T).

ids_hipoteses([], []).
ids_hipoteses([_-[Id|_]|R], [Id|T]) :-
    ids_hipoteses(R, T).

take(0, _, []) :- !.
take(_, [], []) :- !.
take(N, [H|T], [H|R]) :-
    N > 0,
    N1 is N - 1,
    take(N1, T, R).

% Próxima pergunta: se a líder já fecha, não pergunta; senão obrigatório desconhecido; senão |Δpeso|.
escolher_pergunta(_, _, [], []) :- !.
escolher_pergunta(Presentes, _Ausentes, [Lider|_Resto], Pergunta) :-
    confianca(Lider, Presentes, C),
    situacao(Lider, Presentes, C, fechada),
    !,
    Pergunta = [].
escolher_pergunta(Presentes, Ausentes, [Lider|Resto], Pergunta) :-
    (   obrigatorio_desconhecido(Lider, Presentes, Ausentes, Obr)
    ->  Pergunta = Obr
    ;   Resto = [Segunda|_]
    ->  (   melhor_desempate(Lider, Segunda, Presentes, Ausentes, Sinal)
        ->  Pergunta = Sinal
        ;   Pergunta = []
        )
    ;   melhor_indicio_desconhecido(Lider, Presentes, Ausentes, Sinal)
    ->  Pergunta = Sinal
    ;   Pergunta = []
    ).

obrigatorio_desconhecido(Defeito, Presentes, Ausentes, Sinal) :-
    obrigatorio(Defeito, Sinal),
    \+ memberchk(Sinal, Presentes),
    \+ memberchk(Sinal, Ausentes).

melhor_desempate(A, B, Presentes, Ausentes, Sinal) :-
    findall(
        Diff-S,
        (
            indica(A, S, Wa),
            indica(B, S, Wb),
            \+ memberchk(S, Presentes),
            \+ memberchk(S, Ausentes),
            Diff is abs(Wa - Wb)
        ),
        ParesAB
    ),
    findall(
        Diff-S,
        (
            indica(A, S, Wa),
            \+ indica(B, S, _),
            \+ memberchk(S, Presentes),
            \+ memberchk(S, Ausentes),
            Diff = Wa
        ),
        ParesA
    ),
    findall(
        Diff-S,
        (
            indica(B, S, Wb),
            \+ indica(A, S, _),
            \+ memberchk(S, Presentes),
            \+ memberchk(S, Ausentes),
            Diff = Wb
        ),
        ParesB
    ),
    append(ParesAB, ParesA, Tmp),
    append(Tmp, ParesB, Todos),
    Todos \= [],
    keysort(Todos, Asc),
    reverse(Asc, [_-Sinal|_]).

melhor_indicio_desconhecido(Defeito, Presentes, Ausentes, Sinal) :-
    findall(
        W-S,
        (
            indica(Defeito, S, W),
            \+ memberchk(S, Presentes),
            \+ memberchk(S, Ausentes)
        ),
        Pares
    ),
    Pares \= [],
    keysort(Pares, Asc),
    reverse(Asc, [_-Sinal|_]).
