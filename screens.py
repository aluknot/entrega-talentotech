import database
import ui
import constants as K

# ==============================================================================
# LOGICA DE PRODUCTOS (PANTALLAS)
# ==============================================================================

CAMPOS_PRODUCTO = [
    {
        'id': K.COL_NOMBRE, 'label': 'Nombre', 'validador': ui.validar_no_vacio, 'tipo': str,
        'prompt': 'Ingresá el NOMBRE del producto', 'error': 'El nombre no puede estar vacío.'
    },
    {
        'id': K.COL_DESCRIPCION, 'label': 'Descripción', 'validador': lambda v: True, 'tipo': str,
        'prompt': 'Ingresá la DESCRIPCIÓN (opcional)', 'error': ''
    },
    {
        'id': K.COL_CANTIDAD, 'label': 'Cantidad', 'validador': ui.validar_entero_positivo, 'tipo': int,
        'prompt': 'Ingresá la CANTIDAD del producto', 'error': 'Ingresá un número entero mayor a cero.'
    },
    {
        'id': K.COL_PRECIO, 'label': 'Precio', 'validador': ui.validar_float_positivo, 'tipo': float,
        'prompt': 'Ingresá el PRECIO del producto', 'error': 'Ingresá un número válido mayor a cero.'
    },
    {
        'id': K.COL_CATEGORIA, 'label': 'Categoría', 'validador': ui.validar_no_vacio, 'tipo': str,
        'prompt': 'Ingresá la CATEGORÍA del producto', 'error': 'La categoría no puede estar vacía.'
    },
]

def agregar_producto():
    form_data = {}
    current_field_index = 0
    last_added_product_display = None
    success_msg_display = None
    error_msg_display = None

    def _render_agregar_producto_screen():
        nonlocal form_data, current_field_index, last_added_product_display, success_msg_display, error_msg_display

        ui.limpiar_pantalla()
        ui.mostrar_titulo("AGREGAR PRODUCTO")

        if success_msg_display:
            ui.mensaje_ok(success_msg_display)
            success_msg_display = None

        if last_added_product_display:
            print("\nProducto agregado recientemente:")
            ui.mostrar_productos([last_added_product_display])
            last_added_product_display = None

        ancho_formulario = 70
        print(f"\n{ui.Fore.LIGHTBLUE_EX}┌{'─' * (ancho_formulario + 2)}┐{ui.Style.RESET_ALL}")

        titulo_formulario = "FORMULARIO"
        espacio_total_titulo = ancho_formulario + 2 - len(titulo_formulario)
        espacio_izq_titulo = espacio_total_titulo // 2
        espacio_der_titulo = espacio_total_titulo - espacio_izq_titulo
        print(f"{ui.Fore.LIGHTBLUE_EX}│{ui.Style.RESET_ALL}{' ' * espacio_izq_titulo}{ui.Style.BRIGHT}{titulo_formulario}{ui.Style.NORMAL}{' ' * espacio_der_titulo}{ui.Fore.LIGHTBLUE_EX}│{ui.Style.RESET_ALL}")

        print(f"{ui.Fore.LIGHTBLUE_EX}├{'─' * (ancho_formulario + 2)}┤{ui.Style.RESET_ALL}")

        for i, campo_def in enumerate(CAMPOS_PRODUCTO):
            valor = form_data.get(campo_def['id'], "")

            linea_color = ""
            if i < current_field_index:
                linea_color = f" {ui.NUMEROS_MENU[i]} {ui.Fore.LIGHTBLUE_EX}{campo_def['label']}: {ui.Fore.LIGHTGREEN_EX}{valor}"
            elif i == current_field_index:
                linea_color = f" {ui.NUMEROS_MENU[i]} {ui.Fore.LIGHTBLUE_EX}{campo_def['label']}: {ui.Fore.LIGHTBLACK_EX}(pendiente)"
            else:
                linea_color = f" {ui.NUMEROS_MENU[i]} {ui.Fore.LIGHTBLUE_EX}{campo_def['label']}:"

            longitud_visible = len(ui.strip_ansi(linea_color))
            espacio_derecho = ' ' * (ancho_formulario + 2 - longitud_visible)

            print(f"{ui.Fore.LIGHTBLUE_EX}│{linea_color}{ui.Style.RESET_ALL}{espacio_derecho}{ui.Fore.LIGHTBLUE_EX}│{ui.Style.RESET_ALL}")

        print(f"{ui.Fore.LIGHTBLUE_EX}└{'─' * (ancho_formulario + 2)}┘{ui.Style.RESET_ALL}")

        ui.mensaje_opciones_extra("Completá los campos para agregar un nuevo producto.")

        if error_msg_display:
            ui.mensaje_error(error_msg_display)
            error_msg_display = None


    while True:
        if current_field_index >= len(CAMPOS_PRODUCTO):
            try:
                nuevo_id = database.agregar_producto(**form_data)
                if nuevo_id:
                    producto_agregado = database.obtener_producto_por_id(nuevo_id)
                    last_added_product_display = producto_agregado
                    success_msg_display = f"¡Producto '{producto_agregado[K.COL_NOMBRE]}' agregado con éxito!"
                else:
                    error_msg_display = "Error desconocido al agregar el producto a la base de datos."

                form_data = {}
                current_field_index = 0

            except Exception as e:
                error_msg_display = f"Ocurrió un error al agregar el producto: {e}"
                ui.pausar_pantalla()
                form_data = {}
                current_field_index = 0
            continue

        _render_agregar_producto_screen()

        campo_def = CAMPOS_PRODUCTO[current_field_index]
        try:
            valor_str = input(f"\n{ui.FLECHA} {campo_def['prompt']}: ").strip()
            if valor_str.lower() == 'menu':
                raise KeyboardInterrupt

            if not campo_def['validador'](valor_str):
                error_msg_display = campo_def['error']
                continue

            if valor_str or campo_def['id'] == K.COL_DESCRIPCION:
                if campo_def['tipo'] == int:
                    form_data[campo_def['id']] = int(valor_str)
                elif campo_def['tipo'] == float:
                    form_data[campo_def['id']] = float(valor_str)
                elif campo_def['id'] in [K.COL_NOMBRE, K.COL_CATEGORIA]:
                    form_data[campo_def['id']] = valor_str.title()
                else:
                    form_data[campo_def['id']] = valor_str
            else:
                 error_msg_display = campo_def['error']
                 continue

            current_field_index += 1

        except KeyboardInterrupt:
            return
        except ValueError:
            error_msg_display = campo_def['error']
            continue


def buscar_producto():
    ultimo_termino, ultimo_resultado = None, []

    def validar_busqueda(v):
        return v.lower() == 'borrar' or bool(v)

    while True:
        def refrescar_busqueda(texto_error=None):
            ui.limpiar_pantalla()
            ui.mostrar_titulo("BUSCAR PRODUCTO")
            print()

            productos_a_mostrar = database.obtener_productos() if ultimo_termino is None else ultimo_resultado

            if ultimo_termino is not None and not ultimo_resultado:
                mensaje_no_encontrado = f"{ui.CROSS} No se encontraron productos que coincidan con '{ultimo_termino}'."
                ui.mostrar_productos([], mensaje_custom=mensaje_no_encontrado, color_mensaje=ui.C.ROJO)
            else:
                ui.mostrar_productos(productos_a_mostrar)

            if ultimo_termino is not None:
                ui.mensaje_opciones_extra("Escribí 'borrar' para limpiar la búsqueda")
            else:
                ui.mensaje_volver()

            if texto_error:
                ui.mensaje_error(texto_error)
            elif ultimo_termino is not None:
                if ultimo_resultado:
                    ui.mensaje_ok(f"{len(ultimo_resultado)} producto(s) encontrado(s) con la búsqueda: '{ultimo_termino}'")

        productos_actuales = database.obtener_productos()
        if not productos_actuales and ultimo_termino is None:
            ui.limpiar_pantalla()
            ui.mostrar_titulo("BUSCAR PRODUCTO")
            print()
            ui.mostrar_productos([], "No hay productos cargados para buscar")
            ui.pausar_pantalla()
            return

        refrescar_busqueda()

        termino = ui.pedir_input_validado(
            "Ingresá un término para buscar: ",
            validar_busqueda,
            "El texto de búsqueda no puede estar vacío.",
            refrescar_pantalla=refrescar_busqueda
        ).lower()

        if termino == 'borrar':
            ultimo_termino = None
            ultimo_resultado = []
            continue

        ultimo_resultado = database.buscar_productos(termino)
        ultimo_termino = termino

def actualizar_producto():
    ultimo_ok = None

    def refrescar_pantalla(texto_error=None):
        nonlocal ultimo_ok
        productos = database.obtener_productos()
        ui.limpiar_pantalla()
        ui.mostrar_titulo("ACTUALIZAR PRODUCTO")
        print()
        ui.mostrar_productos(productos)

        if not productos:
            ui.pausar_pantalla()
            return None

        ui.mensaje_volver()
        if ultimo_ok:
            ui.mensaje_ok(ultimo_ok)
            ultimo_ok = None

        if texto_error:
            ui.mensaje_error(texto_error)

        return productos

    while True:
        productos_actuales = refrescar_pantalla()
        if productos_actuales is None:
            return

        try:
            ids_validos = [str(p['id']) for p in productos_actuales]
            id_a_editar_str = ui.pedir_input_validado(
                "Ingresá el ID del producto a editar: ",
                lambda v: ui.validar_ids_producto(v, ids_validos),
                "Ingresá un ID de producto válido.",
                refrescar_pantalla=refrescar_pantalla
            )
            producto_a_editar = next((p for p in productos_actuales if str(p['id']) == id_a_editar_str), None)

            if producto_a_editar:
                ui.limpiar_pantalla()
                ui.mostrar_titulo("EDITAR PRODUCTO")
                print("\nEditando producto:")
                ui.mostrar_productos([producto_a_editar])
                ui.mensaje_opciones_extra("Escribí 'volver' para regresar a la selección de producto")

                nuevos_datos = {}
                campos = [K.COL_NOMBRE, K.COL_DESCRIPCION, K.COL_CANTIDAD, K.COL_PRECIO, K.COL_CATEGORIA]
                edicion_interrumpida = False

                for campo in campos:
                    error_actual_edicion = None
                    while True:
                        if error_actual_edicion:
                            ui.mensaje_error(error_actual_edicion)
                            error_actual_edicion = None

                        try:
                            valor_actual = producto_a_editar[campo]
                            prompt = f"Nuevo {campo.replace('_', ' ')} (actual: {valor_actual}, dejá en blanco para no cambiar): "
                            nuevo_valor = input(f"\n{ui.C.NEGRITA}{ui.FLECHA} {prompt}{ui.C.RESET}").strip()

                            if nuevo_valor.lower() == 'menu': raise KeyboardInterrupt
                            if nuevo_valor.lower() == 'volver':
                                edicion_interrumpida = True
                                break

                            if nuevo_valor == "":
                                nuevos_datos[campo] = valor_actual
                                break

                            if campo in [K.COL_NOMBRE, K.COL_CATEGORIA]:
                                if not ui.validar_no_vacio(nuevo_valor):
                                    error_actual_edicion = f"El campo {campo.replace('_', ' ')} no puede estar vacío."
                                    continue
                                nuevos_datos[campo] = nuevo_valor.title()
                            elif campo == K.COL_CANTIDAD:
                                if not ui.validar_entero_positivo(nuevo_valor):
                                    error_actual_edicion = "La cantidad debe ser un número entero mayor a cero."
                                    continue
                                nuevos_datos[campo] = int(nuevo_valor)
                            elif campo == K.COL_PRECIO:
                                if not ui.validar_float_positivo(nuevo_valor):
                                    error_actual_edicion = "El precio debe ser un número mayor a cero."
                                    continue
                                nuevos_datos[campo] = float(nuevo_valor)
                            else:
                                nuevos_datos[campo] = nuevo_valor

                            break
                        except ValueError:
                            error_actual_edicion = "Ingresá un valor numérico válido."

                    if edicion_interrumpida:
                        break

                if not edicion_interrumpida:
                    nombre_final = nuevos_datos.get(K.COL_NOMBRE, producto_a_editar[K.COL_NOMBRE])
                    database.actualizar_producto(
                        producto_a_editar[K.COL_ID],
                        nombre_final,
                        nuevos_datos.get(K.COL_DESCRIPCION, producto_a_editar[K.COL_DESCRIPCION]),
                        nuevos_datos.get(K.COL_CANTIDAD, producto_a_editar[K.COL_CANTIDAD]),
                        nuevos_datos.get(K.COL_PRECIO, producto_a_editar[K.COL_PRECIO]),
                        nuevos_datos.get(K.COL_CATEGORIA, producto_a_editar[K.COL_CATEGORIA])
                    )
                    ultimo_ok = f"Producto '{nombre_final}' actualizado."

        except KeyboardInterrupt:
            return
        except ValueError as e:
            refrescar_pantalla(texto_error=str(e))
            input("\nPresioná ENTER para reintentar...")
            continue

def eliminar_productos():
    ultimo_ok = None
    productos = database.obtener_productos()

    while True:
        if not productos:
            ui.limpiar_pantalla()
            ui.mostrar_titulo("ELIMINAR PRODUCTOS")
            print()
            ui.mostrar_productos([], mensaje_vacio="No hay productos cargados para eliminar")
            if ultimo_ok: print(); ui.mensaje_ok(ultimo_ok)
            ui.pausar_pantalla()
            return

        def refrescar(texto_error=None):
            ui.limpiar_pantalla()
            ui.mostrar_titulo("ELIMINAR PRODUCTOS")
            print()
            ui.mostrar_productos(productos, mensaje_vacio="No hay productos cargados para eliminar")

            if not confirmando_todo:
                ui.mensaje_opciones_extra("Escribí 'todo' para eliminar todos los productos.")
            else:
                ui.mensaje_volver()

            if texto_error:
                ui.mensaje_error(texto_error)
            if ultimo_ok:
                ui.mensaje_ok(ultimo_ok)

        confirmando_todo = False
        refrescar()
        ultimo_ok = None

        try:
            ids_validos = [str(p[K.COL_ID]) for p in productos]
            def validar_id_o_todo(v): return v.lower() == "todo" or ui.validar_ids_producto(v, ids_validos)

            eleccion = ui.pedir_input_validado(
                "Ingresá el ID del producto a eliminar o 'todo': ",
                validar_id_o_todo,
                "Ingresá un ID válido o 'todo'.",
                refrescar
            )

            if eleccion.lower() == "todo":
                confirmando_todo = True
                confirmacion = ui.pedir_input_validado(
                    f"{ui.C.ROJO_BRI}¿Estás seguro de que querés eliminar TODOS los productos? (si/no): {ui.C.RESET}",
                    ui.validar_confirmacion,
                    "Por favor, respondé 'si' o 'no'.",
                    refrescar
                )
                if confirmacion.lower() in ('s', 'si'):
                    for p in productos:
                        database.eliminar_producto(p[K.COL_ID])
                    ultimo_ok = "Todos los productos fueron eliminados."
                    productos = []
                else:
                    ultimo_ok = "Eliminación cancelada."
            else:
                producto_a_eliminar = next((p for p in productos if str(p[K.COL_ID]) == eleccion), None)
                if producto_a_eliminar:
                    database.eliminar_producto(producto_a_eliminar[K.COL_ID])
                    ultimo_ok = f"Producto '{producto_a_eliminar[K.COL_NOMBRE]}' eliminado {ui.TRASH}"
                    productos = database.obtener_productos()

        except KeyboardInterrupt:
            return

def ver_productos_pantalla():
    ui.mostrar_titulo("LISTA DE PRODUCTOS")
    print()
    productos = database.obtener_productos()
    ui.mostrar_productos(productos)
