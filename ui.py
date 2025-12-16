import sys
import os
import locale
import re
from colorama import Fore, Style, init
import constants as K

init()

class C:
    NEGRITA = Style.BRIGHT
    RESET = Style.RESET_ALL
    ROJO = Fore.RED
    ROJO_BRI = Fore.LIGHTRED_EX


# ==============================================================================
# 1. CONFIGURACION Y CONSTANTES
# ==============================================================================

def soporte_emojis():
    if os.name == "nt":
        try:
            return sys.getwindowsversion().major >= 10
        except Exception:
            pass
    enc = sys.stdout.encoding or locale.getpreferredencoding()
    if "UTF" not in (enc or "").upper():
        return False
    try:
        print("🙂", end="", flush=True)
        sys.stdout.write("\b")
        sys.stdout.flush()
        return True
    except (UnicodeEncodeError, Exception):
        return False

USE_EMOJI = soporte_emojis()
FLECHA, CHECK, CROSS, INFO, TRASH = ("💠", "✅", "❌", "💡", "🗑️") if USE_EMOJI else (">", "[OK]", "[ERROR]", "[INFO]", "[ELIM]")
NUMEROS_MENU = ["➊", "➋", "➌", "➍", "➎", "➏", "➐", "➑", "➒"] if USE_EMOJI else ["1.", "2.", "3.", "4.", "5.", "6.", "7.", "8.", "9."]

# ==============================================================================
# 2. FUNCIONES UTILITARIAS DE UI
# ==============================================================================

def strip_ansi(text):
    """Removes ANSI escape sequences from a string."""
    return re.sub(r'\[[0-?]*[ -/]*[@-~]', '', text)

def mostrar_titulo(texto):
    marco = "═" * (len(texto) + 4)
    print(f"{Fore.MAGENTA}╔{marco}╗\n║  {Style.BRIGHT}{texto}{Style.NORMAL}  ║\n╚{marco}╝")

def mensaje_opciones_extra(texto):
    longitud_prefijo = len(INFO) + 1
    if USE_EMOJI:
        longitud_prefijo += 1
    sangria = ' ' * longitud_prefijo
    print(f"\n{INFO}{Fore.YELLOW} {texto}\n{sangria}Escribí 'menu' para regresar al menú principal")

def mensaje_volver():
    print(f"\n{INFO}{Fore.YELLOW} Escribí 'menu' para regresar al menú principal")

def mensaje_error(texto):
    print(f"\n{CROSS}{Fore.RED} {texto}")

def mensaje_ok(texto):
    print(f"\n{CHECK}{Fore.GREEN} {texto}")

def mensaje_info(texto):
    print(f"\n{INFO}{Fore.YELLOW} {texto}")

def pausar_pantalla():
    input(f"\n{FLECHA} {Fore.WHITE}Presioná ENTER para volver al MENÚ PRINCIPAL...")

def limpiar_pantalla():
    sys.stdout.write("\033[2J\033[H")
    sys.stdout.flush()

def pedir_input_validado(prompt, validar, msg_error, refrescar_pantalla=None):
    error_actual = None
    while True:
        if refrescar_pantalla:
            refrescar_pantalla(texto_error=error_actual)
            error_actual = None

        valor = input(f"\n{FLECHA} {prompt}").strip()
        if valor.lower() == "menu":
            raise KeyboardInterrupt
        if validar(valor):
            return valor
        else:
            if refrescar_pantalla:
                error_actual = msg_error
            else:
                mensaje_error(msg_error)

def mostrar_productos(lista, mensaje_vacio="No hay productos cargados para mostrar", mensaje_custom=None, color_mensaje=Fore.LIGHTBLACK_EX, highlight_id=None):
    if not lista:
        mensaje = mensaje_custom if mensaje_custom is not None else mensaje_vacio
        ancho_visible_mensaje = len(mensaje)
        if USE_EMOJI and CROSS in mensaje:
            ancho_visible_mensaje += 1
        ancho_interno = ancho_visible_mensaje + 2
        linea_vacia = f"│{' ' * ancho_interno}│"
        print(f"{Fore.LIGHTBLUE_EX}┌{'─' * ancho_interno}┐")
        print(f"{Fore.LIGHTBLUE_EX}{linea_vacia}")
        print(f"{Fore.LIGHTBLUE_EX}│ {color_mensaje}{mensaje}{Fore.LIGHTBLUE_EX} │")
        print(f"{Fore.LIGHTBLUE_EX}{linea_vacia}")
        print(f"{Fore.LIGHTBLUE_EX}└{'─' * ancho_interno}┘")
        return

    ANCHO_MAX_DESC = 40
    ancho_id = max([len("ID")] + [len(str(p[K.COL_ID])) for p in lista]) + 2
    ancho_nombre = max([len("Producto")] + [len(p[K.COL_NOMBRE]) for p in lista]) + 2
    ancho_desc = min(ANCHO_MAX_DESC, max([len("Descripción")] + [len(p[K.COL_DESCRIPCION] or "") for p in lista])) + 2
    ancho_cant = max([len("Cant.")] + [len(str(p[K.COL_CANTIDAD])) for p in lista]) + 2
    ancho_precio = max([len("Precio")] + [len(f"${p[K.COL_PRECIO]:.2f}") for p in lista]) + 2
    ancho_cat = max([len("Categoría")] + [len(p[K.COL_CATEGORIA]) for p in lista]) + 2

    ancho_total_interno = ancho_id + ancho_nombre + ancho_desc + ancho_cant + ancho_precio + ancho_cat + 3

    print(f"{Fore.LIGHTBLUE_EX}┌{'─' * ancho_total_interno}┐")

    cabecera = (f"{Style.BRIGHT}{Fore.YELLOW}{'ID':<{ancho_id}}{'Producto':<{ancho_nombre}}"
                f"{'Descripción':<{ancho_desc}}{'Cant.':<{ancho_cant}}"
                f"{'Precio':>{ancho_precio}} {'Categoría':<{ancho_cat}}")
    print(f"{Fore.LIGHTBLUE_EX}│ {cabecera}{Style.RESET_ALL}{Fore.LIGHTBLUE_EX} │{Style.RESET_ALL}")


    for p in lista:
        if p[K.COL_ID] == highlight_id:
            row_color = Fore.YELLOW + Style.BRIGHT
            reset_color = Style.RESET_ALL + Fore.LIGHTBLUE_EX
        else:
            row_color = ""
            reset_color = ""

        print(f"{Fore.LIGHTBLUE_EX}├{'─' * ancho_total_interno}┤")
        descripcion = p[K.COL_DESCRIPCION] or ""
        lineas_desc = []
        if len(descripcion) > ancho_desc:
            lineas_desc.append(descripcion[:ancho_desc])
            resto = descripcion[ancho_desc:]
            if len(resto) > ancho_desc:
                lineas_desc.append(resto[:ancho_desc-3] + "...")
            else:
                lineas_desc.append(resto)
        else:
            lineas_desc.append(descripcion)

        fila_precio = f"${p[K.COL_PRECIO]:.2f}"
        fila = (f"{row_color}{p[K.COL_ID]:<{ancho_id}}{row_color}{p[K.COL_NOMBRE]:<{ancho_nombre}}"
                f"{row_color}{lineas_desc[0]:<{ancho_desc}}"
                f"{row_color}{p[K.COL_CANTIDAD]:<{ancho_cant}}"
                f"{row_color}{fila_precio:>{ancho_precio}} {row_color}{p[K.COL_CATEGORIA]:<{ancho_cat}}{reset_color}")
        print(f"{Fore.LIGHTBLUE_EX}│ {fila} │")

        if len(lineas_desc) > 1:
            espacio_izq = ' ' * (ancho_id + ancho_nombre)
            espacio_der = ' ' * (ancho_cant + ancho_precio + ancho_cat + 1)
            fila_extra = f"{row_color}{espacio_izq}{lineas_desc[1]:<{ancho_desc}}{espacio_der}{reset_color}"
            print(f"{Fore.LIGHTBLUE_EX}│ {fila_extra} │")

    print(f"{Fore.LIGHTBLUE_EX}└{'─' * ancho_total_interno}┘")

def despedida():
    limpiar_pantalla()
    print(f"{Fore.CYAN}\n    ╔════════════════════════════════════════════════════╗\n"
          f"    ║                                                    ║\n"
          f"    ║      ¡Gracias por usar el Gestor de Productos!     ║\n"
          f"    ║                                                    ║\n"
          f"    ║                     ¡Hasta pronto!                 ║\n"
          f"    ║                                                    ║\n"
          f"    ╚════════════════════════════════════════════════════╝\n")
    return True

# ==============================================================================
# 4. FUNCIONES DE VALIDACIÓN
# ==============================================================================

def validar_no_vacio(v):
    return bool(v)

def validar_opcion_menu(v, c):
    return v.isdigit() and 1 <= int(v) <= c

def validar_ids_producto(v, ids_validos):
    return v in ids_validos

def validar_confirmacion(v):
    return v.lower() in ('s', 'si', 'n', 'no')

def validar_entero_positivo(v):
    return v.isdigit() and int(v) > 0

def validar_float_positivo(v):
    try:
        return float(v) > 0
    except ValueError:
        return False
