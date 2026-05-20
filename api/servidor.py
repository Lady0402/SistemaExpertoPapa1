from flask import Flask, request, jsonify
from sistema_experto.motor import diagnosticar
from modelo_ia.detector_plagas import detectar_plaga

app = Flask(__name__)

@app.route("/analizar", methods=["POST"])
def analizar():
    
    if "imagen" not in request.files:
        return jsonify({"error": "No se envió imagen"})

    imagen = request.files["imagen"]

    # IA detecta plaga
    plaga = detectar_plaga(imagen)

    # Sistema experto decide
    resultado = diagnosticar(plaga)

    return jsonify(resultado)

if __name__ == "__main__":
    app.run(debug=True)