from .state import AgentState
from .database import save_initial_ticket, update_ticket_classification
from .schemas import TicketClassification
from langchain_litellm import ChatLiteLLM
from dotenv import load_dotenv
import os
import litellm

load_dotenv()

# ===================================================================================
# Función para crear la cadena de modelos, en donde va a estar el model principal, 
# con todos los de fallback creados automáticamente a partir de la config en .env
# ===================================================================================
def build_llm_chain():
    """
    Construye de manera dinámica una cadena de modelos (un array) 
    que sea levantado de forma secuencial según la config en .env .
    """
    # En esta lista van a ir los modelos ya con las config armadas
    models = []
    i = 1

    while True:
        # esta parte agarra el nombre del modelo y la API BASE del .env, 
        # y arma la config entera con eso
        model_name = os.getenv(f"MODEL_{i}")
        if not model_name:
            break
        api_base = os.getenv(f"MODEL_{i}_API_BASE")

        # Acá se crea el modelo actual que estamos agregando a esta vuelta
        new_llm = ChatLiteLLM(
            model=model_name,
            api_base=api_base,
            temperature=0
        ).with_structured_output(TicketClassification) 

        # append a la lista de llms
        models.append(new_llm)
        i += 1

    if not models:
        raise ValueError("No se configuró ningún modelo en el .env (MODEL_1, etc...)")

    # Se arma la cadena...
    final_llm = models[0] # el primero es el por defecto, asi que lo ponemos de esta manera.
    if len(models) > 1:
        # El resto de los modelos (del 1 en adelante) se vuelven fallbacks
        final_llm = final_llm.with_fallbacks(models[1:]) # usamos el .with_fallbacks con los otros modelos de la lista.
    return final_llm
# =============================================================================================
# =============================================================================================

# generamos objeto único
llm = build_llm_chain()

# 1 - Escribir persistencia del ticket y actualizar ticket id
# =============================
def persist_ticket_node(state: AgentState):
    texto = state["ticket_text"]
    nuevo_id = save_initial_ticket(texto)
    return {"ticket_id": nuevo_id}


# 2- Clasificar ticket
# ===========================
def classify_ticket_node(state: AgentState):
    texto = state["ticket_text"]
    resultado = llm.invoke(f"Clasificá este ticket: {texto}")
    return {"classification": resultado}


# 3- actualizar ticket en BD
# ===========================
def update_ticket_node(state: AgentState):
    t_id = state["ticket_id"]
    clasif = state["classification"]
    if t_id and clasif:
        update_ticket_classification(t_id, clasif.model_dump())
    return {}

