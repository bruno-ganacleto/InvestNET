import os

from flask import Flask, jsonify, render_template, request

from calculoCDI import simular

app = Flask(__name__)

# Valores iniciais exibidos ao abrir a página
PADRAO = dict(valor_inicial=5000, aporte_mensal=500, meses=24, percentual_cdb=115, moeda="BRL")

CAMPOS = ("valor_inicial", "aporte_mensal", "meses", "percentual_cdb", "moeda")


def _ler_campos(origem):
    """Extrai só os campos esperados (de um form, JSON ou query string)."""
    return {campo: origem.get(campo, PADRAO[campo]) for campo in CAMPOS}


# ---------------------------------------------------------------
# Página principal
# ---------------------------------------------------------------
@app.route("/")
def inicio():
    return render_template("index.html", **simular(**PADRAO))


# Fallback: o formulário funciona mesmo sem JavaScript (recarrega a página)
@app.route("/simular", methods=["POST"])
def simular_formulario():
    try:
        resultado = simular(**_ler_campos(request.form))
        return render_template("index.html", **resultado)
    except ValueError as erro:
        return render_template("index.html", **simular(**PADRAO), erro=str(erro)), 400


# ---------------------------------------------------------------
# API JSON (usada pelo index.html via fetch, sem recarregar)
# ---------------------------------------------------------------
@app.route("/api/simular", methods=["GET", "POST"])
def api_simular():
    origem = request.get_json(silent=True) if request.is_json else request.values
    try:
        return jsonify(simular(**_ler_campos(origem or {})))
    except ValueError as erro:
        return jsonify({"erro": str(erro)}), 400


if __name__ == "__main__":
    # host 0.0.0.0 = acessível por outros dispositivos da rede local.
    # O modo debug do Flask permite executar código pelo navegador, então só
    # é ligado (e restrito a esta máquina) se INVESTNET_DEBUG=1.
    debug = os.environ.get("INVESTNET_DEBUG") == "1"
    app.run(
        host="127.0.0.1" if debug else "0.0.0.0",
        port=int(os.environ.get("PORT", 5000)),
        debug=debug,
    )