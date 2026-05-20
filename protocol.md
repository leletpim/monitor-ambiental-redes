# Protocolo de Aplicação — Monitor Ambiental

## Visão Geral

O protocolo define a comunicação entre sensores ambientais simulados e um servidor central de monitoramento. Os sensores enviam leituras periódicas de temperatura e umidade ao servidor, que valida, persiste e responde com confirmação. O servidor também expõe uma API HTTP para consulta dos dados por um painel web.

## Arquitetura

- **Modelo:** cliente-servidor
- **Clientes:** sensores simulados (`sensor_client.py`)
- **Servidor:** servidor central (`server.py`)
- **Banco de dados:** SQLite (`sensor_data.db`)
- **Interface web:** painel HTML (`dashboard/index.html`)

### Portas utilizadas

| Porta | Protocolo |                         Função                          |
|-------|-----------|---------------------------------------------------------|
| 9000  | TCP       |          Recebimento de leituras dos sensores           |
| 9001  | UDP       | Recebimento de leituras dos sensores (modo alternativo) |
| 8080  | HTTP/TCP  |               API REST para o painel web                |

## Formato das Mensagens

### Requisição — sensor para servidor (TCP e UDP)

Mensagem em JSON, codificada em UTF-8.

```json
{
  "sensor_id": "sensor_01",
  "type": "temperature",
  "value": 23.5,
  "unit": "C",
  "timestamp": "2026-05-19T10:00:00.000000",
  "token": "token123"
}
```

| Campo     | Tipo   | Descricao                                    |
|-----------|--------|----------------------------------------------|
| sensor_id | string | Identificador unico do sensor                |
| type      | string | Tipo de leitura: temperature ou humidity     |
| value     | float  | Valor numerico da leitura                    |
| unit      | string | Unidade: C (Celsius) ou % (umidade)          |
| timestamp | string | Data e hora do envio (formato ISO 8601)      |
| token     | string | Token de autenticacao do sensor              |

### Resposta — sucesso (servidor para sensor)

```json
{
  "status": "success",
  "rtt_echo": "2026-05-19T10:00:00.000000"
}
```

| Campo    | Tipo   | Descricao                                           |
|----------|--------|-----------------------------------------------------|
| status   | string | "success" indica que a leitura foi aceita e salva   |
| rtt_echo | string | Timestamp original enviado pelo sensor (para RTT)   |

### Resposta — erro de autenticacao (servidor para sensor)

```json
{
  "status": "error",
  "message": "token invalido"
}
```

### Resposta — erro de formato (servidor para sensor)

```json
{
  "status": "error",
  "message": "Expecting value: line 1 column 1 (char 0)"
}
```

## Fluxo de Comunicacao

### TCP

```
Sensor                          Servidor
  |                                |
  |--- TCP SYN ------------------->|
  |<-- TCP SYN-ACK ----------------|
  |--- TCP ACK ------------------->|  (handshake 3-way)
  |                                |
  |--- JSON (leitura + token) ---->|
  |                                |--- valida token
  |                                |--- salva no SQLite
  |                                |--- verifica limites de alerta
  |<-- JSON (status + rtt_echo) ---|
  |                                |
  |--- TCP FIN ------------------->|
  |<-- TCP FIN-ACK ----------------|  (encerramento)
```

### UDP

```
Sensor                          Servidor
  |                                |
  |--- JSON (leitura + token) ---->|  (sem conexao previa)
  |                                |--- valida token
  |                                |--- salva no SQLite
  |                                |--- verifica limites de alerta
  |<-- JSON (status + rtt_echo) ---|
```

### HTTP (painel web para servidor)

```
Dashboard                       Servidor
  |                                |
  |--- GET /readings HTTP/1.1 ---->|
  |<-- 200 OK + JSON array --------|
  |                                |
  |--- GET /alerts HTTP/1.1 ------>|
  |<-- 200 OK + JSON array --------|
```

## Endpoints HTTP

### GET /readings

Retorna as ultimas 50 leituras salvas, ordenadas por timestamp decrescente.

Resposta:
```json
[
  {
    "id": 1,
    "sensor_id": "sensor_01",
    "type": "temperature",
    "value": 23.5,
    "unit": "C",
    "timestamp": "2026-05-19 10:00:00.000000"
  }
]
```

### GET /alerts

Retorna os ultimos 20 alertas gerados, ordenados por timestamp decrescente.

Resposta:
```json
[
  {
    "id": 1,
    "sensor_id": "sensor_01",
    "type": "temperature",
    "value": 37.2,
    "message": "Temperatura alta: 37.2 (limite: 35.0)",
    "timestamp": "2026-05-19 10:00:00.000000"
  }
]
```

## Autenticacao

Cada sensor possui um token fixo registrado no servidor. A cada mensagem recebida (TCP ou UDP), o servidor consulta a tabela `users` no SQLite e verifica se o par (sensor_id, token) existe. Se o token for invalido ou ausente, o servidor responde com "status": "error" e descarta a leitura.

O registro de sensores e feito na inicializacao do servidor via `register_sensor(sensor_id, token)`.

## Alertas Automaticos

O servidor verifica os valores recebidos contra os seguintes limites:

| Tipo        | Limite | Unidade |
|-------------|--------|---------|
| temperature | > 35.0 | C       |
| humidity    | > 80.0 | %       |

Quando um valor ultrapassa o limite, o servidor gera uma mensagem em portugues, persiste o alerta na tabela `alerts` do SQLite e imprime no terminal.

## Medicao de RTT

O cliente registra o tempo imediatamente antes de iniciar a conexao (TCP) ou o envio (UDP), e calcula o RTT apos receber a resposta:

```python
t_start = time.time()
# envia mensagem e aguarda resposta
rtt = (time.time() - t_start) * 1000  # em milissegundos
```

O campo `rtt_echo` na resposta contem o timestamp original enviado pelo sensor, permitindo correlacionar o instante de envio com a resposta do servidor.

## Comparacao TCP vs UDP

| Caracteristica     | TCP (porta 9000)          | UDP (porta 9001)          |
|--------------------|---------------------------|---------------------------|
| Conexao            | Orientado a conexao       | Sem conexao               |
| Confiabilidade     | Garantida (retransmissao) | Nao garantida             |
| Ordenacao          | Garantida                 | Nao garantida             |
| Handshake          | 3-way handshake           | Nenhum                    |
| RTT tipico (local) | 8-13 ms                   | 5-9 ms                    |
| Overhead           | Maior                     | Menor                     |
