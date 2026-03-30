[Read in English 🇺🇸](README.md)

# LangKit: AI Ticket Intelligence: 
## Agente Autónomo con LangGraph

Sistema profesional de clasificación y respuesta de tickets de soporte técnico, diseñado para ejecutarse de forma local con **costo cero de infraestructura** y máxima privacidad de datos.

<br>

# Características Principales

- **Orquestación Robusta:** Utiliza **LangGraph** para gestionar el flujo de lógica mediante grafos acíclicos dirigidos (DAG), garantizando estados consistentes y ciclos de retroalimentación.
- **Inferencia Local:** Integración con **Ollama** para ejecutar LLM's locales sin depender de APIs pagas o servicios en la nube.

- **Validación Estricta:** Esquemas de datos validados con **Pydantic** tanto en la entrada (API) como en la salida del modelo (JSON estructurado), eliminando alucinaciones de formato y no dependiendo de la naturaleza indeterminista del modelo ni de el System Prompt.

- **Persistencia Preventiva (Write-Ahead Pattern):** Sistema de guardado inicial para garantizar la trazabilidad de cada ticket incluso ante fallos críticos de inferencia.

- **Despliegue Portable:** Configuración optimizada con **Docker Compose** en modo `network: host` para acceso nativo a la GPU del host sin tener que añadir exepciones lal UFW o pasos extra.

## Tec. Stack

| Componente | Tecnología |
| :--- | :--- |
| **Backend** | FastAPI |
| **IA Orchestrator** | LangGraph + LiteLLM |
| **LLM Engine** | Ollama (qwen2.5-coder:14b) (se explica elección del modelo mas abajo) |
| **Database** | SQLite |
| **Frontend** | Streamlit |
| **Infraestructura** | Docker / Docker Compose |

<br><br>

# <center> Arquitectura del Sistema </center>

El siguiente diagrama detalla el flujo de datos desde la recepción del ticket hasta su clasificación final y persistencia definitiva:

```mermaid
sequenceDiagram
    actor U as Usuario
    participant API as FastAPI
    participant DB as SQLite
    participant LG as LangGraph (IA)
    participant OLL as Ollama (GPU)

    U->>API: POST /ticket JSON
    Note over API: Validación Pydantic (Request)

    rect rgb(40, 45, 60)
    Note right of API: Persistencia Inicial
    API->>DB: INSERT ticket (text, timestamp)
    DB-->>API: Return ticket_id
    end

    API->>LG: Inicia Grafo (ticket_id + text)
    
    LG->>OLL: Inferencia Estructurada (JSON Schema)
    Note over OLL: qwen2.5-coder:14b
    OLL-->>LG: JSON Clasificado

    Note over LG: Validación Pydantic (Response)
    
    rect rgb(40, 45, 60)
    Note right of LG: Actualización Final
    LG->>DB: UPDATE ticket #{id} (category, priority, reply)
    DB-->>LG: OK
    end

    LG-->>API: Estado Final
    API-->>U: 200 Success (Data Completa)
```

<br>

# <center> Decisiones de Diseño: <br> ¿Por qué Qwen2.5-Coder 14B? </center>

Seleccioné el modelo **Qwen2.5-Coder 14B** basándome en benchmarks de rendimiento y eficiencia operativa:
1. **Especialización en Lógica:** Su entrenamiento enfocado en código lo hace superior en la generación de JSON estructurado y comprensión de instrucciones técnicas complejas.
2. **Eficiencia en Hardware:** Con un consumo de ~9GB de VRAM (cuantización 4-bit), permite ejecución fluida en GPUs estándar de escritorio, cumpliendo de la forma mas eficiente la meta de **costo cero**.
3. **Privacidad:** Al procesar todo en el host local, los datos sensibles de los tickets nunca abandonan la infraestructura del cliente.

## ⚙️ Instalación y Uso

### Requisitos Previos
- Docker y Docker Compose (Linux con soporte NVIDIA recomendado).
- [Ollama](https://ollama.ai/) instalado en el host con el modelo descargado:
```bash
ollama pull qwen2.5-coder:14b
```

<br>

---

# ¿Por qué LangGraph? (Justificación de Arquitectura)

Aunque una clasificación de tickets podría resolverse con un script lineal, este proyecto utiliza LangGraph para implementar un Diseño Agéntico preparado para producción. Las principales razones que tenia en mente cuando hice esto son:
### 1. Resiliencia y Ciclos de Retroalimentación (Self-Correction)

A diferencia de las cadenas lineales tradicionales, LangGraph permite manejar ciclos. Si el LLM devuelve un JSON malformado o una clasificación incoherente, el grafo puede redirigir el flujo a un nodo de reintento o corrección, asegurando que el sistema no falle ante una respuesta inesperada de la IA.

### 2. Gestión de Estado Atómico (State Management)

El uso de un State global en el grafo permite que cada nodo (Clasificación, Persistencia, Notificación) tenga acceso a la información procesada previamente sin necesidad de pasar variables complejas entre funciones. Esto facilita la trazabilidad y la depuración de cada paso del proceso, básicamente hace todo muchísimo mas limpio y mantenible.

### 3. Escalabilidad y Modularidad

La arquitectura basada en Nodos y Aristas permite que el sistema crezca sin generar código espagueti".

> **Hoy**: <br> 
> Clasifica y guarda en base de datos.

> #### Mañana:
> Se puede añadir un nodo de "Envío de Email" o "Análisis de Sentimiento" simplemente conectando un nuevo nodo al grafo existente, sin alterar la lógica de los componentes actuales.

### 4. Separación de Preocupaciones (Separation of Concerns)

LangGraph nos permite aislar la lógica de negocio (qué nodos existen) de la lógica de inferencia (qué dice el LLM). Esto convierte al sistema en una pieza de software mantenible, testeable y profesional, alejándose de los prototipos frágiles de "una sola función".

---

# Despliegue
1. Clonar el repositorio.
2. Crear archivo `.env` basado en `.env.example`:
```text
MODEL_1_API_BASE=http://localhost:11434
MODEL_1_NAME=ollama/qwen2.5-coder:14b
```
3. Levantar los servicios:
```bash
docker compose up -d --build
```
4. Acceder al dashboard de administración en `http://localhost:8501`.

---
Desarrollado como una solución escalable y privada para la automatización de flujos de soporte técnico.

