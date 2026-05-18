import os
import sys
import json
import requests
from dotenv import load_dotenv

if sys.stdout.encoding and sys.stdout.encoding.lower() != "utf-8":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stdin.reconfigure(encoding="utf-8")

load_dotenv()

OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY", "SUA_CHAVE_AQUI")
OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"
MODEL = "deepseek/deepseek-v4-flash:free"

SEXO_OPCOES = {"1": "Masculino", "2": "Feminino", "3": "Outro"}
SITUACAO_OPCOES = {
    "1": "Aposentado",
    "2": "Ativo (trabalhando e contribuindo)",
    "3": "Afastado (sem contribuir)",
    "4": "Nunca contribuiu ao INSS",
}


def linha(char="─", largura=60):
    print(char * largura)


def cabecalho():
    linha("═")
    print("  TRIAGEM JURÍDICA PREVIDENCIÁRIA")
    print("  Sistema de Análise de Benefícios do INSS")
    linha("═")
    print()


def escolher_opcao(titulo, opcoes):
    print(f"\n{titulo}")
    for chave, valor in opcoes.items():
        print(f"  [{chave}] {valor}")
    while True:
        escolha = input("  Opção: ").strip()
        if escolha in opcoes:
            return opcoes[escolha]
        print("  Opção inválida. Tente novamente.")


def coletar_dados():
    print("Preencha os dados do cliente para a triagem:\n")
    linha()

    nome = ""
    while not nome:
        nome = input("Nome completo: ").strip()
        if not nome:
            print("  Nome não pode ser vazio.")

    idade_str = ""
    while True:
        idade_str = input("Idade: ").strip()
        if idade_str.isdigit() and 0 < int(idade_str) < 130:
            idade = int(idade_str)
            break
        print("  Informe uma idade válida (número inteiro).")

    sexo = escolher_opcao("Sexo:", SEXO_OPCOES)

    profissao = ""
    while not profissao:
        profissao = input("\nProfissão / Ocupação: ").strip()
        if not profissao:
            print("  Profissão não pode ser vazia.")

    tempo_contribuicao = input(
        "\nTempo de contribuição ao INSS (ex: 15 anos, 8 meses, nenhum): "
    ).strip() or "Não informado"

    situacao = escolher_opcao("Situação atual:", SITUACAO_OPCOES)

    beneficio_atual = ""
    while not beneficio_atual:
        beneficio_atual = input(
            "\nRecebe algum benefício atualmente? Se sim, qual? (ou 'Não'): "
        ).strip()
        if not beneficio_atual:
            print("  Campo obrigatório.")

    motivo = ""
    while not motivo:
        motivo = input("\nMotivo da consulta (descreva com detalhes): ").strip()
        if not motivo:
            print("  O motivo da consulta não pode ser vazio.")

    doenca = input(
        "\nPossui alguma doença ou limitação física? Se sim, descreva (ou 'Não'): "
    ).strip() or "Não informado"

    return {
        "nome": nome,
        "idade": idade,
        "sexo": sexo,
        "profissao": profissao,
        "tempo_contribuicao": tempo_contribuicao,
        "situacao": situacao,
        "beneficio_atual": beneficio_atual,
        "motivo": motivo,
        "doenca": doenca,
    }


def montar_prompt(dados):
    return f"""Você é um advogado especialista em Direito Previdenciário brasileiro com amplo conhecimento em benefícios do INSS, legislação previdenciária (Lei 8.213/91, Decreto 3.048/99) e jurisprudência do STJ e TRF.

Realize uma triagem jurídica previdenciária completa com base nos dados do cliente abaixo e forneça uma análise estruturada.

--- DADOS DO CLIENTE ---
Nome: {dados['nome']}
Idade: {dados['idade']} anos
Sexo: {dados['sexo']}
Profissão: {dados['profissao']}
Tempo de contribuição ao INSS: {dados['tempo_contribuicao']}
Situação atual: {dados['situacao']}
Benefício atual: {dados['beneficio_atual']}
Doença ou limitação física: {dados['doenca']}
Motivo da consulta: {dados['motivo']}
------------------------

Com base nessas informações, forneça a análise nos seguintes tópicos, usando exatamente estes títulos:

**VIABILIDADE DO CASO:** (Alta / Média / Baixa — justifique brevemente)

**TIPO DE AÇÃO RECOMENDADA:** (nome do benefício ou ação jurídica mais adequada)

**PROBABILIDADE DE ÊXITO:** (percentual estimado com justificativa)

**DOCUMENTOS NECESSÁRIOS:** (lista numerada dos documentos essenciais)

**PRAZO ESTIMADO:** (tempo estimado para resolução administrativa ou judicial)

**PONTOS FORTES DO CASO:** (lista dos argumentos favoráveis)

**ALERTAS IMPORTANTES:** (riscos, prazos decadenciais, prescrição, pontos de atenção)

**PRÓXIMOS PASSOS:** (ações práticas e imediatas recomendadas ao cliente)

Seja objetivo, técnico e use linguagem que o advogado responsável possa compreender facilmente. Base sua análise na legislação e jurisprudência brasileira vigente."""


def chamar_api(prompt):
    if OPENROUTER_API_KEY in ("SUA_CHAVE_AQUI", ""):
        print("\n[ERRO] Chave da API não configurada.")
        print("  Configure a variável OPENROUTER_API_KEY no arquivo .env ou no topo do script.")
        sys.exit(1)

    headers = {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "Content-Type": "application/json",
        "HTTP-Referer": "https://github.com/triagem-previdenciaria",
        "X-Title": "Triagem Previdenciária",
    }

    payload = {
        "model": MODEL,
        "messages": [{"role": "user", "content": prompt}],
        "temperature": 0.3,
        "max_tokens": 2048,
    }

    print("\n  Consultando IA... aguarde.\n")

    try:
        response = requests.post(
            OPENROUTER_URL, headers=headers, json=payload, timeout=60
        )
        response.raise_for_status()
        data = response.json()
        return data["choices"][0]["message"]["content"]
    except requests.exceptions.Timeout:
        print("[ERRO] Tempo de resposta esgotado. Tente novamente.")
        sys.exit(1)
    except requests.exceptions.HTTPError as e:
        codigo = e.response.status_code
        if codigo == 401:
            print("[ERRO 401] Chave de API inválida ou não autorizada.")
        elif codigo == 429:
            print("[ERRO 429] Limite de requisições atingido. Aguarde antes de tentar novamente.")
        else:
            print(f"[ERRO HTTP {codigo}] {e.response.text}")
        sys.exit(1)
    except requests.exceptions.ConnectionError:
        print("[ERRO] Sem conexão com a internet ou servidor inacessível.")
        sys.exit(1)
    except (KeyError, json.JSONDecodeError) as e:
        print(f"[ERRO] Resposta inesperada da API: {e}")
        sys.exit(1)


def exibir_resultado(dados, analise):
    print()
    linha("═")
    print("  RESULTADO DA TRIAGEM PREVIDENCIÁRIA")
    linha("═")
    print(f"  Cliente: {dados['nome']}  |  Idade: {dados['idade']} anos  |  {dados['sexo']}")
    linha()
    print()

    secoes = [
        "VIABILIDADE DO CASO",
        "TIPO DE AÇÃO RECOMENDADA",
        "PROBABILIDADE DE ÊXITO",
        "DOCUMENTOS NECESSÁRIOS",
        "PRAZO ESTIMADO",
        "PONTOS FORTES DO CASO",
        "ALERTAS IMPORTANTES",
        "PRÓXIMOS PASSOS",
    ]

    texto = analise

    for secao in secoes:
        marcador_negrito = f"**{secao}:**"
        marcador_simples = f"{secao}:"

        if marcador_negrito in texto:
            partes = texto.split(marcador_negrito, 1)
        elif marcador_simples in texto:
            partes = texto.split(marcador_simples, 1)
        else:
            continue

        before = partes[0]
        after = partes[1]

        proximo_inicio = len(after)
        for prox in secoes:
            for marcador in (f"**{prox}:**", f"{prox}:"):
                idx = after.find(marcador)
                if idx != -1 and idx < proximo_inicio:
                    proximo_inicio = idx

        conteudo = after[:proximo_inicio].strip()
        conteudo = conteudo.replace("**", "").strip()

        print(f"  {secao}")
        linha("─", 60)
        for linha_texto in conteudo.splitlines():
            linha_texto = linha_texto.strip()
            if linha_texto:
                print(f"  {linha_texto}")
        print()

    linha("═")
    print("  Triagem concluída. Esta análise não substitui consulta jurídica formal.")
    linha("═")
    print()


def main():
    cabecalho()

    try:
        dados = coletar_dados()
    except KeyboardInterrupt:
        print("\n\nOperação cancelada pelo usuário.")
        sys.exit(0)

    print()
    linha()
    print("  Dados coletados. Iniciando análise previdenciária...")
    linha()

    prompt = montar_prompt(dados)
    analise = chamar_api(prompt)
    exibir_resultado(dados, analise)


if __name__ == "__main__":
    main()
