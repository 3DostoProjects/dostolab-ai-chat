# Manual de Uso — DostoLab AI Chat

## 1. O que é o app
O **DostoLab AI Chat** é um aplicativo local em **Python + Streamlit** para conversar com a OpenAI com foco em programação, documentação técnica e uso de arquivos como contexto.

Ele oferece:
- chat com **Markdown** e **blocos de código**;
- **streaming** de resposta;
- **perfis de prompt**;
- **upload e leitura** de vários formatos;
- **busca semântica com embeddings** sobre os arquivos enviados;
- **resumo automático** do histórico antigo;
- **SQLite** para histórico persistente;
- **busca no histórico**;
- **exportação** em TXT, MD, JSON, YAML e PDF.

---

## 2. Como instalar e rodar no VS Code

### 2.1 Abrir o projeto
Abra a pasta do projeto no **VS Code**.

### 2.2 Criar ambiente virtual
```bash
python -m venv .venv
```

### 2.3 Ativar o ambiente virtual
#### Windows PowerShell
```powershell
.venv\Scripts\Activate.ps1
```

#### Windows CMD
```cmd
.venv\Scripts\activate.bat
```

#### Linux/macOS
```bash
source .venv/bin/activate
```

### 2.4 Instalar dependências
```bash
pip install -r requirements.txt
```

### 2.5 Configurar a API Key
Você pode usar de duas formas.

#### Opção A — pela interface
Na sidebar, selecione **Digitar na interface** e cole a chave.

**Importante:** essa chave fica apenas na **sessão atual** do navegador/Streamlit.

#### Opção B — pelo `.env`
1. copie `.env.example` para `.env`;
2. preencha `OPENAI_API_KEY`.

Exemplo:
```env
OPENAI_API_KEY=sua_chave_aqui
DEFAULT_OPENAI_MODEL=gpt-4.1
OPENAI_EMBEDDING_MODEL=text-embedding-3-small
DEFAULT_PROMPT_PROFILE=Programação Python
```

### 2.6 Rodar o app
```bash
streamlit run app.py
```

---

## 3. Como usar o aplicativo

### 3.1 Sidebar — OpenAI
Na seção **OpenAI** você define:
- origem da API Key;
- modelo de chat;
- perfil de prompt.

#### Modelos
Você pode:
- escolher um modelo pronto da lista;
- usar **Outro (digitar manualmente)** para informar qualquer modelo.

#### Perfis de prompt
Perfis incluídos:
- Programação Python
- C embarcado
- ESPHome
- Documentação técnica
- Code review
- Assuntos diversos

Esses perfis ajustam o comportamento base do assistente sem exigir edição de código.

---

## 4. Preferências
Na seção **Preferências** você pode ativar ou desativar:
- **Streaming de resposta**
- **Busca semântica com embeddings**
- **Resumo automático do histórico**
- **Mostrar painéis técnicos**

Também pode ajustar:
- quantidade de mensagens recentes mantidas no contexto;
- ponto de disparo do resumo automático;
- quantidade de chunks recuperados por embeddings;
- modelo de embeddings.

### 4.1 O que cada preferência faz
#### Streaming de resposta
Mostra a resposta surgindo gradualmente no chat.

#### Busca semântica com embeddings
Quando há arquivos carregados, o app:
1. quebra o conteúdo em chunks;
2. gera embeddings;
3. compara sua pergunta com os chunks;
4. envia ao modelo apenas os trechos mais relevantes.

Resultado: contexto mais limpo e respostas mais precisas.

#### Resumo automático do histórico
Quando a conversa cresce além do limite configurado, o app resume as mensagens antigas e mantém apenas:
- o resumo consolidado;
- as mensagens recentes.

Resultado:
- menos contexto bruto enviado;
- menor custo;
- melhor continuidade em conversas longas.

#### Mostrar painéis técnicos
Exibe painéis extras com:
- resumo automático atual;
- chunks recuperados por embeddings;
- scores aproximados.

---

## 5. Upload e leitura de arquivos
Formatos suportados:
- `.md`
- `.txt`
- `.pdf`
- `.py`
- `.c`
- `.cpp`
- `.json`
- `.yaml`
- `.yml`
- `.csv`
- `.docx`

### 5.1 Como funciona
Ao enviar arquivos, o app:
1. lê o conteúdo;
2. normaliza o texto;
3. quebra em chunks;
4. exibe um relatório na sidebar;
5. se embeddings estiverem ativos, indexa semanticamente esses chunks.

### 5.2 Observações importantes
- PDFs podem ter extração parcial dependendo da estrutura interna.
- Arquivos muito grandes podem ser truncados para manter o app leve.
- O contexto dos arquivos vale para a **sessão atual**.

---

## 6. Chat e experiência de programação
O chat foi pensado para uso técnico.

Ele:
- renderiza **Markdown**;
- preserva **blocos de código**;
- favorece respostas bem identadas;
- funciona bem para copiar e colar código.

Casos ideais:
- revisão de código;
- geração de funções;
- explicação de erros;
- refatoração;
- documentação;
- análise de arquivos técnicos.

---

## 7. Histórico em SQLite
Banco local:
```text
data/dostolab_ai_chat.db
```

O SQLite salva:
- conversas;
- mensagens do usuário;
- respostas do assistente;
- modelo usado;
- timestamps;
- resumo automático consolidado por conversa.

---

## 8. Busca no histórico SQLite
Existe uma seção própria para pesquisar no banco.

Você pode filtrar por:
- termo;
- modelo;
- data inicial;
- data final.

### 8.1 Como usar
1. digite um termo opcional;
2. selecione um modelo opcional;
3. ajuste datas se quiser;
4. clique em **Pesquisar histórico**;
5. use o botão **Abrir conversa** no resultado desejado.

---

## 9. Exportação
O app permite exportar:
- **conversa atual** ou **todo o histórico**;
- formatos **TXT**, **MD**, **JSON**, **YAML** e **PDF**.

### 9.1 Como usar
1. vá à seção **Exportação**;
2. escolha o escopo;
3. escolha o formato;
4. clique em **Baixar exportação**.

### 9.2 Quando usar cada formato
- **TXT**: leitura simples e backup rápido
- **MD**: documentação e versionamento
- **JSON**: integração com scripts
- **YAML**: leitura humana estruturada
- **PDF**: arquivamento e compartilhamento

---

## 10. Conversas salvas
Na seção **Conversas** você pode:
- criar nova conversa;
- atualizar a lista;
- alternar entre as conversas salvas.

### 10.1 Renomear uma conversa
Na seção **Conversas** da barra lateral:
- selecione a conversa desejada;
- abra **Gerenciar conversa ativa**;
- digite o novo nome em **Novo nome da conversa**;
- clique em **Renomear**.

Use nomes curtos e claros para facilitar a organização do histórico.

### 10.2 Apagar uma conversa individual
Na seção **Conversas** da barra lateral:
- selecione a conversa que deseja remover;
- abra **Gerenciar conversa ativa**;
- marque **Confirmar exclusão desta conversa**;
- clique em **Apagar esta conversa**.

Observações:
- apenas a conversa ativa selecionada será removida;
- as mensagens ligadas a ela também serão apagadas;
- o restante do histórico permanece intacto;
- se existirem outras conversas, o app seleciona automaticamente outra conversa após a exclusão.

---

## 11. Reset do banco
Há um botão visível para apagar todos os dados do SQLite.

### 11.1 Como funciona
Antes de apagar, é obrigatório marcar:
- **Confirmar limpeza total do banco**

Depois disso, ao clicar em **Apagar dados do SQLite**, o app remove:
- mensagens;
- conversas;
- resumos automáticos.

---

## 12. Indicadores visuais e microinterações
O app mostra:
- banner de status da API Key;
- status de arquivos carregados;
- status de embeddings;
- badges de modelo, perfil, streaming, embeddings e resumo automático;
- cartões de métricas com total de conversas, mensagens, tamanho do banco e chunks indexados.

Esses elementos ajudam na operação e manutenção diária.

---

## 13. Estrutura principal do projeto
- `app.py` → orquestra a interface e os fluxos principais
- `src/config.py` → configurações e variáveis de ambiente
- `src/database.py` → SQLite, histórico, busca e estatísticas
- `src/file_reader.py` → leitura e chunking dos arquivos
- `src/openai_service.py` → integração com Responses API e embeddings
- `src/vector_search.py` → índice vetorial local e recuperação semântica
- `src/chat_service.py` → prompt base, perfis e resumo automático
- `src/export_service.py` → exportações TXT/MD/JSON/YAML/PDF
- `src/ui.py` → CSS e componentes visuais auxiliares
- `manual.md` → guia de uso
- `arquitetura.md` → visão resumida de arquitetura e manutenção

---

## 14. Boas práticas de uso local
- use sempre o `.venv`;
- prefira guardar a chave no `.env`;
- não suba o `.env` para Git;
- exporte conversas importantes periodicamente;
- mantenha arquivos de contexto objetivos;
- em conversas muito longas, deixe o resumo automático ligado.

---

## 15. Fluxo recomendado de uso
1. abrir o app;
2. carregar a API Key;
3. escolher modelo e perfil;
4. enviar arquivos se houver contexto relevante;
5. conversar normalmente;
6. usar busca no histórico quando necessário;
7. exportar resultados importantes.

---

## 16. Encerramento
O projeto está preparado como base real de desenvolvimento local e manutenção futura.
Para entender melhor a estrutura interna e o fluxo técnico do sistema, consulte também o arquivo **`arquitetura.md`**.

---

**Dostoiewsky Carvalho** | [DostoLab Tecnologia LTDA](https://dostolab.com.br)
