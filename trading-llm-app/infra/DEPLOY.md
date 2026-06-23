# 🏁 Guia de Deploy e Orquestração de Produção (AWS + CI/CD)

Siga a sequência abaixo para provisionar a infraestrutura, configurar o SSL, realizar a primeira execução e validar a automação pelo GitHub Actions:

## ── 1. INFRAESTRUTURA (Apenas na primeira execução) ───────────────────

Navegue até a pasta do Terraform na sua máquina local para provisionar os servidores:
```bash
cd infra/terraform
terraform init
terraform plan
terraform apply
```
*Guarde o endereço de IP público retornado ao final do processo:* `instance_public_ip = "54.XXX.XXX.XXX"`

---

## ── 2. CONFIGURAÇÃO INICIAL DA INSTÂNCIA EC2 ──────────────────────────

Acesse o servidor via SSH utilizando a sua chave privada `.pem`:
```bash
ssh ubuntu@54.XXX.XXX.XXX
```

**Dentro do terminal da instância EC2 da AWS, execute:**
```bash
cd ~/app
cp backend/.env.example backend/.env
nano backend/.env          # Insira as chaves reais de Produção (OpenAI, AWS, etc)
```

**Geração do Certificado SSL Seguro (Let's Encrypt):**
```bash
sudo certbot certonly --standalone \
  -d api.seu-dominio.com \
  --non-interactive --agree-tos \
  -m seu@email.com

# Copia as chaves criptográficas para o volume lido pelo container do Nginx
sudo cp /etc/letsencrypt/live/api.seu-dominio.com/fullchain.pem ~/app/infra/nginx/certs/
sudo cp /etc/letsencrypt/live/api.seu-dominio.com/privkey.pem ~/app/infra/nginx/certs/
```

---

## ── 3. PRIMEIRO DEPLOY (Subida Manual Inicial) ────────────────────────

Inicie a esteira multi-container localmente na nuvem:
```bash
cd ~/app/infra
docker-compose up -d --build

# Validação de integridade e saúde da aplicação
docker-compose ps
curl https://api.seu-dominio.com/health
```

---

## ── 4. ATIVAÇÃO DA ESTEIRA DE CI/CD (GitHub Secrets) ─────────────────

Para habilitar o deploy automático a cada commit na branch `main`, configure as chaves secretas no painel do seu repositório no GitHub (**Settings ➔ Secrets and Variables ➔ Actions ➔ New repository secret**):

*   `AWS_ACCESS_KEY_ID`: Sua chave de acesso IAM
*   `AWS_SECRET_ACCESS_KEY`: Sua chave secreta IAM
*   `AWS_ACCOUNT_ID`: ID numérico da sua conta na console AWS
*   `EC2_HOST`: O IP público anotado (`54.XXX.XXX.XXX`)
*   `EC2_SSH_KEY`: Todo o conteúdo em texto do seu arquivo de chave privada `.pem`
*   `OPENAI_API_KEY_TEST`: Chave OpenAI usada isoladamente na etapa de testes unitários
*   `SLACK_WEBHOOK`: URL do Webhook para alertas no canal do Slack (Opcional)

---

## ── 5. MONITORAMENTO E AUDITORIA DA API ───────────────────────────────

**Acompanhamento de telemetria e fluxos no servidor:**
```bash
docker-compose logs -f api     # Logs do FastAPI em tempo real
docker stats                  # Consumo de CPU/RAM de cada container
```

**Inspeção de endpoints de produção:**
```bash
curl https://api.seu-dominio.com/health
curl https://api.seu-dominio.com/api/v1/backtest/history
curl https://api.seu-dominio.com/api/v1/accuracy/BRL=X
```
