# Agente SQL para MariaDB

Esse exemplo demonstra um agente de IA construído com LangChain e conectado a um banco MariaDB local. O foco está em permitir que o agente gere e execute consultas `SELECT` em um conjunto de tabelas relacionadas ao PBX Asterisk/PJSIP, seguindo regras rígidas de segurança definidas no prompt de sistema.

## Fluxo do projeto

1. **Configuração de ambiente**
   - Define variáveis fixas para conexão (`DB_HOST`, `DB_PORT`, `DB_NAME`, `DB_USER`, `DB_PASSWORD`).
   - Define o endpoint local do LLM (`LLM_API_BASE`) e monta a string de conexão `mysql+mysqldb://`.

2. **Instância do LLM e conexão com o banco**
   - Cria um `ChatOpenAI` com modelo "IGNORED" (espera-se que o proxy local redirecione corretamente) e configurações de temperatura, tokens e base URL.
   - Reusa `SQLDatabase.from_uri` para estabelecer a conexão e extrair o schema do MariaDB.
   - Caso haja falha, exibe uma mensagem detalhada e encerra o processo.

3. **Toolkit e Agente**
   - Constrói o `SQLDatabaseToolkit` passando a conexão e o LLM.
   - Usa `create_sql_agent` com o tipo `zero-shot-react-description` para utilizar o padrão ReAct.
   - Injeta `SystemMessage` com instruções de segurança, escopo e formato de resposta (Thought/Action/Observation).

4. **Execução de consultas de exemplo**
   - Três perguntas já definidas demonstram o ciclo: o agente recebe a pergunta, gera o SQL, consulta o MariaDB e retorna a resposta.
   - Cada bloco está envolto em `try/except` para capturar falhas e imprimir logs úteis (`verbose=True`).

## Como usar

1. Configure o MariaDB e crie as tabelas esperadas (`ps_endpoints`, `cdr`, `PBX_QUEUEMON`, etc.).
2. Ajuste as variáveis de conexão e o `LLM_API_BASE`/`openai_api_key` conforme seu ambiente.
3. Ative o ambiente virtual (`venv`) e instale dependências: `langchain-{{...}}` (conforme o requirements do projeto).
4. Execute `python agent_mariadb.py`; o agente irá mostrar os prompts, as queries geradas e as respostas finais.

## Pontos importantes

- O agente nunca deve executar comandos `DROP`, `DELETE` ou `UPDATE` sem permissão explícita; apenas `SELECT`.
- O prompt de sistema define tabelas e domínios específicos (ramais, dialplan, estatísticas de fila e ligações).
- O formato de raciocínio obrigatório é `Thought/Action/Observation`, garantindo transparência na geração de SQL.

## Possíveis evoluções

1. Receber perguntas do usuário em tempo real (CLI ou web).
2. Gerar relatórios automatizados combinando múltiplas perguntas.
3. Implementar camadas de auditoria e logging de segurança adicional.

## Obs:
1. Documentação gerada por I.A.
