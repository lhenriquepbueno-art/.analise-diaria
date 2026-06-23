# Trading LLM MVP - Como Rodar

Siga os passos abaixo para executar a aplicação localmente:

### 1. Entre na pasta do projeto
```bash
cd trading-llm-mvp
```

### 2. Configure as variáveis de ambiente
Crie ou edite o seu arquivo `.env` incluindo a sua chave da OpenAI:
```bash
OPENAI_API_KEY=sk-sua-chave-aqui
APP_ENV=development
APP_PORT=8000
```

### 3. Instalação Local (Sem Docker)

**Instale as dependências:**
```bash
pip install -r requirements.txt
```

**Rode a API:**
```bash
uvicorn app.main:app --reload --port 8000
```

---

### 4. Execução com Docker

Caso prefira rodar o ambiente em um container isolado:
```bash
docker-compose up --build
```

---

### 5. Como Testar a API

Você pode testar o endpoint principal executando o seguinte comando `curl` no seu terminal:

```bash
curl -X POST http://localhost:8000/api/v1/analysis \
  -H "Content-Type: application/json" \
  -d '{"ticker": "BRL=X", "interval": "5m"}'
```

### 6. Exemplo de Resposta de Sucesso (JSON)

```json
{
  "status": "success",
  "market_snapshot": {
    "ticker": "BRL=X",
    "current_price": 5.1823,
    "timestamp": "2026-06-22T07:30:00",
    "ema_9": 5.1801,
    "ema_21": 5.1765,
    "rsi": 58.4,
    "macd": 0.0021,
    "macd_signal": 0.0014,
    "bb_upper": 5.2100,
    "bb_lower": 5.1500,
    "bb_mid": 5.1800,
    "support": [5.1550, 5.1620, 5.1700],
    "resistance": [5.1900, 5.2050, 5.2200],
    "trend": "ALTA"
  },
  "analysis": "## 📊 Análise de Mercado — BRL=X\n\n### 🔍 Contexto Atual\n...",
  "disclaimer": "⚠️ Esta análise é gerada por IA e NÃO constitui recomendação de investimento. Opere com responsabilidade."
}
```
