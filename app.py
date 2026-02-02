from flask import Flask, request, jsonify, render_template
import requests

app = Flask(__name__)

SPOONACULAR_API_KEY = "SUA_CHAVE_AQUI"

user_pantry = {
    "user_123": ["ovos", "bacon", "queijo", "macarrão"]
}


def consultar_api_externa(ingredientes):
    return []

def gerar_receita_ia(ingredientes):
    return [{
        "titulo": "Receita Gerada por IA",
        "ingredientes": ingredientes,
        "preparo": "Misture tudo e asse."
    }]

@app.route('/')
def home():
    """
    Rota principal: Renderiza a página HTML.
    O Flask busca automaticamente na pasta 'templates'.
    """
    return render_template('index.html')

@app.route('/receita')
def receita_detail():
    """
    Rota para a página de detalhes da receita.
    (Vamos criar o HTML dela no próximo passo)
    """
    return render_template('recipe_detail.html') 


@app.route('/api/dispensa', methods=['GET', 'POST'])
def api_dispensa():
    user_id = "user_123"
    
    if request.method == 'POST':
        dados = request.json
        itens = dados.get('itens', [])
        user_pantry[user_id] = itens
        return jsonify({"msg": "Atualizado", "estoque": user_pantry[user_id]})
    
    return jsonify({"itens": user_pantry.get(user_id, [])})

@app.route('/api/buscar', methods=['POST'])
def api_buscar():
    dados = request.json
    ingredientes = dados.get('ingredientes', [])
    
    # Lógica de fallback: API -> IA
    resultados = consultar_api_externa(ingredientes)
    if not resultados:
        resultados = gerar_receita_ia(ingredientes)
        
    return jsonify(resultados)

if __name__ == '__main__':
    app.run(debug=True)