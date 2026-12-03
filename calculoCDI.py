'''
capital = 0 #dinheiro investido
cdi = 13.65 #CDI atual
percent = 0 #porcentagem investida
diasUteis = 0 #dias úteis do período



capital = float(input("Digite o valor que será investido: "))
percent = float(input("Digite a porcentagem do CDI que será investida(exemplo 110%): "))
percent = percent / 100
diasUteis = int(input("Digite a quantidade de meses que o dinheiro ficará investido: "))
diasUteis = diasUteis * 21 #considerando que cada mês tem 21 dias úteis

taxaDiaria = (1+cdi/100)**(1/252) - 1


valorFinal = capital * (1 + (taxaDiaria * percent))**diasUteis

rendimento = valorFinal - capital
print (f"O rendimento do investimento foi de: {rendimento:.2f} R$")
print (f"O valor final do investimento foi de: {capital+rendimento:.2f} R$")
'''
import requests
from datetime import datetime, timedelta
from calendar import monthrange

capital = 0
percent = 0
meses = 0

# Entrada de dados
capital = float(input("Digite o valor que será investido: "))
percent = float(input("Digite a porcentagem do CDI (exemplo 120%): "))
percent = percent / 100

dataInicial = input("Digite a data inicial (DD/MM/AAAA): ")
meses = int(input("Digite a quantidade de meses do investimento: "))

# Converter a data informada
dataInicial = datetime.strptime(dataInicial, "%d/%m/%Y").date()

# Calcular a data final, considerando meses de calendário
novoMes = dataInicial.month - 1 + meses
anoFinal = dataInicial.year + novoMes // 12
mesFinal = novoMes % 12 + 1
diaFinal = min(dataInicial.day, monthrange(anoFinal, mesFinal)[1])

dataFinal = datetime(anoFinal, mesFinal, diaFinal).date()

# Verificar se o período já aconteceu
if dataFinal > datetime.today().date():
    print("Erro: o período precisa estar no passado.")

else:
    # Consultar CDI no Banco Central
    url = "https://api.bcb.gov.br/dados/serie/bcdata.sgs.12/dados"

    parametros = {
        "formato": "json",
        "dataInicial": dataInicial.strftime("%d/%m/%Y"),
        "dataFinal": (dataFinal - timedelta(days=1)).strftime("%d/%m/%Y")
    }

    try:
        resposta = requests.get(url, params=parametros, timeout=20)
        resposta.raise_for_status()

        dadosCDI = resposta.json()

        if not dadosCDI:
            print("Não foram encontrados dados para esse período.")

        else:
            # Calcular rendimento usando cada taxa diária
            valorFinal = capital

            for registro in dadosCDI:
                taxaDiaria = float(registro["valor"]) / 100

                valorFinal *= (1 + taxaDiaria * percent)

            rendimento = valorFinal - capital

            print("\n========== RESULTADO ==========")
            print(f"Capital investido: R$ {capital:.2f}")
            print(f"Dias úteis encontrados: {len(dadosCDI)}")
            print(f"Rendimento bruto: R$ {rendimento:.2f}")
            print(f"Valor final: R$ {valorFinal:.2f}")

    except requests.exceptions.RequestException as erro:
        print(f"Erro ao consultar o Banco Central: {erro}")

    except ValueError as erro:
        print(f"Erro nos dados informados: {erro}")