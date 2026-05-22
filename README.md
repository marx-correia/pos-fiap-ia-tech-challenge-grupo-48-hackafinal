# Hackaton Fase 5 - Grupo 48
## Integrantes do Grupo 48
Marx Engels Antunes Correia
marx.correia@solutis.com.br
``RM: 366404``

Moacir Maciel Neto
moacir.neto@solutis.com.br
``RM: 366374``

Kaliston Silvanio de Sousa
kaliston.sousa@solutis.com.br
``RM: 366377``

## Visão Geral

O FIAP Secure Systems AI é uma plataforma distribuída baseada em microsserviços para análise automatizada de diagramas arquiteturais utilizando Inteligência Artificial multimodal.

A solução permite:

- Upload de diagramas arquiteturais
- Processamento assíncrono via mensageria
- OCR automático
- Análise de imagem utilizando LLM multimodal
- Geração automatizada de relatórios técnicos estruturados
- Exposição de relatórios via API REST

A aplicação foi construída como MVP para um cenário de Hackathon acadêmico utilizando arquitetura distribuída moderna.

---

# Objetivo do Projeto

O objetivo principal do projeto é permitir que diagramas arquiteturais sejam enviados para análise automatizada utilizando IA.

A plataforma realiza:

1. Upload do diagrama
2. Enfileiramento da solicitação
3. OCR da imagem
4. Análise visual do diagrama
5. Identificação de componentes arquiteturais
6. Identificação de riscos
7. Geração de recomendações técnicas
8. Disponibilização do relatório via API

---

# Arquitetura da Solução

```text
Upload Service
       ↓
RabbitMQ
       ↓
AI Processing Service
       ↓
OCR + LLaVA + Llama3.2
       ↓
JSON Estruturado
       ↓
Report Service
```

---

# Tecnologias Utilizadas

## Backend

- Python 3.12
- FastAPI
- Uvicorn

## IA

- Ollama
- LLaVA
- Llama 3.2

## OCR

- Tesseract OCR
- pytesseract

## Mensageria

- RabbitMQ
- aio-pika

## Containers

- Docker
- Docker Compose

## Gerenciamento de Dependências

- UV

---

# Estrutura do Projeto

```text
.
├── docker-compose.yml
├── storage/
└── services/
    ├── upload-service/
    ├── ai-processing-service/
    └── report-service/
```

---

# Pré-Requisitos

Antes de executar o projeto é necessário possuir:

## Linux / Ubuntu recomendado

Também compatível com:

- Windows + WSL2
- macOS

## Dependências obrigatórias

- Docker
- Docker Compose

Verificar instalação:

```bash
sudo docker --version
sudo docker compose version
```

---

# Como Executar o Projeto

## 1. Clonar o projeto

```bash
git clone <repositorio>
```

## 2. Acessar diretório

```bash
cd hackaton-grupo-48
```

## 3. Subir ambiente

```bash
sudo docker compose up --build
```

---

# O que acontecerá na primeira execução

Durante a primeira execução:

- O container do Ollama será iniciado
- O modelo LLaVA será baixado automaticamente
- O modelo Llama 3.2 será baixado automaticamente

Isso pode levar alguns minutos dependendo da internet.

---

# Validar Containers

```bash
sudo docker ps
```

Containers esperados:

```text
rabbitmq
ollama
upload-service
ai-processing-service
report-service
```

---

# URLs dos Serviços

## Upload Service

Swagger:

```text
http://localhost:8000/docs
```

Health Check:

```text
http://localhost:8000/health
```

---

## Report Service

Swagger:

```text
http://localhost:8002/docs
```

Health Check:

```text
http://localhost:8002/health
```

---

## RabbitMQ Management

```text
http://localhost:15672
```

Usuário:

```text
guest
```

Senha:

```text
guest
```

---

# Como Utilizar os Endpoints

# 1. Enviar Arquivo para Análise

## Endpoint

```http
POST /api/v1/analysis
```

## Exemplo via curl

```bash
curl -X POST \
  'http://localhost:8000/api/v1/analysis' \
  -F 'file=@diagrama.png'
```

## Exemplo de upload via Swagger

```bash
Abra:
http://localhost:8000/docs

Endpoint:
POST /api/v1/analysis

Clique em:
Try it out.

Selecione:
samples/app-monolito.png

Execute.
```

## Resposta esperada

```json
{
  "analysis_id": "uuid",
  "status": "Processando"
}
```

---

# 2. Consultar Relatório

## Endpoint

```http
GET /reports/{analysis_id}
```

## Exemplo via curl

```bash
curl http://localhost:8002/reports/uuid
```

## Exemplo de report via Swagger

```bash
Abra:
http://localhost:8002/docs

Endpoint:
GET /reports/v1/{analysis_id}

Clique em:
Try it out.

Preencha parâmetro:
{analysis_id} = valor uuid retornado no endpoint de upload

Execute.
```

---

# Exemplo de Relatório

```json
{
  "summary": "Arquitetura baseada em microsserviços",
  "components": [
    "RabbitMQ",
    "API Gateway",
    "PostgreSQL"
  ],
  "integrations": [
    "Mensageria assíncrona"
  ],
  "risks": [
    "Single point of failure"
  ],
  "recommendations": [
    "Adicionar redundância",
    "Separar banco por serviço"
  ]
}

Obs.: As imagens carregadas levam alguns minutos para serem processadas pelo LLM. É necessário aguardar esse processamento para ter acesso ao relatório.
```