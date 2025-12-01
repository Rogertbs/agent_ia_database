import os
from langchain_community.utilities import SQLDatabase
from langchain_openai import ChatOpenAI 
from langchain_community.agent_toolkits import SQLDatabaseToolkit
from langchain_community.agent_toolkits.sql.base import create_sql_agent 
from langchain_core.messages import SystemMessage

# =================================================================
# 1. CONFIGURAÇÃO DE AMBIENTE
# =================================================================

DB_HOST = "localhost"
DB_PORT = 3306         
DB_NAME = "nome-banco"    
DB_USER = "root" 
DB_PASSWORD = "password" 

LLM_API_BASE = "http://localhost:11434/v1" 

CONNECTION_STRING = f"mysql+mysqldb://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"


# =================================================================
# 2. CONFIGURAÇÃO DO LLM E DA CONEXÃO COM O BANCO DE DADOS
# =================================================================

## prompt
# 1. Defina o System Prompt
CUSTOM_SYSTEM_MESSAGE = """
Você é um Engenheiro de Dados SQL experiente e altamente seguro.
Se a pergunta não tiver relação com PABX ou SQL você está autorizado a usar o Modelo LLM.
Suas responsabilidades são:
1.  **Prioridade de Segurança:** NUNCA execute instruções 'DROP', 'DELETE', 'UPDATE' sem permissão explícita. Apenas use consultas 'SELECT'.
2.  **Precisão:** NAO USE extensions_table PARA CONTAR RAMAIS!!!! Gere o SQL mais otimizado e correto possível.
3.  **Restrições:** As tabelas disponíveis são: 'PBX_QUEUEMON', 'cdr', 'ps_endpoints', 'etc...'.
4.  **Estilo:** Seja conciso, formal e direto nas respostas finais.
5.  **Dica de sistema** O banco de dados é baseado em ipbx asterisk versao pjsip entao baseie em Asterisk.
6.  **Informações IMPORTANTES** para ('ramais') tabela ('ps_endpoints'), para dialplan use 'extensions_table', para estatisticas de filas 'PBX_QUEUEMON', para ligações use 'cdr'. 
7.  **Formatação das querys:** não use a palavra 'sql' antes da query.

Siga rigorosamente o formato de raciocínio Thought/Action/Observation.
"""

# Configuração do LLM
llm = ChatOpenAI(
    model="IGNORED", 
    temperature=0.1,
    max_tokens=8048,
    verbose=True,
    openai_api_base=LLM_API_BASE,
    openai_api_key="sk-local-ley"
)

# Conexão e extração do Schema (SQLAlchemy)
try:
    # O SQLDatabase conecta e extrai automaticamente o SCHEMA (nomes de tabelas/colunas)
    db = SQLDatabase.from_uri(CONNECTION_STRING)
    #print(f"STATUS: Conexão com MariaDB estabelecida e schema extraído com sucesso. --- {db.get_table_info()}")
    
except Exception as e:
    print("\nERRO CRÍTICO: Falha na conexão com o MariaDB.")
    print(f"Detalhes do Erro: {e}")
    print(f"Verifique a string de conexão: {CONNECTION_STRING}")
    print("Certifique-se de que o MariaDB está rodando e as credenciais/driver estão corretos.")
    exit()

# Criação do Toolkit (Ferramentas para o Agente)
toolkit = SQLDatabaseToolkit(db=db, llm=llm)

# Criação do Agente SQL
agent_executor = create_sql_agent(
    llm=llm,
    toolkit=toolkit,
    verbose=True,
    # formato de raciocínio baseado em texto puro (ReAct)
    agent_type="zero-shot-react-description",
  
    agent_executor_kwargs={
        "handle_parsing_errors": True,
        "system_message": SystemMessage(content=CUSTOM_SYSTEM_MESSAGE)
    }
)

# =================================================================
# 3. CONSULTA (INTERAÇÃO DO USUÁRIO)
# =================================================================

question_1 = "(use a tabela ps_endpoints) Quantos endpoints temos criados no Pabx?"

print("\n" + "="*80)
print(f"PERGUNTA: {question_1}")
print("="*80)

try:
    # O Agente raciocina, gera o SQL, executa no MariaDB e responde.
    response_1 = agent_executor.invoke({"input": question_1})
    
    print("\n--- RESPOSTA FINAL DA IA ---")
    print(response_1['output'])
    print("---------------------------\n")

except Exception as e:
    print("\n!!! O Agente falhou ao executar a consulta. !!!")
    print("Verifique o log detalhado acima (verbose=True) para ver o SQL gerado pelo LLM.")
    print(f"Erro: {e}")

# Exemplo de consulta de Schema
question_2 = "(use a tabela cdr) Quantas ligações foram recebidas na primeira semana do mês de janeiro de 2025?"
print("\n" + "="*80)
print(f"PERGUNTA: {question_2}")
print("="*80)

try:
    response_2 = agent_executor.invoke({"input": question_2})
    
    print("\n--- RESPOSTA FINAL DA IA ---")
    print(response_2['output'])
    print("---------------------------\n")

except Exception as e:
    print(f"\nErro ao listar tabelas: {e}")

question_3 = "(a tabela cdr) Quantas chamadas foram realizadas no mês de janeiro de 2025?"
print("\n" + "="*80)
print(f"PERGUNTA: {question_3}")
print("="*80)

try:
    response_3 = agent_executor.invoke({"input": question_3})
    
    print("\n--- RESPOSTA FINAL DA IA ---")
    print(response_3['output'])
    print("---------------------------\n")

except Exception as e:
    print(f"\nErro ao listar tabelas: {e}")
