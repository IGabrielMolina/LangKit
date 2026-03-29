import sqlite3

DB_NAME = "tickets.db"

def init_db():
    """Crea la tabla con todas las columnas necesarias."""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS tickets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            ticket_text TEXT NOT NULL,
            category TEXT,
            priority TEXT,
            summary TEXT,
            suggested_reply TEXT,
            needs_human_review BOOLEAN,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    conn.commit()
    conn.close()

def save_initial_ticket(text: str) -> int:
    """Guarda el texto inicial y devuelve el ID único."""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    # CORREGIDO: INSERT INTO tickets
    cursor.execute(
        "INSERT INTO tickets (ticket_text) VALUES (?)",
        (text,)
    )
    ticket_id = cursor.lastrowid
    conn.commit()
    conn.close()

    if ticket_id is None:
        raise ValueError("No se pudo obtener el ID del ticket insertado")

    return ticket_id

def update_ticket_classification(ticket_id: int, classification_data: dict):
    """Actualiza el ticket con la info que generó la IA."""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute('''
        UPDATE tickets
        SET category = ?, priority = ?, summary = ?, suggested_reply = ?, needs_human_review = ?
        WHERE id = ?
    ''', (
        classification_data['category'],
        classification_data['priority'],
        classification_data['summary'],
        classification_data['suggested_reply'],
        classification_data['needs_human_review'],
        ticket_id
    ))
    conn.commit()
    conn.close()