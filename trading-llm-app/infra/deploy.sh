#!/bin/bash
# infra/deploy.sh — Deploy manual na EC2 (sem CI/CD)
set -euo pipefail

# ── Configurações ─────────────────────────────────────────────────────────────
EC2_USER="ubuntu"
EC2_HOST="$1"          # ./deploy.sh 54.123.45.67
APP_DIR="/home/ubuntu/app"
COMPOSE_DIR="$APP_DIR/infra"

echo "🚀 Iniciando deploy em $EC2_HOST..."

# ── Copia .env para o servidor ────────────────────────────────────────────────
echo "📤 Copiando variáveis de ambiente..."
scp backend/.env $EC2_USER@$EC2_HOST:$APP_DIR/backend/.env

# ── Comandos remotos ──────────────────────────────────────────────────────────
ssh $EC2_USER@$EC2_HOST << 'ENDSSH'
  set -e
  cd ~/app

  echo "🔄 Atualizando código..."
  git pull origin main

  echo "🏗️ Fazendo build da imagem..."
  cd backend
  docker build -t trading-llm-api:latest .
  cd ..

  echo "🚀 Reiniciando containers..."
  cd infra
  docker-compose up -d --build

  echo "⏳ Aguardando serviços subirem..."
  sleep 20

  echo "🔍 Verificando health check..."
  curl -f http://localhost:8000/health

  echo "📊 Status dos containers:"
  docker-compose ps

  echo "✅ Deploy concluído com sucesso!"
ENDSSH

echo "🎉 Aplicação no ar em: https://$EC2_HOST"
