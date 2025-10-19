# MU Backend - API Flask com IA Real

Backend do projeto MU implementando uma API REST com inteligência artificial real usando OpenAI GPT.

## 🚀 Características

- ✅ **IA Real**: Integração com OpenAI GPT-4.1-mini
- ✅ **Segurança**: Hash de senhas com PBKDF2, sessões seguras, CORS configurável
- ✅ **Base de Conhecimento**: Sistema RAG (Retrieval-Augmented Generation)
- ✅ **Banco de Dados**: SQLite com índices otimizados
- ✅ **Logging**: Sistema completo de auditoria e debugging
- ✅ **Validação**: Validação robusta de entrada de dados
- ✅ **Tratamento de Erros**: Mensagens específicas para cada tipo de erro

## 📋 Pré-requisitos

- Python 3.11+
- Chave da API OpenAI

## 🔧 Instalação

1. **Instalar dependências:**
```bash
pip install -r requirements.txt
```

2. **Configurar variáveis de ambiente:**
```bash
cp .env.example .env
```

Edite o arquivo `.env` e configure:
- `OPENAI_API_KEY`: Sua chave da API OpenAI (obrigatório)
- `SECRET_KEY`: Chave secreta para sessões (gere uma nova)
- Outras configurações conforme necessário

3. **Gerar chave secreta:**
```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

## ▶️ Execução

### Modo Desenvolvimento
```bash
python app.py
```

### Modo Produção
```bash
FLASK_ENV=production gunicorn -w 4 -b 0.0.0.0:5000 app:app
```

## 📡 Endpoints da API

### Autenticação

- `POST /api/register` - Registrar novo usuário
- `POST /api/login` - Fazer login
- `POST /api/logout` - Fazer logout

### Chat e IA

- `POST /api/chat` - Enviar mensagem para a IA
- `GET /api/search?query=texto` - Buscar na base de conhecimento
- `POST /api/upload` - Upload de arquivo para base de conhecimento

### Sistema

- `GET /api/stats` - Estatísticas do sistema
- `GET /api/health` - Verificação de saúde

## 🔐 Credenciais Padrão

**⚠️ IMPORTANTE:** Altere imediatamente após o primeiro login!

- **Usuário:** admin
- **Senha:** admin123

## 🗄️ Estrutura do Banco de Dados

### Tabela `user`
- `id`: ID único do usuário
- `username`: Nome de usuário (único, indexado)
- `password_hash`: Hash da senha (PBKDF2)
- `created_at`: Data de criação
- `last_login`: Último login

### Tabela `chat_session`
- `id`: ID único da sessão
- `user_id`: ID do usuário (foreign key, indexado)
- `message`: Mensagem do usuário
- `response`: Resposta da IA
- `created_at`: Data da mensagem (indexado)

### Tabela `knowledge_base`
- `id`: ID único do documento
- `filename`: Nome do arquivo (indexado)
- `content`: Conteúdo do documento
- `created_at`: Data de adição (indexado)

## 🧪 Testes

```bash
# Testar cognitive core standalone
python cognitive_core.py

# Testar health check
curl http://localhost:5000/api/health
```

## 📝 Logs

Os logs são salvos no console com níveis configuráveis:
- `DEBUG`: Informações detalhadas de requisições
- `INFO`: Eventos importantes (login, registro, etc)
- `WARNING`: Avisos (tentativas de login falhas, etc)
- `ERROR`: Erros que não impedem execução
- `CRITICAL`: Erros críticos

Configure o nível no arquivo `.env`:
```
LOG_LEVEL=INFO
```

## 🔒 Segurança

- Hash de senhas com PBKDF2 (SHA256)
- Sessões com cookies HTTP-only
- CORS configurável por origem
- Validação de entrada com regex
- Máscaras de dados sensíveis nos logs
- Limite de tamanho de mensagens
- Proteção contra SQL injection (SQLAlchemy ORM)

## 📚 Base de Conhecimento

O sistema implementa RAG (Retrieval-Augmented Generation):

1. Documentos são armazenados no banco SQLite
2. Busca por relevância usando palavras-chave
3. Contexto é injetado nas requisições para o GPT
4. Respostas citam as fontes consultadas

## ⚡ Performance

- Índices em colunas frequentemente consultadas
- Queries otimizadas com ranking de relevância
- Conexões de banco gerenciadas pelo SQLAlchemy
- Limite de resultados configurável

## 🐛 Troubleshooting

### Erro: "OPENAI_API_KEY não configurada"
- Configure a variável no arquivo `.env`
- Obtenha uma chave em: https://platform.openai.com/api-keys

### Erro: "Limite de taxa excedido"
- Aguarde alguns minutos antes de tentar novamente
- Verifique seu plano na OpenAI

### Backend não responde
- Verifique se a porta 5000 está livre
- Desabilite o reloader: `use_reloader=False`
- Teste com `curl http://localhost:5000/api/health`

## 📄 Licença

Projeto educacional - MU AI Assistant

## 👥 Contribuições

Desenvolvido com base nas melhores práticas de:
- Flask Web Development (Miguel Grinberg)
- Building REST APIs with Flask
- OpenAI API Best Practices

