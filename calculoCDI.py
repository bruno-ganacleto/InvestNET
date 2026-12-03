capital = 0 #dinheiro investido
cdi = 13.65 #CDI atual
percent = 0 #porcentagem investida
diasUteis = 0 #dias úteis do período

capital = float(input("Digite o valor que será investido: "))
percent = float(input("Digite a porcentagem do CDI que será investida(exemplo 15%): "))
percent = percent / 100

taxaDiaria = (1+cdi)**(1/252) - 1
print (taxaDiaria)