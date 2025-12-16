import database
import ui
import screens
from colorama import init

# ==============================================================================
# 4. PROGRAMA PRINCIPAL
# ==============================================================================

def main():
    init(autoreset=True)

    database.crear_tabla()

    opciones_menu = [
        {"texto": "Mostrar Productos", "funcion": screens.ver_productos_pantalla, "pausa": True},
        {"texto": "Agregar Producto", "funcion": screens.agregar_producto, "pausa": False},
        {"texto": "Buscar Producto", "funcion": screens.buscar_producto, "pausa": False},
        {"texto": "Actualizar Producto", "funcion": screens.actualizar_producto, "pausa": False},
        {"texto": "Eliminar Productos", "funcion": screens.eliminar_productos, "pausa": False},
        {"texto": "Salir", "funcion": ui.despedida, "pausa": False},
    ]

    error_menu = None

    while True:
        ui.limpiar_pantalla()
        ui.mostrar_titulo("MENÚ PRINCIPAL")
        print()

        for i, opcion in enumerate(opciones_menu, start=1):
            emoji = ui.NUMEROS_MENU[i - 1] if i - 1 < len(ui.NUMEROS_MENU) else f"{i}."
            print(f"{emoji} {ui.Fore.CYAN}{opcion['texto']}")

        if error_menu:
            ui.mensaje_error(error_menu)
            error_menu = None

        try:
            eleccion = input(f"\n{ui.Style.BRIGHT}{ui.FLECHA} Elige una OPCIÓN del menú: {ui.Style.NORMAL}").strip()
        except KeyboardInterrupt:
            ui.despedida()
            break

        if not ui.validar_opcion_menu(eleccion, len(opciones_menu)):
            error_menu = f"Ingresá un número válido entre 1 y {len(opciones_menu)}"
            continue

        opcion = opciones_menu[int(eleccion) - 1]
        funcion_a_ejecutar = opcion["funcion"]

        try:
            ui.limpiar_pantalla()
            resultado = funcion_a_ejecutar()

            if funcion_a_ejecutar == ui.despedida and resultado:
                break

            if opcion.get("pausa"):
                ui.pausar_pantalla()

        except KeyboardInterrupt:
            continue

if __name__ == "__main__":
    main()
