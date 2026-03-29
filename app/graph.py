from .state import AgentState
from .database import save_initial_ticket
from .database import update_ticket_classification
from .schemas import TicketClassification
from .nodes import persist_ticket_node, classify_ticket_node, update_ticket_node
from langchain_litellm import ChatLiteLLM
from langgraph.graph import StateGraph, END


## ========================================================
# GRAFO PRINCIPAL =========================================
# =========================================================


workflow = StateGraph(AgentState)

workflow.add_node("registrar", persist_ticket_node)
workflow.add_node("clasificar", classify_ticket_node)
workflow.add_node("actualizar", update_ticket_node)

workflow.set_entry_point("registrar")
workflow.add_edge("registrar", "clasificar")
workflow.add_edge("clasificar", "actualizar")
workflow.add_edge("actualizar", END)

app = workflow.compile()

