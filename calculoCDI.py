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

from datetime import datetime
from calendar import monthrange

capital = 0
cdi = 13.65  # CDI anual hipotético
percent = 0
diasUteis = 0

# Identificar data atual
dataInicial = datetime.now()

# Entrada de dados
capital = float(input("Digite o valor que será investido: R$ "))

percent = float(input("Digite a porcentagem do CDI (exemplo 120%): "))
percent = percent / 100

meses = int(input("Digite a quantidade de meses do investimento: "))

# Calcular dias úteis estimados
diasUteis = meses * 21

# Calcular taxa diária
taxaDiaria = (1 + cdi / 100) ** (1 / 252) - 1

# Calcular montante final
valorFinal = capital * (1 + (taxaDiaria * percent)) ** diasUteis

# Calcular rendimento
rendimento = valorFinal - capital

# Calcular data final
novoMes = dataInicial.month - 1 + meses
anoFinal = dataInicial.year + novoMes // 12
mesFinal = novoMes % 12 + 1

diaFinal = min(dataInicial.day, monthrange(anoFinal, mesFinal)[1])

dataFinal = dataInicial.replace(
    year=anoFinal,
    month=mesFinal,
    day=diaFinal
)

# Apresentar resultados
print("\n========== RESULTADO DO INVESTIMENTO ==========")

print(f"Data inicial: {dataInicial.strftime('%d/%m/%Y')}")
print(f"Data final: {dataFinal.strftime('%d/%m/%Y')}")

print(f"\nCapital investido: R$ {capital:.2f}")
print(f"CDI considerado: {cdi:.2f}% ao ano")
print(f"Percentual contratado: {percent * 100:.0f}%")
print(f"Período: {meses} meses")

print("-----------------------------------------------")

print(f"Rendimento bruto: R$ {rendimento:.2f}")
print(f"Valor final: R$ {valorFinal:.2f}")