# Triagem Jurídica Previdenciária

Script Python para triagem automática de casos previdenciários usando IA via OpenRouter.

## O que o script faz

1. Coleta dados do cliente via terminal (nome, idade, tempo de contribuição, situação, doenças etc.)
2. Monta um prompt jurídico especializado em Direito Previdenciário brasileiro
3. Envia para a API do OpenRouter usando o modelo `meta-llama/llama-3.1-8b-instruct:free`
4. Exibe no terminal uma análise completa com viabilidade, tipo de ação, documentos necessários e próximos passos

## Pré-requisitos

- Python 3.8 ou superior
- Conta no [OpenRouter](https://openrouter.ai) (gratuita) para obter a chave de API

## Instalação

### 1. Clone ou baixe o projeto

```bash
git clone <url-do-repo>
cd triagem-previdenciaria
```

### 2. Crie um ambiente virtual (recomendado)

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# Linux / macOS
source venv/bin/activate
```

### 3. Instale as dependências

```bash
pip install requests python-dotenv
```

## Configuração

### 1. Obtenha sua chave de API

- Acesse [https://openrouter.ai/keys](https://openrouter.ai/keys)
- Crie uma conta gratuita e gere uma chave de API

### 2. Configure a variável de ambiente

Copie o arquivo de exemplo e preencha sua chave:

```bash
cp .env.example .env
```

Edite o arquivo `.env`:

```
OPENROUTER_API_KEY=sk-or-v1-xxxxxxxxxxxxxxxxxxxxxxxx
```

> **Alternativa:** Você também pode editar diretamente o topo do arquivo `triagem_previdenciaria.py` e substituir `"SUA_CHAVE_AQUI"` pela sua chave. Não recomendado para uso em produção.

## Como usar

```bash
python triagem_previdenciaria.py
```

O script vai guiar você pelas perguntas sobre o cliente e, ao final, exibir a análise jurídica previdenciária formatada no terminal.

### Exemplo de saída

```
════════════════════════════════════════════════════════════
  RESULTADO DA TRIAGEM PREVIDENCIÁRIA
════════════════════════════════════════════════════════════
  Cliente: João da Silva  |  Idade: 58 anos  |  Masculino
────────────────────────────────────────────────────────────

  VIABILIDADE DO CASO
────────────────────────────────────────────────────────────
  Alta — Cliente possui tempo de contribuição suficiente...

  TIPO DE AÇÃO RECOMENDADA
────────────────────────────────────────────────────────────
  Aposentadoria por Tempo de Contribuição / Aposentadoria Programada
...
```

## Modelo de IA utilizado

- **Modelo:** `meta-llama/llama-3.1-8b-instruct:free`
- **Provedor:** OpenRouter
- **Custo:** Gratuito (dentro dos limites do plano free do OpenRouter)

Para usar um modelo diferente, edite a variável `MODEL` no topo do arquivo `triagem_previdenciaria.py`.

## Estrutura do projeto

```
triagem-previdenciaria/
├── triagem_previdenciaria.py   # Script principal
├── .env                        # Sua chave de API (não versionar)
├── .env.example                # Modelo do arquivo .env
└── README.md                   # Este arquivo
```

## Aviso legal

Esta ferramenta é um auxílio para triagem inicial e **não substitui** a análise de um advogado especializado. As informações geradas pela IA devem ser validadas por um profissional habilitado antes de qualquer orientação ao cliente.
