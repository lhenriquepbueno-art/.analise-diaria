# 🗺️ Visão Geral da Arquitetura de Produção Final

Este documento descreve a topologia física e lógica de rede, automação de deploys e governança de dados do ecossistema.

```text
┌─────────────────────────────────────────────────────────────┐
│                        GITHUB                               │
│  push main → CI (test+lint+build) → CD (deploy automático) │
└────────────────────────────┬────────────────────────────────┘
                             │ SSH
                             ▼
┌─────────────────────────────────────────────────────────────┐
│                      AWS EC2 (t3.medium)                    │
│                                                             │
│  ┌─────────┐    ┌─────────────┐    ┌──────────────────┐   │
│  │  Nginx  │───▶│  FastAPI    │───▶│  SQLite (data/)  │   │
│  │ :80/443 │    │  :8000      │    │  BacktestDB      │   │
│  └─────────┘    │  + RAG      │    └──────────────────┘   │
│                 │  + LLM      │                             │
│                 └──────┬──────┘    ┌──────────────────┐   │
│                        │           │  Redis (cache)   │   │
│                        ▼           └──────────────────┘   │
│                   OpenAI API                                │
│                   yfinance                                  │
└─────────────────────────┬───────────────────────────────────┘
                          │ backup diário
                          ▼
                   ┌─────────────┐
                   │  AWS S3     │
                   │  (backups)  │
                   └─────────────┘
```

### Componentes Chave da Infraestrutura

1. **GitHub Actions (CI/CD):** Garante qualidade de software por meio de checagens estáticas (Linter Ruff), testes unitários com Mocks via `pytest`, compilação da imagem Docker e envio dos gatilhos remotos por tunelamento SSH estável.
2. **Nginx Reverse Proxy:** Atua na borda como a primeira barreira de defesa contra requisições maliciosas. Gerencia a terminação TLS/SSL dos certificados da Let's Encrypt e impõe limites rígidos de taxa de requisição (*Rate Limiting*) para proteger os endpoints da API.
3. **FastAPI Engine:** Centraliza a lógica quântica (indicadores matemáticos via `ta` e `pandas`) com o enriquecimento semântico vetorial (RAG via FAISS local) e orquestração de inferência em baixa latência junto aos modelos da OpenAI.
4. **Armazenamento e Resiliência (SQLite + Redis + S3):** 
   - O **Redis** atua como camada volátil em memória para caches de cotações frequentes e controle de sessões.
   - O **SQLite** na pasta persistente `/data` registra as métricas transacionais de ordens simuladas, logs de acurácia e séries históricas de backtests.
   - O **AWS S3** garante a segurança contra desastres por meio de rotinas de backup comprimidas e automatizadas em background via Cron Jobs.
