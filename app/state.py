from typing import TypedDict, Optional
from .schemas import TicketClassification

class AgentState(TypedDict):
    ticket_text: str
    ticket_id: Optional[int]
    classification: Optional[TicketClassification]
    error: Optional[str]
