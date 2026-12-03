# InvestNET — Simule • Planeje • Invista

Simulador de investimentos em Flask que compara **CDB, Tesouro Selic, 100% CDI, Poupança e "Sem Investir"**, com aportes mensais, juros compostos e Imposto de Renda regressivo. Também inclui um guia educacional sobre renda fixa, renda variável e impostos.

## Funcionalidades

- Simulação com aporte inicial, aporte mensal, prazo e % do CDI do CDB
- Gráfico (barras + linha) e tabela comparativa atualizados sem recarregar a página
- IR regressivo calculado **por aporte**, de acordo com o tempo que cada parcela ficou investida
- Exibição em BRL, USD ou EUR (apenas o símbolo; não há conversão cambial)
- 4 temas visuais e cores personalizáveis
- API JSON para uso por outros programas

## Estrutura

```
investnet/
├── app.py              # Servidor Flask (rotas)
├── calculoCDI.py       # Motor de cálculo (também roda no terminal)
├── requirements.txt
├── templates/
│   └── index.html
└── static/
    ├── style.css
    └── logo.png
```

## Como rodar

Requer **Python 3.9+**.

```bash
# (opcional) ambiente virtual
python -m venv .venv
.venv\Scripts\activate        # Windows
source .venv/bin/activate     # Linux/macOS

pip install -r requirements.txt
python app.py
```

Acesse **http://localhost:5000**.

### Acessar de outros aparelhos (rede local)

O servidor escuta em `0.0.0.0`, então celulares e outros computadores **da mesma rede** podem acessar por `http://IP-DA-MAQUINA:5000`.

Para descobrir o IP:

| Sistema | Comando |
|---------|---------|
| Windows | `ipconfig` (campo *Endereço IPv4*) |
| Linux   | `hostname -I` |
| macOS   | `ipconfig getifaddr en0` |

> Não digite `0.0.0.0` no navegador. Esse endereço só indica ao Flask que aceite conexões externas.

### Variáveis de ambiente

| Variável | Padrão | Descrição |
|----------|--------|-----------|
| `PORT` | `5000` | Porta do servidor |
| `INVESTNET_DEBUG` | desligado | `1` ativa o modo debug e restringe o servidor a `127.0.0.1` |

O debug do Flask permite executar código pelo navegador, por isso ele **nunca** é ligado quando o servidor está exposto na rede.

Exemplo (PowerShell): `$env:INVESTNET_DEBUG=1; python app.py`

## Uso no terminal

O script original continua funcionando:

```bash
python calculoCDI.py
```

## API

### `POST /api/simular`

```json
{
  "valor_inicial": 5000,
  "aporte_mensal": 500,
  "meses": 24,
  "percentual_cdb": 115,
  "moeda": "BRL"
}
```

Também aceita `GET` com query string:
`/api/simular?valor_inicial=5000&aporte_mensal=500&meses=24&percentual_cdb=115`

**Resposta (200):** valores já formatados para exibição, mais os dados do gráfico.

```json
{
  "resultado_cdb": "R$ 19.935,84",
  "lucro_cdb": "+ R$ 2.935,84",
  "dados_linha": [17.27, 14.63, 14.77, 7.95, 0.0],
  "dados_barras": [19935.84, 19486.86, 19511.28, 18351.78, 17000.0],
  "tabela_resultados": [
    {"nome": "CDB 115%", "taxa": "15,85% a.a.", "investido": "R$ 17.000,00",
     "lucro": "+ R$ 2.935,84", "total": "R$ 19.935,84"}
  ]
}
```

**Erro (400):** `{"erro": "mensagem explicando o problema"}`

**Limites:** aportes ≥ 0 (e não ambos zero), prazo inteiro de 1 a 600 meses, CDB entre 0 e 500% do CDI.

## Premissas do cálculo

Ajustáveis no topo do `calculoCDI.py`:

| Parâmetro | Valor | Observação |
|-----------|-------|------------|
| CDI | 13,65% a.a. | Hipotético |
| Selic | 13,75% a.a. | CDI fica ~0,10 abaixo |
| Custódia B3 (Tesouro Selic) | 0,20% a.a. | |
| Poupança | 0,5% a.m. | Regra para Selic > 8,5% a.a.; TR = 0 |
| Dias úteis | 252/ano, 21/mês | Estimativa |

Outras regras:
- Aporte inicial em t=0; aportes mensais ao **fim de cada mês**.
- IR regressivo: 22,5% (até 180 dias), 20% (até 360), 17,5% (até 720), 15% (acima).
- IOF e feriados não são considerados.

> ⚠️ Este projeto é **educacional**. As projeções usam taxas hipotéticas e não constituem recomendação de investimento.

## Problemas comuns

**O terminal do Windows mostra só "Serving Flask app" e nada mais.**
Provavelmente você clicou dentro da janela e ela entrou no modo de seleção (o título começa com "Selecionar"). Aperte **Esc** para continuar.

**Outro aparelho não consegue acessar.**
Confirme que estão na mesma rede, libere o Python no Firewall do Windows (redes privadas) e verifique se a rede não isola os dispositivos (comum em redes de convidados).

**`ModuleNotFoundError: No module named 'flask'`**
Rode `pip install -r requirements.txt` (com o ambiente virtual ativado, se estiver usando um).