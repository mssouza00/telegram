# Telegram Price Monitor Bot 🚀

Este é um bot do Telegram enxuto e funcional para monitorar preços de produtos na **Amazon** e **Mercado Livre**. Ele verifica os preços periodicamente e envia um alerta quando o valor alvo é atingido.

## ✨ Funcionalidades

- Cadastro de produtos via comandos no Telegram.
- Monitoramento automático em background (padrão: 2 horas).
- Verificação imediata sob demanda.
- Persistência de dados com SQLite.
- Estrutura modular para fácil expansão.

## 🛠️ Comandos do Bot

- `/start` - Inicia o bot e captura seu Chat ID.
- `/adicionar <nome> <valor>` - Adiciona um produto para monitorar (Ex: `/adicionar Nescau 30`).
- `/listar` - Lista todos os seus produtos monitorados.
- `/remover <id>` - Remove um produto pelo ID (veja o ID no `/listar`).
- `/verificar` - Executa uma checagem de preços agora mesmo.
- `/intervalo <horas>` - Ajusta a frequência de verificação automática.
- `/ajuda` - Mostra a lista de comandos.

## 🚀 Como Rodar Localmente

1. **Clone o projeto** ou extraia o arquivo ZIP.
2. **Instale as dependências**:
   ```bash
   pip install -r requirements.txt
   ```
3. **Configure o Token**:
   - Crie um arquivo `.env` baseado no `.env.example`.
   - Adicione seu token do BotFather no arquivo `.env`.
4. **Inicie o bot**:
   ```bash
   python main.py
   ```

## ☁️ Deploy no Railway (Passo a Passo)

O Railway é uma das formas mais simples de hospedar bots de Telegram gratuitamente ou com baixo custo.

1. Crie uma conta no [Railway.app](https://railway.app/).
2. Conecte seu repositório do GitHub ou use a CLI do Railway para subir a pasta.
3. No painel do Railway, adicione uma **Variable** chamada `TELEGRAM_TOKEN` com o seu token.
4. O Railway detectará automaticamente o `requirements.txt` e o `Procfile`.
5. Certifique-se de que o serviço está rodando como um "Worker" (não precisa de porta HTTP exposta).

---

### ⚠️ Notas Importantes sobre Scrapers

- **Amazon & Mercado Livre**: Este bot usa `requests` e `BeautifulSoup`. Esses sites podem mudar a estrutura HTML a qualquer momento, o que pode exigir ajustes nos seletores em `scrapers.py`.
- **Rappi & iFood**: Estes sites possuem proteções anti-bot muito fortes (Cloudflare, Captchas, etc). Para integrá-los, seria necessário o uso de ferramentas mais avançadas como Selenium ou Playwright com proxies residenciais, o que foge da versão "enxuta".

## 📁 Estrutura do Projeto

- `main.py`: Ponto de entrada e lógica dos comandos do Telegram.
- `scrapers.py`: Lógica de busca de preços na Amazon e Mercado Livre.
- `db.py`: Gerenciamento do banco de dados SQLite.
- `scheduler.py`: Agendador de tarefas em background.
- `requirements.txt`: Dependências do projeto.
- `Procfile`: Configuração para deploy em nuvem.

## ✈️ Deploy no Fly.io (Passo a Passo)

O Fly.io oferece uma plataforma robusta para hospedar aplicações, incluindo bots de Telegram, com a vantagem de volumes persistentes para o SQLite.

1. **Instale o `flyctl`**:
   Siga as instruções em [fly.io/docs/getting-started/installing-flyctl/](https://fly.io/docs/getting-started/installing-flyctl/) para instalar a CLI do Fly.io.

2. **Autentique-se no Fly.io**:
   ```bash
   fly auth login
   ```

3. **Crie a Aplicação Fly.io**:
   Navegue até a pasta do projeto (`telegram_price_bot`) e execute:
   ```bash
   fly launch --name telegram-price-bot --region gru --no-deploy
   ```
   - `--name telegram-price-bot`: Define o nome da sua aplicação (escolha um nome único).
   - `--region gru`: Define a região de deploy (ex: `gru` para São Paulo, Brasil).
   - `--no-deploy`: Evita o deploy imediato, permitindo configurar o volume e secrets primeiro.
   
   *Alternativamente, se você já tem um `fly.toml` (como o que está neste projeto), pode usar `fly apps create <nome-do-app> --region <regiao>`.*

4. **Crie um Volume Persistente para o SQLite**:
   O Fly.io usa um sistema de arquivos efêmero. Para que o banco de dados SQLite persista entre reinícios, é necessário criar um volume. Certifique-se de que a região do volume seja a mesma da sua aplicação.
   ```bash
   fly volumes create bot_data --size 1 --region gru
   ```
   - `bot_data`: É o nome do volume, que será montado no caminho `/data` dentro do container (configurado no `fly.toml`).
   - `--size 1`: Tamanho do volume em GB (1GB é suficiente para este bot).

5. **Configure o Token do Bot como Secret**:
   Por segurança, o token do Telegram deve ser configurado como um secret no Fly.io, e não diretamente no `Dockerfile` ou `fly.toml`.
   ```bash
   fly secrets set TELEGRAM_TOKEN="seu_token_aqui"
   ```
   Substitua `"seu_token_aqui"` pelo token real do seu bot.

6. **Realize o Deploy**:
   Agora que tudo está configurado, você pode fazer o deploy da sua aplicação:
   ```bash
   fly deploy
   ```
   O Fly.io usará o `Dockerfile` e o `fly.toml` para construir e rodar seu bot.

7. **Verifique os Logs**:
   Para acompanhar o status do seu bot e depurar problemas:
   ```bash
   fly logs
   ```

8. **Escalando o Bot (Opcional)**:
   Para garantir que seu bot esteja sempre ativo, você pode escalar para ter uma instância rodando:
   ```bash
   fly scale count 1
   ```

### 💰 Considerações sobre o Plano Gratuito do Fly.io

O Fly.io oferece um plano gratuito (free allowance) que geralmente é suficiente para bots pequenos como este. No entanto, esteja ciente dos limites:
- **Máquinas**: Geralmente, uma ou duas máquinas pequenas (256MB RAM, 1 vCPU) podem ser gratuitas.
- **Volumes**: Um pequeno volume (até 3GB) pode ser gratuito.
- **Transferência de Dados**: Há um limite de transferência de dados gratuito.

Monitore seu uso através do painel do Fly.io para evitar cobranças inesperadas caso seu bot cresça ou exceda os limites do plano gratuito.
