capital = 0 #dinheiro investido
cdi = 13.65 #CDI atual
percent = 0 #porcentagem investida
diasUteis = 0 #dias úteis do período



capital = float(input("Digite o valor que será investido: "))
percent = float(input("Digite a porcentagem do CDI que será investida(exemplo 110%): "))
percent = percent / 100
diasUteis = int(input("Digite a quantidade de dias úteis que o dinheiro ficará investido: "))

taxaDiaria = (1+cdi/100)**(1/252) - 1


valorFinal = capital * (1 + (taxaDiaria * percent))**diasUteis

rendiento = valorFinal - capital
print (f"O rendimento do investimento foi de: {rendiento:.2f} R$")