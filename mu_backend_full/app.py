'''
Backend Flask Corrigido para o Projeto MU
Implementa IA real, segurança melhorada e portabilidade com SQLite
Baseado nas boas práticas de: Flask Web Development, Building REST APIs with Flask
'''

import os
import secrets
import logging
import re
from datetime import datetime
from dotenv import load_dotenv
from flask import Flask, request, jsonify, session
from flask_cors import CORS
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from cognitive_core import process_chat_message, search_documents, add_document, cognitive_core

# Carregar variáveis de ambiente
load_dotenv()

# Constantes de validação
USERNAME_PATTERN = re.compile(r'^[a-zA-Z0-9_]{3,30}$')
MAX_MESSAGE_LENGTH = 5000
MAX_SEARCH_LENGTH = 200

# Configuração de Logging
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO").upper()
logging.basicConfig(
    level=LOG_LEVEL,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

def mask_sensitive(value: str) -> str:
    '''Máscara valores sensíveis para logs (LGPD/GDPR compliance).'''
    if not isinstance(value, str):
        return str(value)
    if "@" in value and "." in value:  # Possível e-mail
        parts = value.split("@")
        return f"{parts[0][0]}***@{parts[1]}"
    if len(value) > 5:
        return f"{value[:2]}***{value[-2:]}"
    return "***"

# Criar aplicação Flask
app = Flask(__name__)

# Configuração segura
app.config["SECRET_KEY"] = os.getenv("SECRET_KEY", secrets.token_hex(32))
app.config["SQLALCHEMY_DATABASE_URI"] = os.getenv("DATABASE_URL", "sqlite:///mu_app.db")
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.config["SESSION_COOKIE_SECURE"] = os.getenv("FLASK_ENV") == "production"
app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"

# Configuração do CORS
allowed_origins = os.getenv("CORS_ALLOWED", "http://localhost:5173,http://localhost:3000").split(",")
CORS(app, resources={r"/api/*": {"origins": allowed_origins}}, supports_credentials=True)

# Inicializar SQLAlchemy
db = SQLAlchemy(app)

# Modelos do banco de dados
class User(db.Model):
    '''Modelo para usuários do sistema'''
    __tablename__ = 'user'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(256), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    last_login = db.Column(db.DateTime)

    def set_password(self, password):
        '''Define a senha do usuário com hash seguro usando PBKDF2'''
        self.password_hash = generate_password_hash(password, method='pbkdf2:sha256')

    def check_password(self, password):
        '''Verifica se a senha está correta'''
        return check_password_hash(self.password_hash, password)

class ChatSession(db.Model):
    '''Modelo para sessões de chat'''
    __tablename__ = 'chat_session'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False, index=True)
    message = db.Column(db.Text, nullable=False)
    response = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    
    # Índice composto para queries eficientes
    __table_args__ = (
        db.Index('idx_user_created', 'user_id', 'created_at'),
    )

def require_auth(f):
    '''Decorator para rotas que requerem autenticação'''
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            logger.warning(f"Tentativa de acesso não autenticado a {request.path} de {request.remote_addr}")
            return jsonify({"message": "Autenticação necessária"}), 401
        return f(*args, **kwargs)
    decorated_function.__name__ = f.__name__
    return decorated_function

# Middleware para logging de requisições
@app.before_request
def log_request_info():
    '''Log de informações de requisição para auditoria'''
    if request.path.startswith('/api/'):
        logger.debug(f"Request: {request.method} {request.path} from {request.remote_addr}")

@app.after_request
def log_response_info(response):
    '''Log de informações de resposta'''
    if request.path.startswith('/api/'):
        logger.debug(f"Response: {response.status_code} for {request.path}")
    return response

# Rotas da API
@app.route("/api/register", methods=["POST"])
def register():
    '''Endpoint de registro de usuário'''
    try:
        data = request.get_json()
        if not data:
            return jsonify({"message": "Dados JSON necessários"}), 400

        username = data.get("username", "").strip()
        password = data.get("password", "")

        if not username or not password:
            return jsonify({"message": "Usuário e senha são obrigatórios"}), 400

        if not USERNAME_PATTERN.match(username):
            return jsonify({"message": "Nome de usuário inválido. Use apenas letras, números e underscores (3-30 caracteres)."}), 400
        
        if len(password) < 6:
            return jsonify({"message": "Senha deve ter pelo menos 6 caracteres"}), 400

        if User.query.filter_by(username=username).first():
            return jsonify({"message": "Nome de usuário já existe"}), 409

        new_user = User(username=username)
        new_user.set_password(password)
        db.session.add(new_user)
        db.session.commit()

        logger.info(f"Novo usuário '{username}' registrado com sucesso.")
        return jsonify({"message": "Usuário registrado com sucesso!"}), 201

    except Exception as e:
        logger.error(f"Erro interno no endpoint de registro: {e}", exc_info=True)
        db.session.rollback()
        return jsonify({"message": "Erro interno do servidor"}), 500

@app.route("/api/login", methods=["POST"])
def login():
    '''Endpoint de login com autenticação segura'''
    try:
        data = request.get_json()
        if not data:
            logger.warning("Requisição de login sem dados JSON.")
            return jsonify({"message": "Dados JSON necessários"}), 400

        username = data.get("username", "").strip()
        password = data.get("password", "")

        if not username or not password:
            return jsonify({"message": "Usuário e senha são obrigatórios"}), 400
        
        if not USERNAME_PATTERN.match(username):
            return jsonify({"message": "Nome de usuário inválido"}), 400

        user = User.query.filter_by(username=username).first()

        if user and user.check_password(password):
            session['user_id'] = user.id
            session['username'] = user.username
            user.last_login = datetime.utcnow()
            db.session.commit()
            logger.info(f"Usuário '{username}' logado com sucesso de {request.remote_addr}.")
            return jsonify({
                "message": "Login bem-sucedido!", 
                "user": {
                    "id": user.id, 
                    "username": user.username
                }
            }), 200
        else:
            logger.warning(f"Tentativa de login falha para o usuário: {mask_sensitive(username)} de {request.remote_addr}")
            return jsonify({"message": "Credenciais inválidas"}), 401

    except Exception as e:
        logger.error(f"Erro interno no endpoint de login: {e}", exc_info=True)
        return jsonify({"message": "Erro interno do servidor"}), 500

@app.route("/api/logout", methods=["POST"])
@require_auth
def logout():
    '''Endpoint de logout'''
    username = session.get("username", "desconhecido")
    session.clear()
    logger.info(f"Usuário '{username}' deslogado com sucesso.")
    return jsonify({"message": "Logout realizado com sucesso"}), 200

@app.route("/api/chat", methods=["POST"])
@require_auth
def chat():
    '''Endpoint principal de chat com IA real'''
    try:
        data = request.get_json()
        if not data:
            return jsonify({"message": "Dados JSON necessários"}), 400

        user_message = data.get("message", "").strip()
        if not user_message:
            return jsonify({"message": "Mensagem não pode estar vazia"}), 400
        
        if len(user_message) > MAX_MESSAGE_LENGTH:
            return jsonify({"message": f"A mensagem excede o limite de {MAX_MESSAGE_LENGTH} caracteres."}), 413

        logger.info(f"Processando mensagem do usuário {session.get('username')}: {user_message[:50]}...")
        ai_response = process_chat_message(user_message)

        chat_session = ChatSession(
            user_id=session['user_id'], 
            message=user_message, 
            response=ai_response
        )
        db.session.add(chat_session)
        db.session.commit()

        return jsonify({
            "response": ai_response, 
            "timestamp": datetime.utcnow().isoformat()
        }), 200

    except Exception as e:
        logger.error(f'Erro ao processar chat para o usuário {session.get("username", "desconhecido")}: {e}', exc_info=True)
        db.session.rollback()
        return jsonify({"message": "Erro ao processar sua solicitação"}), 500

@app.route("/api/search", methods=["GET"])
@require_auth
def search():
    '''Endpoint de busca na base de conhecimento'''
    try:
        query = request.args.get("query", "").strip()
        if not query:
            return jsonify({"message": "Parâmetro 'query' é obrigatório"}), 400
            
        if len(query) > MAX_SEARCH_LENGTH:
            return jsonify({"message": f"A busca excede o limite de {MAX_SEARCH_LENGTH} caracteres."}), 413

        logger.info(f"Busca realizada por {session.get('username')}: {query}")
        results = search_documents(query)
        return jsonify({
            "results": results, 
            "query": query, 
            "count": len(results)
        }), 200

    except Exception as e:
        logger.error(f'Erro ao buscar para o usuário {session.get("username", "desconhecido")}: {e}', exc_info=True)
        return jsonify({"message": "Erro ao realizar a busca"}), 500

@app.route("/api/upload", methods=["POST"])
@require_auth
def upload_file():
    '''Endpoint para upload de arquivos para a base de conhecimento'''
    try:
        if "file" not in request.files:
            return jsonify({"message": "Nenhum arquivo enviado"}), 400

        file = request.files["file"]
        if file.filename == "":
            return jsonify({"message": "Nenhum arquivo selecionado"}), 400

        if file:
            filename = file.filename
            if not re.match(r'^[a-zA-Z0-9_\.\-]+\.[a-zA-Z0-9]+$', filename):
                return jsonify({"message": "Nome de arquivo inválido. Use apenas letras, números, underscores, pontos e hífens."}), 400
            
            try:
                content = file.read().decode("utf-8")
            except UnicodeDecodeError:
                return jsonify({"message": "Arquivo deve estar em formato de texto UTF-8"}), 400

            success = add_document(filename, content)
            if success:
                logger.info(f"Arquivo '{filename}' adicionado à base de conhecimento pelo usuário {session.get('username', 'desconhecido')}.")
                return jsonify({
                    "message": f"Arquivo '{filename}' adicionado com sucesso", 
                    "filename": filename, 
                    "size": len(content)
                }), 200
            else:
                return jsonify({"message": "Erro ao adicionar arquivo à base de conhecimento"}), 500

    except Exception as e:
        logger.error(f'Erro ao processar upload para o usuário {session.get("username", "desconhecido")}: {e}', exc_info=True)
        return jsonify({"message": "Erro ao processar o upload"}), 500

@app.route("/api/stats", methods=["GET"])
@require_auth
def get_stats():
    '''Endpoint para estatísticas do sistema'''
    try:
        kb_stats = cognitive_core.get_knowledge_base_stats()
        total_users = User.query.count()
        total_chats = ChatSession.query.count()
        
        user_chats = ChatSession.query.filter_by(user_id=session['user_id']).count()
        
        return jsonify({
            "knowledge_base": kb_stats, 
            "users": {
                "total": total_users, 
                "total_chat_sessions": total_chats
            },
            "current_user": {
                "username": session.get('username'),
                "chat_count": user_chats
            }
        }), 200

    except Exception as e:
        logger.error(f"Erro ao obter estatísticas: {e}", exc_info=True)
        return jsonify({"message": f"Erro ao obter estatísticas: {str(e)}"}), 500

@app.route("/api/health", methods=["GET"])
def health_check():
    '''Endpoint de verificação de saúde do sistema'''
    try:
        # Verificar conexão com banco de dados
        db.session.execute(db.text('SELECT 1'))
        db_status = "healthy"
    except Exception as e:
        logger.error(f"Erro no health check do banco: {e}")
        db_status = "unhealthy"
    
    return jsonify({
        "status": "healthy" if db_status == "healthy" else "degraded",
        "database": db_status,
        "timestamp": datetime.utcnow().isoformat(), 
        "version": "2.1.0-production-ready"
    }), 200

@app.errorhandler(404)
def not_found(error):
    '''Handler para erro 404'''
    logger.warning(f"Endpoint não encontrado: {request.path}")
    return jsonify({"message": "Endpoint não encontrado"}), 404

@app.errorhandler(500)
def internal_error(error):
    '''Handler para erro 500'''
    logger.error(f"Erro interno do servidor (500): {error}", exc_info=True)
    return jsonify({"message": "Erro interno do servidor"}), 500

def create_app():
    '''Factory function para criar a aplicação'''
    with app.app_context():
        # Criar todas as tabelas
        db.create_all()
        logger.info("Banco de dados inicializado com sucesso.")
        
        # Criar usuário admin padrão se não existir
        admin = User.query.filter_by(username='admin').first()
        if not admin:
            admin = User(username='admin')
            admin.set_password('admin123')
            db.session.add(admin)
            db.session.commit()
            logger.warning("=" * 60)
            logger.warning("USUÁRIO ADMIN CRIADO COM SENHA PADRÃO!")
            logger.warning("Username: admin")
            logger.warning("Password: admin123")
            logger.warning("ALTERE A SENHA IMEDIATAMENTE APÓS O PRIMEIRO LOGIN!")
            logger.warning("=" * 60)
        
    return app

if __name__ == "__main__":
    app = create_app()
    debug_mode = os.getenv("FLASK_ENV") == "development"
    port = int(os.getenv("PORT", 5000))

    logger.info("=" * 60)
    logger.info("Iniciando MU Backend v2.1.0-production-ready")
    logger.info(f"Porta: {port} | Debug: {debug_mode}")
    logger.info("IA: OpenAI GPT integrada | Banco: SQLite")
    logger.info("Segurança: PBKDF2 password hashing, CORS configurado")
    logger.info("=" * 60)

    app.run(host="0.0.0.0", port=port, debug=debug_mode, use_reloader=False)

