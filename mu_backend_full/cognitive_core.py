"""
Cognitive Core - IA Real para o Projeto MU
Implementa uma inteligência artificial real usando OpenAI GPT
Baseado nas boas práticas de: Building AI Applications, REST API Design
"""

import os
import sqlite3
import logging
from typing import List, Dict, Any
from openai import OpenAI
from openai import OpenAIError, RateLimitError, AuthenticationError

# Configuração de Logging para cognitive_core
logger = logging.getLogger(__name__)

# Configuração do banco de dados SQLite
DB_PATH = os.path.join(os.path.dirname(__file__), 'mu_knowledge.db')


class MUCognitiveCore:
    """
    Núcleo cognitivo da IA MU com capacidades reais de processamento de linguagem natural
    """

    def __init__(self):
        # Validar API key antes de inicializar
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            logger.error("OPENAI_API_KEY não configurada nas variáveis de ambiente!")
            raise ValueError(
                "OPENAI_API_KEY é obrigatória. Configure no arquivo .env: OPENAI_API_KEY=sua_chave_aqui"
            )
        
        try:
            self.client = OpenAI(api_key=api_key)
            logger.info("Cliente OpenAI inicializado com sucesso")
        except Exception as e:
            logger.error(f"Erro ao inicializar cliente OpenAI: {e}")
            raise
        
        self.db_path = DB_PATH
        self._init_database()

    def _init_database(self):
        """Inicializa o banco de dados SQLite com tabela principal"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            # Criar tabela principal
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS knowledge_base (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    filename TEXT NOT NULL,
                    content TEXT NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # Criar índices para performance
            cursor.execute('''
                CREATE INDEX IF NOT EXISTS idx_filename 
                ON knowledge_base(filename)
            ''')
            
            cursor.execute('''
                CREATE INDEX IF NOT EXISTS idx_created_at 
                ON knowledge_base(created_at)
            ''')

            conn.commit()
            conn.close()
            logger.info("Banco de conhecimento inicializado com sucesso")
        except Exception as e:
            logger.error(f"Erro ao inicializar banco de dados: {e}", exc_info=True)
            raise

    def search_knowledge_base(self, query: str, limit: int = 5) -> List[Dict[str, Any]]:
        """
        Busca inteligente na base de conhecimento
        Usa busca por palavras-chave com ranking por relevância
        """
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            # Busca por palavras-chave relevantes
            search_terms = query.lower().split()
            
            if not search_terms:
                conn.close()
                return []
            
            # Construir query com ranking de relevância
            # Conta quantos termos aparecem em cada documento
            search_conditions = []
            search_params = []

            for term in search_terms:
                search_conditions.append("(LOWER(content) LIKE ? OR LOWER(filename) LIKE ?)")
                search_params.append(f"%{term}%")
                search_params.append(f"%{term}%")

            if search_conditions:
                where_clause = " OR ".join(search_conditions)
                
                # Query com contagem de relevância
                sql = f"""
                    SELECT 
                        filename, 
                        content,
                        created_at,
                        (
                            {' + '.join([f"(CASE WHEN LOWER(content) LIKE ? THEN 1 ELSE 0 END)" for _ in search_terms])}
                        ) as relevance
                    FROM knowledge_base
                    WHERE {where_clause}
                    ORDER BY relevance DESC, created_at DESC
                    LIMIT ?
                """
                
                # Adicionar parâmetros para contagem de relevância
                relevance_params = [f"%{term}%" for term in search_terms]
                all_params = relevance_params + search_params + [limit]
                
                cursor.execute(sql, all_params)
                results = cursor.fetchall()
            else:
                results = []

            conn.close()

            # Formatar resultados
            formatted_results = []
            for filename, content, created_at, relevance in results:
                # Extrair snippet relevante (primeiros 500 caracteres)
                snippet = content[:500] + "..." if len(content) > 500 else content
                
                formatted_results.append({
                    "filename": filename,
                    "content": snippet,
                    "created_at": created_at,
                    "relevance": relevance
                })

            logger.info(f"Busca por '{query}' retornou {len(formatted_results)} resultados")
            return formatted_results

        except Exception as e:
            logger.error(f"Erro ao buscar na base de conhecimento: {e}", exc_info=True)
            return []

    def generate_ai_response(self, user_message: str) -> str:
        """
        Gera resposta inteligente usando OpenAI GPT com contexto da base de conhecimento
        Implementa tratamento de erros específicos da API OpenAI
        """
        try:
            # Buscar informações relevantes na base de conhecimento
            relevant_docs = self.search_knowledge_base(user_message, limit=3)

            # Construir contexto para o GPT
            context = ""
            if relevant_docs:
                context = "\n\n**Informações relevantes da base de conhecimento:**\n"
                for i, doc in enumerate(relevant_docs, 1):
                    context += f"\n{i}. Do arquivo '{doc['filename']}':\n{doc['content'][:800]}\n"

            # Prompt otimizado para programação e tecnologia
            system_prompt = (
                "Você é MU, uma IA especializada em programação e tecnologia. "
                "Suas características:\n"
                "- Responde em português brasileiro de forma clara e profissional\n"
                "- Foca em soluções práticas e exemplos de código quando apropriado\n"
                "- Explica conceitos de forma didática e acessível\n"
                "- Quando possível, fornece exemplos de código funcionais e bem comentados\n"
                "- É amigável, prestativo e paciente\n"
                "- Usa as informações da base de conhecimento quando relevantes\n"
                "- Cita as fontes quando usa informações da base de conhecimento\n\n"
                "Se a pergunta for sobre programação, forneça exemplos de código.\n"
                "Se for conceitual, explique de forma clara e prática com exemplos do mundo real."
            )

            user_prompt = f"""Pergunta do usuário: {user_message}

{context}

Por favor, responda de forma útil e prática. Se for uma pergunta sobre programação,
inclua exemplos de código quando apropriado. Se usou informações da base de conhecimento,
mencione as fontes ao final."""

            # Chamar OpenAI GPT com tratamento de erros específicos
            response = self.client.chat.completions.create(
                model="gpt-4.1-mini",
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                max_tokens=1500,
                temperature=0.7,
                top_p=0.9
            )

            ai_response = response.choices[0].message.content.strip()

            # Adicionar referências se usou a base de conhecimento
            if relevant_docs:
                ai_response += "\n\n---\n📚 **Fontes consultadas:**\n"
                for doc in relevant_docs:
                    ai_response += f"- {doc['filename']}\n"

            logger.info(f"Resposta gerada com sucesso ({len(ai_response)} caracteres)")
            return ai_response

        except AuthenticationError as e:
            logger.error(f"Erro de autenticação OpenAI: {e}")
            return (
                "❌ **Erro de Autenticação:** A chave da API OpenAI está inválida ou expirada. "
                "Por favor, verifique a configuração da OPENAI_API_KEY no arquivo .env."
            )
        
        except RateLimitError as e:
            logger.error(f"Limite de taxa OpenAI excedido: {e}")
            return (
                "⏳ **Limite de Requisições Excedido:** A API OpenAI está temporariamente indisponível "
                "devido ao limite de taxa. Por favor, tente novamente em alguns instantes."
            )
        
        except OpenAIError as e:
            logger.error(f"Erro da API OpenAI: {e}")
            return (
                f"❌ **Erro da API OpenAI:** Ocorreu um erro ao processar sua pergunta. "
                f"Detalhes técnicos: {str(e)}"
            )
        
        except Exception as e:
            logger.error(f"Erro inesperado ao gerar resposta da IA: {e}", exc_info=True)
            return (
                f"❌ **Erro Inesperado:** Desculpe, ocorreu um erro ao processar sua pergunta. "
                f"Por favor, tente novamente ou reformule sua pergunta. Erro: {str(e)}"
            )

    def add_document_to_knowledge_base(self, filename: str, content: str) -> bool:
        """
        Adiciona um documento à base de conhecimento
        """
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            cursor.execute(
                "INSERT INTO knowledge_base (filename, content) VALUES (?, ?)",
                (filename, content)
            )

            conn.commit()
            doc_id = cursor.lastrowid
            conn.close()
            
            logger.info(f"Documento '{filename}' adicionado com ID {doc_id}")
            return True

        except Exception as e:
            logger.error(f"Erro ao adicionar documento: {e}", exc_info=True)
            return False

    def get_knowledge_base_stats(self) -> Dict[str, Any]:
        """
        Retorna estatísticas da base de conhecimento
        """
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            cursor.execute("SELECT COUNT(*) FROM knowledge_base")
            total_docs = cursor.fetchone()[0]

            cursor.execute("""
                SELECT filename, COUNT(*) as count 
                FROM knowledge_base 
                GROUP BY filename 
                ORDER BY count DESC
                LIMIT 10
            """)
            files = cursor.fetchall()
            
            cursor.execute("""
                SELECT SUM(LENGTH(content)) 
                FROM knowledge_base
            """)
            total_size = cursor.fetchone()[0] or 0

            conn.close()

            return {
                "total_documents": total_docs,
                "total_size_bytes": total_size,
                "total_size_mb": round(total_size / (1024 * 1024), 2),
                "files": [{"filename": f[0], "count": f[1]} for f in files]
            }

        except Exception as e:
            logger.error(f"Erro ao obter estatísticas: {e}", exc_info=True)
            return {
                "total_documents": 0, 
                "total_size_bytes": 0,
                "total_size_mb": 0,
                "files": []
            }


# Instância global do cognitive core
cognitive_core = MUCognitiveCore()


def process_chat_message(message: str) -> str:
    """
    Função principal para processar mensagens de chat
    """
    return cognitive_core.generate_ai_response(message)


def search_documents(query: str) -> List[Dict[str, Any]]:
    """
    Função para buscar documentos na base de conhecimento
    """
    return cognitive_core.search_knowledge_base(query)


def add_document(filename: str, content: str) -> bool:
    """
    Função para adicionar documentos à base de conhecimento
    """
    return cognitive_core.add_document_to_knowledge_base(filename, content)


# Teste standalone do módulo
if __name__ == '__main__':
    print("=" * 60)
    print("Teste do MU Cognitive Core")
    print("=" * 60)

    # Teste 1: Adicionar documento de teste
    test_content = """
    JavaScript é uma linguagem de programação interpretada estruturada, 
    de script em alto nível com tipagem dinâmica fraca e multiparadigma.

    Exemplo de função em JavaScript:
    ```javascript
    function saudacao(nome) {
        return `Olá, ${nome}!`;
    }

    console.log(saudacao("Mundo")); // Saída: Olá, Mundo!
    ```

    JavaScript é amplamente usado para desenvolvimento web, tanto no frontend 
    quanto no backend (Node.js).
    """

    print("\n1. Adicionando documento de teste...")
    success = cognitive_core.add_document_to_knowledge_base("javascript_basico.txt", test_content)
    print(f"   Resultado: {'✓ Sucesso' if success else '✗ Falha'}")

    # Teste 2: Buscar na base de conhecimento
    print("\n2. Testando busca na base de conhecimento...")
    results = cognitive_core.search_knowledge_base("JavaScript função")
    print(f"   Encontrados {len(results)} resultados")
    for i, result in enumerate(results, 1):
        print(f"   {i}. {result['filename']} (relevância: {result.get('relevance', 0)})")

    # Teste 3: Gerar resposta com IA
    test_questions = [
        "O que é JavaScript?",
        "Como criar uma função em JavaScript?",
        "Mostre um exemplo de código JavaScript para saudação"
    ]

    print("\n3. Testando geração de respostas com IA...")
    for i, question in enumerate(test_questions, 1):
        print(f"\n   Pergunta {i}: {question}")
        try:
            response = process_chat_message(question)
            print(f"   Resposta: {response[:200]}...")
        except Exception as e:
            print(f"   Erro: {e}")

    # Teste 4: Estatísticas
    print("\n4. Estatísticas da base de conhecimento:")
    stats = cognitive_core.get_knowledge_base_stats()
    print(f"   Total de documentos: {stats['total_documents']}")
    print(f"   Tamanho total: {stats['total_size_mb']} MB")
    print(f"   Arquivos: {len(stats['files'])}")

    print("\n" + "=" * 60)
    print("Testes concluídos!")
    print("=" * 60)

