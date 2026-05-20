# Monitor Ambiental — Redes de Computadores

Projeto 1 da disciplina CIC0124 - Redes de Computadores (UnB, 2026/1).

## Descrição

Plataforma de monitoramento ambiental em tempo real com sensores simulados que enviam leituras de temperatura e umidade a um servidor central via TCP e UDP. Os dados são persistidos em SQLite e visualizados em um painel web.

## Funcionalidades

- Comunicação TCP (porta 9000) e UDP (porta 9001)
- Autenticação por token por sensor
- Alertas automáticos (temperatura > 35°C, umidade > 80%)
- API REST com Flask (porta 8080)
- Painel web com atualização automática
- Medição de RTT e throughput
- Logs em arquivo (`server.log`)

## Como executar

```bash
# Instalar dependências
pip install flask flask-cors

# Iniciar o servidor
cd server
python server.py

# Em outro terminal, iniciar o sensor
cd client
python sensor_client.py

# Acessar o painel
# Abrir dashboard/index.html no navegador
```

## Estrutura

```
server/         # Servidor TCP + UDP + HTTP (Flask)
client/         # Simulador de sensor
dashboard/      # Painel web (HTML/JS)
protocol.md     # Documentação do protocolo de aplicação
```

## Autora

Leticia Pimentel Garcia — Universidade de Brasília
