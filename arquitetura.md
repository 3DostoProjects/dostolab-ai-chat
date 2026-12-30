# Arquitetura Resumida — DostoLab AI Chat

## 1. Objetivo
Este documento descreve resumidamente a arquitetura e o funcionamento interno do projeto para facilitar **manutenções futuras**, **expansões** e **entendimento rápido do sistema**.

---

## 2. Visão geral da arquitetura
O projeto é dividido em camadas simples:

1. **Interface (Streamlit)**
2. **Serviços de chat/OpenAI**
3. **Persistência local (SQLite)**
4. **Leitura e processamento de arquivos**
5. **Busca semântica com embeddings**
6. **Exportação de dados**

O arquivo principal é `app.py`, que orquestra o fluxo inteiro.

---

## 3. Fluxo principal de execução
### 3.1 Inicialização
Ao iniciar o app:
- carrega `.env`;
- inicializa o SQLite;
- monta estados de sessão do Streamlit;
- aplica CSS customizado;
- renderiza sidebar e área principal.

### 3.2 Envio de mensagem
Quando o usuário envia uma mensagem:
1. a mensagem é gravada no SQLite;
2. o sistema verifica se precisa resumir histórico antigo;
3. se houver arquivos indexados, faz recuperação semântica por embeddings;
4. monta o contexto final;
5. chama a OpenAI;
6. exibe a resposta no chat;
7. grava a resposta no SQLite.

---

## 4. Responsabilidade de cada módulo
### `app.py`
Camada de orquestração.
Responsável por:
- layout geral;
- sidebar;
- chat;
- fluxo de envio;
- integração entre banco, arquivos, embeddings e OpenAI.

### `src/config.py`
Centraliza:
- caminhos do projeto;
- nomes do app;
- modelos padrão;
- variáveis de ambiente.

### `src/database.py`
Responsável pelo SQLite:
- criação de tabelas;
- salvar conversas e mensagens;
- salvar resumo automático;
- busca no histórico;
- estatísticas do banco;
- dataset para exportação.

### `src/file_reader.py`
Responsável por:
- leitura de formatos suportados;
- normalização do texto;
- truncamento preventivo;
- chunking dos arquivos.

### `src/openai_service.py`
Responsável pela integração com a OpenAI:
- Responses API normal;
- streaming de resposta;
- geração de resumo automático;
- criação de embeddings.

### `src/vector_search.py`
Responsável pela busca semântica local:
- montar índice vetorial em memória;
- comparar consulta com chunks;
- calcular similaridade cosseno;
- retornar os chunks mais relevantes.

### `src/chat_service.py`
Responsável por:
- perfis de prompt;
- prompt base do sistema;
- montagem do contexto final;
- atualização do resumo automático.

### `src/export_service.py`
Responsável por:
- exportar conversa atual ou histórico completo;
- gerar TXT, MD, JSON, YAML e PDF.

### `src/ui.py`
Responsável por:
- identidade visual;
- componentes visuais HTML/CSS auxiliares;
- badges, métricas e estados vazios.

---

## 5. Banco de dados
O SQLite usa três blocos principais de informação:

### 5.1 `conversations`
Guarda metadados da conversa:
- título;
- data de criação;
- data de atualização.

### 5.2 `messages`
Guarda cada mensagem:
- conversa associada;
- papel (`user` ou `assistant`);
- conteúdo;
- modelo;
- timestamp.

### 5.3 `conversation_summaries`
Guarda o resumo consolidado do histórico antigo:
- texto do resumo;
- último `message_id` coberto pelo resumo;
- data de atualização.

---

## 6. Estratégia de contexto
O projeto usa uma estratégia híbrida:

1. **mensagens recentes**
2. **resumo automático do histórico antigo**
3. **chunks relevantes recuperados por embeddings**

Isso reduz volume de contexto bruto e melhora foco da resposta.

---

## 7. Arquivos e embeddings
Quando arquivos são enviados:
- o conteúdo é lido;
- o texto é dividido em chunks;
- os chunks podem receber embeddings;
- os vetores ficam em memória de sessão;
- a consulta do usuário também recebe embedding;
- o sistema recupera os chunks semanticamente mais próximos.

### Observação importante
O índice vetorial atual é **local à sessão do Streamlit** e não é persistido no SQLite.
Isso simplifica o projeto e evita complexidade desnecessária.

---

## 8. Streaming
Quando o streaming está ativo:
- a resposta é exibida gradualmente;
- o usuário vê o texto surgindo no chat;
- ao final, o conteúdo consolidado é salvo no SQLite.

Se o streaming falhar ou vier vazio, o sistema pode recorrer ao modo tradicional de resposta completa.

---

## 9. Busca no histórico
A busca no histórico acontece direto no SQLite.
Filtros suportados:
- termo;
- modelo;
- data inicial;
- data final.

O resultado mostra trechos e permite reabrir a conversa correspondente.

---

## 10. Exportação
A exportação consome um dataset estruturado do banco e converte para:
- TXT
- Markdown
- JSON
- YAML
- PDF

Escopos:
- conversa atual;
- todo o histórico.

---

## 11. Pontos importantes para manutenção
### 11.1 Troca de modelo
A troca é simples e fica concentrada na configuração da interface e nas variáveis de ambiente.

### 11.2 Adição de novos perfis
Adicionar novo perfil exige alterar apenas o dicionário `PROMPT_PROFILES` em `src/chat_service.py`.

### 11.3 Novos formatos de arquivo
Para suportar novos formatos, o ponto principal é `src/file_reader.py`.

### 11.4 Evolução do mecanismo semântico
Se futuramente quiser persistir embeddings em disco ou usar um banco vetorial, o ponto natural de evolução é `src/vector_search.py`.

### 11.5 Evolução do contexto
Se quiser resumir com outra estratégia, compressão incremental ou memória longa, o ponto principal é `src/chat_service.py`.

---

## 12. Riscos e limitações atuais
- streaming depende do comportamento atual da SDK/OpenAI;
- extração de PDF pode variar conforme o arquivo;
- embeddings aumentam custo e latência;
- índice vetorial não persiste entre sessões;
- resumo automático adiciona chamadas extras à OpenAI.

---

## 13. Caminho recomendado de evolução
Em uma próxima fase, as evoluções mais naturais são:
1. persistência do índice vetorial;
2. busca híbrida lexical + semântica;
3. autenticação local;
4. múltiplos projetos/workspaces;
5. filtros avançados por tags;
6. avaliações de qualidade de resposta.

---

## 14. Conclusão
A arquitetura atual foi desenhada para ser:
- simples;
- modular;
- fácil de manter;
- pronta para crescimento gradual.

Ela já cobre uma base forte de uso real sem cair em complexidade excessiva.

---

**Dostoiewsky Carvalho** | [DostoLab Tecnologia LTDA](https://dostolab.com.br)
