from fastapi import FastAPI, HTTPException
from .schemas import TicketRequest
from .graph import app as graph_app # Importamos el grafo compilado todo hermoso
from .state import AgentState
from .database import init_db
import uvicorn

init_db()

# 1. Iniciamos la API
app = FastAPI(title="AI Ticket System - LangKit")

@app.post("/ticket")
async def process_ticket(request: TicketRequest):
    """
    Este endpoint recibe el texto del ticket, dispara el grafo 
    y devuelve la bandeja final con todo procesado.
    """
    try:
        initial_state: AgentState = {
            "ticket_text": request.text,
            "ticket_id": None,
            "classification": None,
            "error": None
        }
        
        # Disparamos el Grafo
        # .ainvoke es la versión asincrónica para que FastAPI no se trabe
        final_state = await graph_app.ainvoke(initial_state)
        
        # Devolvemos el resultado al usuario
        return {
            "status": "success",
            "ticket_id": final_state.get("ticket_id"),
            "data": final_state.get("classification")
        }

    except Exception as e:
        # Si algo explota (ej: fallan todos los modelos), avisamos.
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    # Comando para correrlo manualmente si querés
    uvicorn.run(app, host="0.0.0.0", port=8000)
