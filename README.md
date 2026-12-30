# DostoLab AI Chat

Chat técnico com inteligência artificial que roda no seu computador, lê os seus arquivos e guarda o histórico em um banco local.

Material aberto e gratuito para consulta, estudo e download. É a minha forma de retribuir o que aprendi com a comunidade open source.

## O que faz

- Conversa com os modelos da OpenAI, com a resposta aparecendo aos poucos na tela.
- Lê arquivos MD, TXT, PDF, PY, C, CPP, JSON, YAML, CSV e DOCX e usa só os trechos que têm a ver com a pergunta (busca semântica com embeddings).
- Guarda as conversas em SQLite, com busca por termo, modelo e data.
- Resume o histórico antigo para gastar menos em conversas longas.
- Traz perfis prontos: Python, C embarcado, ESPHome, documentação técnica, revisão de código e assuntos diversos.
- Exporta em TXT, MD, JSON, YAML e PDF.

## Tecnologias

Python, Streamlit, OpenAI (Responses API e embeddings) e SQLite.

## Como usar

1. Baixe o projeto e abra a pasta no terminal.
2. Crie e ative um ambiente virtual:

   ```bash
   python -m venv .venv
   source .venv/bin/activate
   ```

   No Windows, ative com `.venv\Scripts\activate`.
3. Instale as bibliotecas:

   ```bash
   pip install -r requirements.txt
   ```
4. Copie `.env.example` para `.env` e coloque a sua chave da OpenAI. Se preferir, digite a chave na própria tela.
5. Rode:

   ```bash
   streamlit run app.py
   ```

## Observações

- O uso da OpenAI é pago e sai da sua conta. Embeddings e resumo automático fazem chamadas extras.
- As perguntas e os trechos dos arquivos são enviados à OpenAI. O histórico fica só no seu computador, em `data/`.
- A lista de modelos em `src/config.py` é de março de 2026. Confira quais estão disponíveis na sua conta.
- É um aplicativo de uso local, sem tela de login. Não o deixe aberto na internet.

## Documentação

- [Manual de uso](manual.md)
- [Arquitetura](arquitetura.md)

## Licença

MIT. Veja o arquivo [LICENSE](LICENSE).

---

**Dostoiewsky Carvalho** | [DostoLab Tecnologia LTDA](https://dostolab.com.br)
