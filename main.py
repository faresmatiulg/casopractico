from utils import cargar_entorno
from graph import crear_app


def main():
    
    cargar_entorno()
    print("=====")
    pregunta = input("Ingresa tu pregunta: ").strip()
    correo = input("Ingresa tu correo electrónico: ").strip()

    app = crear_app()
    final_state = app.invoke({
        "pregunta": pregunta,
        "correo": correo,
    })

    print("\n--- Respuesta ---")
    print(final_state.get("respuesta", "(sin respuesta)"))
    print("\nPDF guardado en:")
    print(final_state.get("ruta_pdf", "(sin PDF)"))


if __name__ == "__main__":
    main()
