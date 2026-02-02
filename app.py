from flask import Flask, request, jsonify
import requests
import os

# Inicialização do App
app = Flask(__name__)

# --- CONFIGURAÇÕES ---
# Em produção, usaremos variáveis de ambiente para esconder as chaves
SPOONACULAR_API_KEY = "SUA_CHAVE_AQUI"
OPENAI_API_KEY = "SUA_CHAVE_AQUI" # Ou Gemini/Outra LLM

# --- BANCO DE DADOS SIMULADO (Memória) ---
# Estrutura: { "user_id": ["item1", "item2"] }
user_pantry = {
    "usuario_1": ["ovos", "bacon", "queijo", "macarrão"]
}

# --- FUNÇÕES AUXILIARES ---

def consultar_api_externa(ingredientes):
    """
    Busca receitas na Spoonacular baseado nos ingredientes.
    """
    url = f"https://api.spoonacular.com/recipes/findByIngredients"
    params = {
        "apiKey": SPOONACULAR_API_KEY,
        "ingredients": ",".join(ingredientes),
        "number": 3, # Retornar 3 receitas
        "ranking": 1 # Priorizar maximizar uso dos ingredientes
    }
    
    # Simulação de resposta para não quebrar sem chave de API real
    if SPOONACULAR_API_KEY == "SUA_CHAVE_AQUI":
        print("LOG: API Key não configurada. Retornando lista vazia para testar IA.")
        return [] 
        
    try:
        response = requests.get(url, params=params)
        if response.status_code == 200:
            return response.json()
    except Exception as e:
        print(f"Erro na API externa: {e}")
    
    return []

def gerar_receita_ia(ingredientes):
    """
    Fallback: Gera uma receita estrita usando IA se a API falhar.
    """
    ingredientes_str = ", ".join(ingredientes)
    
    # Prompt de Engenharia para a IA
    prompt = (
        f"Crie uma receita detalhada usando APENAS e ESTRITAMENTE estes ingredientes: {ingredientes_str}. "
        "Se faltar algo essencial (como sal ou água), assuma que o usuário tem. "
        "Formato: JSON com chaves 'titulo', 'passos', 'tempo_preparo'."
    )
    
    # Aqui entraria a chamada real para OpenAI/Gemini
    # Simulando resposta da IA para o teste:
    receita_mock = {
        "titulo": "Macarrão à Carbonara Improvisado (IA)",
        "origem": "Gerado por IA",
        "ingredientes_usados": ingredientes,
        "passos": [
            "Cozinhe o macarrão.",
            "Frite o bacon.",
            "Misture ovos e queijo e jogue na massa quente."
        ],
        "tempo_preparo": "15 min"
    }
    
    return [receita_mock]

# --- ROTAS (ENDPOINTS) ---

@app.route('/')
def home():
    return "SmartRecipe Hub Backend rodando!"

@app.route('/api/dispensa/<user_id>', methods=['GET', 'POST'])
def gerenciar_dispensa(user_id):
    """
    GET: Vê o que tem na dispensa.
    POST: Atualiza a dispensa.
    """
    if request.method == 'POST':
        dados = request.json
        itens = dados.get('itens', [])
        user_pantry[user_id] = itens
        return jsonify({"msg": "Dispensa atualizada!", "estoque_atual": user_pantry[user_id]})
    
    return jsonify({"usuario": user_id, "itens": user_pantry.get(user_id, [])})

@app.route('/api/sugerir/<user_id>', methods=['GET'])
def sugerir_receita(user_id):
    """
    O cérebro do app: Cruza dados -> Tenta API -> Tenta IA
    """
    # 1. Busca inventário do usuário
    ingredientes = user_pantry.get(user_id, [])
    
    if not ingredientes:
        return jsonify({"erro": "Sua dispensa está vazia!"}), 400

    print(f"Buscando receitas para: {ingredientes}")

    # 2. Tenta API Oficial (Spoonacular/Edamam)
    receitas = consultar_api_externa(ingredientes)
    
    # 3. Se a API não retornou nada útil, chama a IA
    if not receitas:
        print("LOG: API externa sem resultados ou falhou. Acionando IA...")
        receitas = gerar_receita_ia(ingredientes)
    
    return jsonify({
        "status": "sucesso",
        "fonte": "IA" if "origem" in receitas[0] else "API Externa",
        "resultados": receitas
    })

if __name__ == '__main__':
    app.run(debug=True)