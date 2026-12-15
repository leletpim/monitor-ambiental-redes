# Roteiro de Apresentação — Projeto 1: Monitor Ambiental

**Disciplina:** CIC0124 — Redes de Computadores  
**Grupo:** Leticia Pimentel Garcia e Isadora Berninger  
**Duração estimada:** 8–10 minutos

---

## Divisão de papéis

| Parte | Responsável | Tela compartilhada |
|---|---|---|
| Introdução e arquitetura | Isadora | Diagrama / repositório GitHub |
| Protocolo e banco de dados | Isadora | VS Code — protocol.md e database.py |
| Demonstração do servidor | Leticia | Terminal com servidor rodando |
| Demonstração do sensor (TCP e UDP) | Leticia | Terminal com sensor + dashboard |
| Alertas e logs | Leticia | Terminal + server.log |
| Wireshark | Isadora | Wireshark aberto |
| Métricas e throughput | Isadora | Navegador — /metrics |
| Conclusão | Ambas | GitHub |

---

## Roteiro detalhado

---

### PARTE 1 — Introdução (Isadora fala, ~1 min)

> **Isadora:**
> "Olá, somos Leticia e Isadora, alunas de Redes de Computadores da UnB. Vamos apresentar o Projeto 1: uma plataforma de monitoramento ambiental em tempo real usando comunicação em rede.
>
> O sistema simula sensores que enviam leituras de temperatura e umidade para um servidor central. O servidor valida, persiste os dados e gera alertas quando os valores ultrapassam limites. Um painel web exibe tudo em tempo real.
>
> Usamos Python com sockets TCP e UDP, Flask para a API HTTP, SQLite como banco de dados e HTML puro no dashboard.
>
> O código está disponível no GitHub em: github.com/leletpim/monitor-ambiental-redes"

*[Mostrar o repositório GitHub na tela]*

---

### PARTE 2 — Arquitetura e Protocolo (Isadora fala, ~1,5 min)

> **Isadora:**
> "A arquitetura segue o modelo cliente-servidor. Temos três componentes principais: o sensor simulado, o servidor central e o painel web.
>
> O servidor escuta em três portas: porta 9000 para TCP, porta 9001 para UDP, e porta 8080 para a API HTTP.
>
> Vou abrir o arquivo protocol.md que documenta o nosso protocolo de aplicação."

*[Abrir protocol.md no VS Code]*

> **Isadora:**
> "As mensagens são JSON em UTF-8. Cada leitura contém o ID do sensor, o tipo — temperatura ou umidade —, o valor, a unidade, o timestamp e o token de autenticação.
>
> O servidor responde com status 'success' e um campo rtt_echo, que é o timestamp original enviado pelo sensor — isso permite calcular o RTT no cliente.
>
> Para TCP, há o handshake de três vias antes de cada envio. Para UDP, o datagrama vai direto, sem conexão prévia.
>
> Vou mostrar também o banco de dados, que tem três tabelas: readings para as leituras, alerts para os alertas e users para autenticação por token."

*[Abrir database.py no VS Code, mostrar as três tabelas]*

---

### PARTE 3 — Inicializando o servidor (Leticia fala, ~1 min)

> **Leticia:**
> "Agora vou iniciar o servidor. Abrindo o terminal na pasta server."

*[Abrir terminal, navegar até a pasta server]*

```
cd server
python server.py
```

> **Leticia:**
> "O servidor inicializou três serviços em paralelo usando threads: o servidor TCP na porta 9000, o UDP na porta 9001, e o HTTP do Flask na porta 8080.
>
> Cada conexão TCP recebe uma thread dedicada, permitindo atender múltiplos sensores ao mesmo tempo. O servidor UDP também dispara uma thread por pacote recebido."

*[Mostrar o terminal com as mensagens: "TCP server listening on port 9000", "UDP server listening on port 9001"]*

---

### PARTE 4 — Sensor enviando leituras TCP e UDP (Leticia fala, ~1,5 min)

> **Leticia:**
> "Agora vou iniciar o sensor simulado em outro terminal."

*[Abrir segundo terminal, navegar até a pasta client]*

```
cd client
python sensor_client.py
```

> **Leticia:**
> "O sensor alterna entre TCP e UDP a cada ciclo. Nos ciclos pares, usa TCP — você pode ver o RTT de cada envio impresso aqui, em torno de 10 milissegundos. Nos ciclos ímpares, usa UDP — o RTT é menor, por volta de 7 milissegundos, porque não há handshake.
>
> Cada leitura contém temperatura entre 20 e 30 graus, e umidade entre 40 e 60 por cento, geradas com valores aleatórios para simular um sensor real.
>
> Agora vou abrir o painel web no navegador."

*[Abrir o arquivo dashboard/index.html no navegador]*

> **Leticia:**
> "O dashboard consulta a API a cada 5 segundos. As leituras de temperatura aparecem em laranja e as de umidade em azul. Podemos ver as leituras chegando em tempo real."

---

### PARTE 5 — Alertas e logs (Leticia fala, ~1 min)

> **Leticia:**
> "Para demonstrar os alertas, vou modificar temporariamente o sensor para enviar uma temperatura acima de 35 graus, que é o limite configurado."

*[No sensor_client.py, mudar `random.uniform(20, 30)` para `random.uniform(36, 38)` momentaneamente — ou simplesmente explicar e mostrar um alerta já existente no dashboard]*

> **Leticia:**
> "Quando o valor ultrapassa o limite, o servidor gera um alerta em português, salva na tabela alerts e imprime no terminal. No painel, o alerta aparece em vermelho na seção de alertas.
>
> O servidor também registra tudo em arquivo de log. Vou mostrar o server.log."

*[Abrir novo terminal e mostrar o log]*

```
Get-Content server\server.log
```

> **Leticia:**
> "Cada linha tem o timestamp, o protocolo usado — TCP ou UDP —, o ID do sensor, e o valor registrado. Os alertas aparecem com o prefixo WARNING."

---

### PARTE 6 — Análise com Wireshark (Isadora fala, ~2 min)

> **Isadora:**
> "Agora vou mostrar as capturas no Wireshark, que fizemos durante a execução do sistema para analisar os pacotes na camada de transporte."

*[Abrir Wireshark com captura salva, ou iniciar uma nova captura na interface Loopback]*

**Filtro TCP:**
> **Isadora:**
> "Com o filtro tcp.port == 9000, conseguimos ver claramente o handshake de três vias para cada leitura enviada via TCP: primeiro o SYN do cliente, depois o SYN-ACK do servidor, e por fim o ACK do cliente — só depois disso os dados são enviados.
>
> Você pode ver o segmento PSH-ACK com o JSON da leitura, a resposta do servidor, e em seguida o encerramento com FIN. Cada leitura TCP gera aproximadamente 7 segmentos trocados."

*[Clicar em um pacote PSH-ACK e mostrar o payload JSON no painel inferior do Wireshark]*

**Filtro UDP:**
> **Isadora:**
> "Trocando para o filtro udp.port == 9001, a diferença é imediata: apenas dois datagramas por leitura. Sem handshake, sem confirmações, sem encerramento formal. O datagrama vai direto com o JSON e o servidor responde.
>
> Isso explica o RTT menor do UDP — não há overhead de conexão."

**Filtro HTTP:**
> **Isadora:**
> "Por fim, com tcp.port == 8080, vemos as requisições HTTP do dashboard. O GET /readings aparece a cada 5 segundos, e o servidor responde com 200 OK e o array JSON de leituras."

*[Mostrar o pacote HTTP com o corpo JSON no Wireshark]*

---

### PARTE 7 — Métricas de throughput (Isadora fala, ~45 seg)

> **Isadora:**
> "O servidor também expõe um endpoint de métricas em /metrics. Vou acessar no navegador."

*[Abrir navegador em http://localhost:8080/metrics]*

> **Isadora:**
> "Aqui temos o total de bytes recebidos, o número de mensagens processadas, o throughput em bytes por segundo calculado desde a inicialização do servidor, e o tempo de uptime.
>
> Esses contadores são atualizados a cada mensagem recebida, protegidos por um lock de thread para evitar condições de corrida."

---

### PARTE 8 — Conclusão (Ambas falam, ~45 seg)

> **Leticia:**
> "O projeto implementou com sucesso comunicação em rede usando TCP e UDP com sockets Python, autenticação por token, persistência em SQLite, alertas automáticos, API REST com Flask e monitoramento em tempo real no painel web."

> **Isadora:**
> "A comparação entre TCP e UDP mostrou na prática a diferença de overhead: o TCP oferece confiabilidade com custo de latência maior, enquanto o UDP é mais rápido mas sem garantias. Para um sistema de monitoramento ambiental real, TCP seria a escolha mais segura.
>
> O código completo está no GitHub em github.com/leletpim/monitor-ambiental-redes. Obrigada."

---

## Checklist antes de gravar

- [ ] Servidor rodando sem erros no terminal
- [ ] Banco de dados limpo (ou com poucos registros para ficar legível no dashboard)
- [ ] Dashboard abrindo e mostrando leituras
- [ ] Wireshark aberto na interface Loopback com captura pronta
- [ ] server.log com entradas visíveis
- [ ] Navegador abrindo http://localhost:8080/metrics
- [ ] GitHub aberto no navegador
- [ ] Microfone testado
- [ ] Resolução de tela adequada para gravação (1080p recomendado)

## Dica de gravação

Use o OBS Studio (gratuito) ou pressione **Win + G** para abrir a barra de jogos do Windows e gravar a tela. Grave em janela cheia ou capture apenas a tela principal. Edite apenas para cortar silêncios longos — não é necessário edição elaborada.
