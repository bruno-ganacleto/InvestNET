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