from __future__ import annotations
from langgraph.graph import StateGraph, START, END

from nodes import (
    State,
    nodo_entrada_validacion,
    nodo_busqueda,
    nodo_generacion,
    nodo_pdf,
    nodo_envio_correo,
)

def crear_app():
    # Define el grafo de estado tipado
    g = StateGraph(State)

    # Nodos requeridos
    g.add_node("nodo1_validacion", nodo_entrada_validacion)
    g.add_node("nodo2_busqueda", nodo_busqueda)
    g.add_node("nodo3_generacion", nodo_generacion)
    g.add_node("nodo4_pdf", nodo_pdf)
    g.add_node("nodo5_correo", nodo_envio_correo)

    # Secuencia obligatoria
    g.add_edge(START, "nodo1_validacion")
    g.add_edge("nodo1_validacion", "nodo2_busqueda")
    g.add_edge("nodo2_busqueda", "nodo3_generacion")
    g.add_edge("nodo3_generacion", "nodo4_pdf")
    g.add_edge("nodo4_pdf", "nodo5_correo")
    g.add_edge("nodo5_correo", END)

    # Compila el grafo en un Runnable que se puede invocar desde main.py
    app = g.compile()
    return app
