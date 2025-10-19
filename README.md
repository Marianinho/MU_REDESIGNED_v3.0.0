# 🤖 MU - Assistente de IA Personalizado

**Versão 2.1.0 - Production Ready**

MU é um assistente de IA completo com interface web moderna, integração real com OpenAI GPT, base de conhecimento personalizada e sistema de autenticação seguro.

---

## ✨ Características

### Backend (Flask + Python)
- ✅ **IA Real**: Integração com OpenAI GPT-4.1-mini
- ✅ **Base de Conhecimento**: Sistema RAG (Retrieval-Augmented Generation)
- ✅ **Autenticação Segura**: Hash PBKDF2, sessões HTTP-only
- ✅ **API REST**: Endpoints bem documentados e validados
- ✅ **Banco de Dados**: SQLite com índices otimizados
- ✅ **Logging Completo**: Auditoria e debugging
- ✅ **Tratamento de Erros**: Mensagens específicas por tipo de erro

### Frontend (React + Vite)
- ✅ **Interface Moderna**: Design responsivo com Tailwind CSS
- ✅ **Componentes UI**: shadcn/ui para consistência visual
- ✅ **Chat em Tempo Real**: Interface fluida e intuitiva
- ✅ **Busca Inteligente**: Pesquisa na base de conhecimento
- ✅ **Estatísticas**: Dashboard com métricas do sistema
- ✅ **Notificações**: Toast notifications para feedback
- ✅ **Validação**: Validação de formulários no frontend

---

## 🚀 Início Rápido

### Pré-requisitos

- **Python 3.11+**
- **Node.js 18+**
- **Chave da API OpenAI** ([obtenha aqui](https://platform.openai.com/api-keys))

### 1. Configurar Backend

```bash
cd mu_backend_full

# Instalar dependências
pip install -r requirements.txt

# Configurar variáveis de ambiente
cp .env.example .env

# Editar .env e adicionar sua OPENAI_API_KEY
nano .env

# Iniciar servidor
python app.py
```

O backend estará rodando em `http://localhost:5000`

### 2. Configurar Frontend

```bash
cd mu_frontend_full

# Instalar dependências
npm install

# Iniciar servidor de desenvolvimento
npm run dev
```

O frontend estará rodando em `http://localhost:5173`

### 3. Acessar o Sistema

1. Abra `http://localhost:5173` no navegador
2. Faça login com as credenciais padrão:
   - **Usuário:** admin
   - **Senha:** admin123
3. **⚠️ IMPORTANTE:** Altere a senha padrão imediatamente!

---

## 📁 Estrutura do Projeto

```
MU_FINAL/
├── mu_backend_full/          # Backend Flask
│   ├── app.py                # Aplicação principal
│   ├── cognitive_core.py     # Núcleo de IA
│   ├── requirements.txt      # Dependências Python
│   ├── .env.example          # Exemplo de configuração
│   └── README.md             # Documentação do backend
│
├── mu_frontend_full/         # Frontend React
│   ├── src/
│   │   ├── App.jsx           # Componente principal
│   │   ├── main.jsx          # Entry point
│   │   ├── App.css           # Estilos globais
│   │   └── components/       # Componentes UI
│   ├── package.json          # Dependências Node
│   ├── vite.config.js        # Configuração Vite
│   ├── tailwind.config.js    # Configuração Tailwind
│   └── index.html            # HTML base
│
└── README.md                 # Este arquivo
```

---

## 🔧 Configuração Detalhada

### Variáveis de Ambiente (Backend)

Edite o arquivo `mu_backend_full/.env`:

```bash
# Ambiente (development ou production)
FLASK_ENV=development

# Chave secreta (gere uma nova!)
SECRET_KEY=sua_chave_secreta_aqui

# Porta do servidor
PORT=5000

# Banco de dados
DATABASE_URL=sqlite:///mu_app.db

# CORS (origens permitidas)
CORS_ALLOWED=http://localhost:5173,http://localhost:3000

# OpenAI API Key (OBRIGATÓRIO)
OPENAI_API_KEY=sk-...

# Nível de log
LOG_LEVEL=INFO
```

### Gerar Chave Secreta

```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

---

## 📡 API Endpoints

### Autenticação

| Método | Endpoint | Descrição |
|--------|----------|-----------|
| POST | `/api/register` | Registrar novo usuário |
| POST | `/api/login` | Fazer login |
| POST | `/api/logout` | Fazer logout |

### Chat e IA

| Método | Endpoint | Descrição |
|--------|----------|-----------|
| POST | `/api/chat` | Enviar mensagem para IA |
| GET | `/api/search?query=texto` | Buscar na base de conhecimento |
| POST | `/api/upload` | Upload de arquivo |

### Sistema

| Método | Endpoint | Descrição |
|--------|----------|-----------|
| GET | `/api/stats` | Estatísticas do sistema |
| GET | `/api/health` | Verificação de saúde |

---

## 🧪 Testes

### Testar Backend

```bash
cd mu_backend_full

# Testar cognitive core
python cognitive_core.py

# Testar health check
curl http://localhost:5000/api/health

# Testar login
curl -X POST http://localhost:5000/api/login \
  -H "Content-Type: application/json" \
  -d '{"username":"admin","password":"admin123"}'
```

### Testar Frontend

```bash
cd mu_frontend_full

# Lint
npm run lint

# Build
npm run build

# Preview build
npm run preview
```

---

## 🔒 Segurança

### Implementado

- ✅ Hash de senhas com PBKDF2 (SHA256)
- ✅ Sessões com cookies HTTP-only e SameSite
- ✅ CORS configurável por origem
- ✅ Validação de entrada com regex
- ✅ Máscaras de dados sensíveis nos logs
- ✅ Limite de tamanho de mensagens
- ✅ Proteção contra SQL injection (ORM)
- ✅ Tratamento específico de erros da API

### Recomendações para Produção

1. **Altere a senha padrão** imediatamente
2. **Use HTTPS** em produção
3. **Configure SECRET_KEY** única e forte
4. **Limite CORS_ALLOWED** apenas para domínios confiáveis
5. **Use banco PostgreSQL** ao invés de SQLite
6. **Configure rate limiting** para prevenir abuso
7. **Monitore logs** regularmente
8. **Mantenha dependências** atualizadas

---

## 🐛 Troubleshooting

### Backend não inicia

**Erro:** `OPENAI_API_KEY não configurada`
- Configure a variável no arquivo `.env`
- Obtenha uma chave em: https://platform.openai.com/api-keys

**Erro:** `Porta 5000 já está em uso`
- Mude a porta no `.env`: `PORT=5001`
- Ou mate o processo: `lsof -ti:5000 | xargs kill`

### Frontend não conecta ao backend

**Erro:** `Failed to fetch`
- Verifique se o backend está rodando
- Confirme a URL em `vite.config.js`
- Verifique CORS no backend

### IA não responde

**Erro:** `Limite de taxa excedido`
- Aguarde alguns minutos
- Verifique seu plano na OpenAI

**Erro:** `Erro de autenticação`
- Verifique se a OPENAI_API_KEY está correta
- Confirme se a chave tem créditos disponíveis

---

## 📚 Base de Conhecimento

O sistema implementa RAG (Retrieval-Augmented Generation):

1. **Upload de Documentos**: Adicione arquivos de texto (.txt, .md, etc)
2. **Indexação Automática**: Documentos são indexados no SQLite
3. **Busca Inteligente**: Busca por palavras-chave com ranking
4. **Contexto Injetado**: Informações relevantes são enviadas ao GPT
5. **Citação de Fontes**: Respostas citam os documentos consultados

### Como Adicionar Documentos

Via API:
```bash
curl -X POST http://localhost:5000/api/upload \
  -F "file=@documento.txt" \
  --cookie "session=..."
```

Via Interface: Use a aba "Upload" (em desenvolvimento)

---

## 🚀 Deploy em Produção

### Backend (Gunicorn)

```bash
pip install gunicorn

gunicorn -w 4 -b 0.0.0.0:5000 app:app
```

### Frontend (Build)

```bash
npm run build

# Servir com nginx, Apache, ou qualquer servidor estático
```

### Docker (Opcional)

```dockerfile
# Exemplo de Dockerfile para backend
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["gunicorn", "-w", "4", "-b", "0.0.0.0:5000", "app:app"]
```

---

## 📈 Performance

### Otimizações Implementadas

- ✅ Índices em colunas frequentemente consultadas
- ✅ Queries com ranking de relevância
- ✅ Conexões de banco gerenciadas pelo SQLAlchemy
- ✅ Limite de resultados configurável
- ✅ Debounce na busca do frontend
- ✅ Lazy loading de estatísticas

### Métricas Esperadas

- **Latência de Chat**: 2-5 segundos (depende da OpenAI)
- **Latência de Busca**: < 100ms (SQLite local)
- **Throughput**: 50+ req/s (com Gunicorn)

---

## 🤝 Contribuindo

Este é um projeto educacional. Melhorias sugeridas:

1. Implementar upload de arquivos via interface
2. Adicionar suporte a mais formatos (PDF, DOCX)
3. Implementar cache de respostas da IA
4. Adicionar testes automatizados
5. Implementar websockets para chat em tempo real
6. Adicionar suporte a múltiplos idiomas
7. Implementar sistema de permissões

---

## 📝 Changelog

### v2.1.0 (2025-10-09)
- ✅ Correção de todos os erros críticos identificados
- ✅ Implementação completa de validação de entrada
- ✅ Tratamento específico de erros da OpenAI
- ✅ Interface de usuário melhorada com tabs
- ✅ Sistema de estatísticas implementado
- ✅ Documentação completa
- ✅ Pronto para produção

### v2.0.0 (2025-10-08)
- Primeira versão com IA real
- Integração com OpenAI GPT
- Base de conhecimento RAG
- Interface React moderna

---

## 📄 Licença

Projeto educacional - MU AI Assistant

---

## 🙏 Agradecimentos

Desenvolvido com base nas melhores práticas de:
- **Flask Web Development** (Miguel Grinberg)
- **Building REST APIs with Flask**
- **React Documentation**
- **OpenAI API Best Practices**
- **Tailwind CSS Documentation**

---

## 📞 Suporte

Para dúvidas ou problemas:
1. Consulte a documentação em `mu_backend_full/README.md`
2. Verifique os logs do backend
3. Teste os endpoints com `curl`
4. Revise as configurações do `.env`

---

**🎉 Aproveite o MU - Seu Assistente de IA Personalizado!**

