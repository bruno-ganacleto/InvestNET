"""
Motor de cálculo do InvestNET.

Pode ser usado de duas formas:
  * Importado pelo Flask (app.py):  from calculoCDI import simular
  * No terminal, como antes:        python calculoCDI.py
"""
import math
from calendar import monthrange
from datetime import datetime

# ---------------------------------------------------------------
# Premissas (hipotéticas — ajuste conforme o cenário atual)
# ---------------------------------------------------------------
CDI_ANUAL = 13.65          # % a.a.
SELIC_ANUAL = 13.75        # % a.a. (CDI fica ~0,10 abaixo da Selic)
CUSTODIA_B3 = 0.20         # % a.a. cobrada pela B3 no Tesouro Selic
POUPANCA_MENSAL = 0.5      # % a.m. (regra para Selic > 8,5% a.a.; TR = 0)
DIAS_UTEIS_ANO = 252
DIAS_UTEIS_MES = 21        # estimativa usada no script original
DIAS_CORRIDOS_MES = 30     # usado só para achar a alíquota do IR

SIMBOLOS = {"BRL": "R$", "USD": "$", "EUR": "€"}

LIMITE_MESES = 600
LIMITE_VALOR = 1_000_000_000_000


# ---------------------------------------------------------------
# Funções auxiliares
# ---------------------------------------------------------------
def aliquota_ir(dias):
    """Tabela regressiva do Imposto de Renda (incide só sobre o lucro)."""
    if dias <= 180:
        return 0.225
    if dias <= 360:
        return 0.20
    if dias <= 720:
        return 0.175
    return 0.15


def taxa_diaria(taxa_anual_pct):
    """Converte taxa anual (%) em taxa diária útil (fração)."""
    return (1 + taxa_anual_pct / 100) ** (1 / DIAS_UTEIS_ANO) - 1


def formatar_moeda(valor, moeda="BRL"):
    texto = f"{valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return f"{SIMBOLOS.get(moeda, 'R$')} {texto}"


def formatar_taxa(taxa_pct):
    return f"{taxa_pct:.2f}".replace(".", ",") + "% a.a."


def _lotes(valor_inicial, aporte_mensal, meses):
    """
    Cada dinheiro aplicado é um "lote" com sua própria idade, porque o IR
    regressivo depende de quanto tempo cada aporte ficou investido.
    Aporte inicial em t=0; aportes mensais ao fim de cada mês (1..meses).
    Retorna lista de (valor, meses_aplicado).
    """
    lotes = [(valor_inicial, meses)]
    lotes += [(aporte_mensal, meses - m) for m in range(1, meses + 1)]
    return lotes


def projetar_renda_fixa(valor_inicial, aporte_mensal, meses, taxa_dia, tributado=True):
    """Projeta CDB / Tesouro / CDI. taxa_dia = rendimento por dia útil (fração)."""
    investido = valor_inicial + aporte_mensal * meses
    montante = 0.0
    for valor, idade in _lotes(valor_inicial, aporte_mensal, meses):
        final = valor * (1 + taxa_dia) ** (idade * DIAS_UTEIS_MES)
        lucro = final - valor
        if tributado:
            lucro *= 1 - aliquota_ir(idade * DIAS_CORRIDOS_MES)
        montante += valor + lucro
    return investido, montante


def projetar_poupanca(valor_inicial, aporte_mensal, meses):
    investido = valor_inicial + aporte_mensal * meses
    montante = sum(
        valor * (1 + POUPANCA_MENSAL / 100) ** idade
        for valor, idade in _lotes(valor_inicial, aporte_mensal, meses)
    )
    return investido, montante


# ---------------------------------------------------------------
# Validação
# ---------------------------------------------------------------
def _numero(valor, nome):
    try:
        if isinstance(valor, str):
            valor = valor.strip().replace(",", ".")
        numero = float(valor)
    except (TypeError, ValueError):
        raise ValueError(f"Valor inválido em '{nome}'.")
    if not math.isfinite(numero):
        raise ValueError(f"Valor inválido em '{nome}'.")
    return numero


def validar_parametros(valor_inicial, aporte_mensal, meses, percentual_cdb, moeda="BRL"):
    valor_inicial = _numero(valor_inicial, "Aporte Inicial")
    aporte_mensal = _numero(aporte_mensal, "Aporte Mensal")
    meses = _numero(meses, "Prazo (Meses)")
    percentual_cdb = _numero(percentual_cdb, "Rentabilidade CDB (% CDI)")

    if valor_inicial < 0 or aporte_mensal < 0:
        raise ValueError("Os aportes não podem ser negativos.")
    if valor_inicial > LIMITE_VALOR or aporte_mensal > LIMITE_VALOR:
        raise ValueError("Valor de aporte alto demais.")
    if valor_inicial == 0 and aporte_mensal == 0:
        raise ValueError("Informe um aporte inicial ou mensal maior que zero.")
    if meses != int(meses) or not 1 <= meses <= LIMITE_MESES:
        raise ValueError(f"O prazo deve ser um número inteiro de 1 a {LIMITE_MESES} meses.")
    if not 0 < percentual_cdb <= 500:
        raise ValueError("A rentabilidade do CDB deve estar entre 0 e 500% do CDI.")
    if moeda not in SIMBOLOS:
        moeda = "BRL"

    return dict(
        valor_inicial=valor_inicial,
        aporte_mensal=aporte_mensal,
        meses=int(meses),
        percentual_cdb=percentual_cdb,
        moeda=moeda,
    )


# ---------------------------------------------------------------
# Simulação completa (usada pela API)
# ---------------------------------------------------------------
def simular(valor_inicial=5000, aporte_mensal=500, meses=24, percentual_cdb=115, moeda="BRL"):
    p = validar_parametros(valor_inicial, aporte_mensal, meses, percentual_cdb, moeda)
    vi, am, n, pct, moeda = (p[k] for k in
                             ("valor_inicial", "aporte_mensal", "meses", "percentual_cdb", "moeda"))

    cdi_dia = taxa_diaria(CDI_ANUAL)
    selic_anual_liq = ((1 + SELIC_ANUAL / 100) * (1 - CUSTODIA_B3 / 100) - 1) * 100

    def taxa_cdi(percentual):
        return cdi_dia * percentual / 100

    def anual_equivalente(taxa_dia):
        return ((1 + taxa_dia) ** DIAS_UTEIS_ANO - 1) * 100

    cdb_label = f"CDB {pct:g}%"
    cenarios = [
        (cdb_label, anual_equivalente(taxa_cdi(pct)),
         projetar_renda_fixa(vi, am, n, taxa_cdi(pct))),
        ("Tesouro Selic", selic_anual_liq,
         projetar_renda_fixa(vi, am, n, taxa_diaria(selic_anual_liq))),
        ("100% CDI", anual_equivalente(taxa_cdi(100)),
         projetar_renda_fixa(vi, am, n, taxa_cdi(100))),
        ("Poupança", ((1 + POUPANCA_MENSAL / 100) ** 12 - 1) * 100,
         projetar_poupanca(vi, am, n)),
        ("Sem Investir", 0.0,
         (vi + am * n, vi + am * n)),
    ]

    tabela, linha, barras, barras_fmt = [], [], [], []
    for nome, taxa_anual, (investido, montante) in cenarios:
        lucro = montante - investido
        rentab = lucro / investido * 100 if investido else 0.0
        tabela.append({
            "nome": nome,
            "taxa": formatar_taxa(taxa_anual),
            "investido": formatar_moeda(investido, moeda),
            "lucro": "+ " + formatar_moeda(lucro, moeda),
            "total": formatar_moeda(montante, moeda),
        })
        linha.append(round(rentab, 2))
        barras.append(round(montante, 2))
        barras_fmt.append(formatar_moeda(montante, moeda))

    melhor = cenarios[0][2]
    return {
        "moeda": moeda,
        "valor_inicial": vi,
        "aporte_mensal": am,
        "meses": n,
        "percentual_cdb": f"{pct:g}",
        "cdb_label": cdb_label,
        "resultado_cdb": formatar_moeda(melhor[1], moeda),
        "lucro_cdb": "+ " + formatar_moeda(melhor[1] - melhor[0], moeda),
        "dados_linha": linha,
        "dados_barras": barras,
        "barras_fmt": barras_fmt,
        "tabela_resultados": tabela,
        "premissas": {"cdi_anual": CDI_ANUAL, "selic_anual": SELIC_ANUAL},
    }


# ---------------------------------------------------------------
# Modo terminal (comportamento original do script)
# ---------------------------------------------------------------
def _cli():
    dataInicial = datetime.now()

    capital = float(input("Digite o valor que será investido: R$ "))
    percent = float(input("Digite a porcentagem do CDI (exemplo 120%): "))
    meses = int(input("Digite a quantidade de meses do investimento: "))

    taxaDia = taxa_diaria(CDI_ANUAL) * percent / 100
    diasUteis = meses * DIAS_UTEIS_MES
    valorFinal = capital * (1 + taxaDia) ** diasUteis
    rendimento = valorFinal - capital

    novoMes = dataInicial.month - 1 + meses
    anoFinal = dataInicial.year + novoMes // 12
    mesFinal = novoMes % 12 + 1
    diaFinal = min(dataInicial.day, monthrange(anoFinal, mesFinal)[1])
    dataFinal = dataInicial.replace(year=anoFinal, month=mesFinal, day=diaFinal)

    print("\n========== RESULTADO DO INVESTIMENTO ==========")
    print(f"Data inicial: {dataInicial.strftime('%d/%m/%Y')}")
    print(f"Data final: {dataFinal.strftime('%d/%m/%Y')}")
    print(f"\nCapital investido: R$ {capital:.2f}")
    print(f"CDI considerado: {CDI_ANUAL:.2f}% ao ano")
    print(f"Percentual contratado: {percent:.0f}%")
    print(f"Período: {meses} meses")
    print("-----------------------------------------------")
    print(f"Rendimento bruto: R$ {rendimento:.2f}")
    print(f"Valor final: R$ {valorFinal:.2f}")


if __name__ == "__main__":
    _cli()