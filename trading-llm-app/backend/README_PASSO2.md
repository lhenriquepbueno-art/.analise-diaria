# Guia de Execução — Passo 2 (RAG + Base de Conhecimento + App Mobile)

Siga a sequência abaixo para indexar a base vetorial, iniciar a API do backend e rodar o app no celular:

## ── BACKEND ──────────────────────────────────────────────

### 1. Instalar dependências
```bash
pip install -r requirements.txt
```

### 2. Indexar a base de conhecimento (só precisa rodar uma vez)
Este comando lê os arquivos texto da pasta `raw`, processa os chunks e cria os vetores do FAISS localmente:
```bash
python -m scripts.build_knowledge_base
```

### 3. Subir a API
```bash
uvicorn app.main:app --reload --port 8000
```

---

## ── MOBILE ───────────────────────────────────────────────

Abra uma nova janela do terminal, entre na pasta do aplicativo e execute:

```bash
cd mobile
```

### 4. Instalar dependências
```bash
npm install
```

### 5. Rodar no Expo
```bash
npx expo start
```
* **No Celular:** Instale o aplicativo **Expo Go** (disponível na Google Play Store / App Store) e escaneie o QR Code exibido no terminal.
* **No Computador:** Pressione a tecla **'w'** dentro do terminal para renderizar a interface e testar diretamente em um navegador web.
