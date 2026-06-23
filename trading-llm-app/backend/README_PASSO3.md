# Guia de Operação — Passo 3 (Fine-tuning + Backtesting + Acurácia)

Siga os comandos abaixo para executar simulações históricas, auditar as predições de IA e gerenciar o ciclo de auto-aprendizado (fine-tuning):

## ── BACKEND ──────────────────────────────────────────────

### 1. Instalar as novas dependências quânticas e analíticas
```bash
pip install -r requirements.txt
```

### 2. Iniciar a API Backend
O banco de dados SQLite (`data/trading.db`) e suas respectivas tabelas relacionais serão provisionados automaticamente no momento do startup:
```bash
uvicorn app.main:app --reload --port 8000
```

### 3. Executar o Backtest de Estratégia via CLI
Roda a simulação matemática baseada em EMAs + RSI + MACD com gerenciamento de risco dinâmico e exibe o relatório estruturado no terminal:
```bash
python -m scripts.run_backtest \
  --ticker BRL=X \
  --interval 1h \
  --start 2024-01-01 \
  --end 2024-12-31 \
  --capital 10000 \
  --risk 1.0
```

### 4. Disparar Avaliação de Acurácia em Background
Faz o download dos dados reais subsequentes do mercado financeiro e julga as predições passadas geradas pelo LLM (`WIN`, `LOSS` ou `NEUTRAL`):
```bash
curl -X POST http://localhost:8000/api/v1/accuracy/evaluate
```

### 5. Consultar Métricas Globais de Acurácia do Modelo
Retorna a taxa de acerto direcional, percentual de alvos atingidos e estatísticas de confiança:
```bash
curl http://localhost:8000/api/v1/accuracy/BRL=X
```

### 6. Exportar e Preparar Dataset para Fine-Tuning
Filtra as análises altamente vitoriosas do banco de dados e as formata no padrão estruturado da OpenAI (`prompt -> completion`):
```bash
curl -X POST http://localhost:8000/api/v1/finetune/prepare
```

### 7. Iniciar Job de Fine-Tuning na OpenAI
Faz o upload do dataset validado e submete um treinamento customizado para o modelo base `gpt-4o-mini`:
```bash
curl -X POST http://localhost:8000/api/v1/finetune/start
```

---

## ── AUTOMOÇÃO DE BACKUP (CRON JOB) ───────────────────────

Para garantir que o backup rode de forma 100% automática todas as madrugadas (às 2h da manhã) no servidor AWS, adicione o comando abaixo no agendador de tarefas do Linux da sua instância EC2:

1. Abra o editor do crontab no terminal da EC2:
```bash
crontab -e
```

2. Cole a linha abaixo ao final do arquivo e salve:
```bash
0 2 * * * /home/ubuntu/app/infra/backup.sh >> /var/log/backup.log 2>&1
```
*Nota: Ajustamos o caminho para `/infra/backup.sh` para coincidir com a pasta onde salvamos o script no passo anterior!*
