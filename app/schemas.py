from pydantic import BaseModel, Field
from typing import Literal

class TicketRequest(BaseModel):
    text: str = Field(..., min_length=10, description="User complaint or ticket")

class TicketClassification(BaseModel):
    category: Literal["bug", "billing", "feature_request", "question", "other"] = Field(..., description="Technical classification of the ticket")
    priority: Literal["low", "medium", "high"] = Field(..., description="""
    'high': Only for critical system failures, Data loss or Premium access issues. 
    'medium': use-related problems that does not impedes correct functioning.
    'low': New features petitions or general questions.
    """)
    summary: str = Field(..., description="A concise, technical one-line summary of the user's issue in Spanish.")
    suggested_reply: str = Field(..., description="""
        A professional and empathetic response in Spanish. 
        IMPORTANT: If it's a 'feature_request', DO NOT promise it will be implemented. 
        Instead, state that it will be evaluated by the team. Be realistic and professional.
        """)
    needs_human_review: bool = Field(..., description="True if the user is angry, mentions a refund, threatens to cancel, or if the request is technically complex/unclear.")

