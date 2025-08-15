# app.py
from __future__ import annotations
from typing import Optional, Dict, List
from storage import load_db, save_db, add_item, get_item, update_item, delete_item, search_items

# -------------------- Utilidades de entrada --------------------

def input_nonempty(prompt: str) -> str:
    while True:
        val = input(prompt).strip()
        if val:
            return val
        print("⚠️  No puede estar vacío.")

def input_float_pos(prompt: str) -> float:
    while True:
        raw = input(prompt).replace(",", ".").strip()
        try:
            val = float(raw)
            if val < 0:
                raise ValueError
            return val
        except ValueError:
            print("⚠️  Ingresa un número >= 0.")

def input_int_pos(prompt: str) -> int:
    while True:
        raw = input(prompt).strip()
        try:
            val = int(raw)
            if val < 0:
                raise ValueError
            return val
        except ValueError:
            print("⚠️  Ingresa un entero >= 0.")

def ask_yes_no(prompt: str) -> bool:
    return input(prompt + " [s/n]: ").strip().lower() in ("s","si","sí","y","yes","1","true")

# -------------------- Formateo de tablas --------------------

def truncate(s: str, n: int) -> str:
    s = str(s)
    return s if len(s) <= n else s[: n-1] + "…"

def print_table(items: List[Dict]) -> None:
    headers = ["ID","Nombre","Categoría","Cant.","Precio","Total","Descripción"]
    rows = []
    for it in items:
        total = float(it.get("precio_unitario",0.0)) * int(it.get("cantidad",0))
        rows.append([
            it.get("id",""),
            truncate(it.get("nombre",""), 24),
            truncate(it.get("categoria",""), 14),
            it.get("cantidad",0),
            f"{float(it.get('precio_unitario',0.0)):.2f}",
            f"{total:.2f}",
            truncate(it.get("descripcion",""), 30),
        ])
    # calcular anchos
    cols = list(zip(headers, *rows)) if rows else [(h,) for h in headers]
    widths = [max(len(str(x)) for x in col) for col in cols]
    def fmt(row): return " | ".join(str(v).ljust(w) for v, w in zip(row, widths))
    # imprimir
    print(fmt(headers))
    print("-+-".join("-"*w for w in widths))
    for r in rows:
        print(fmt(r))

# -------------------- Acciones CRUD --------------------

def registrar_articulo(db: Dict) -> None:
    print("\n== Registrar nuevo artículo ==")
    nombre = input_nonempty("Nombre: ")
    categoria = input_nonempty("Categoría: ")
    cantidad = input_int_pos("Cantidad: ")
    precio = input_float_pos("Precio unitario: ")
    descripcion = input("Descripción (opcional): ").strip()

    item = add_item(db, {
        "nombre": nombre,
        "categoria": categoria,
        "cantidad": cantidad,
        "precio_unitario": precio,
        "descripcion": descripcion
    })
    save_db(db)
    print(f"✅ Registrado con id {item['id']}.")

def buscar_articulos(db: Dict) -> None:
    print("\n== Búsqueda de artículos ==")
    modo = input("Buscar por (n)ombre o (c)ategoría [n/c]: ").strip().lower() or "n"
    if modo == "c":
        categoria = input_nonempty("Categoría exacta: ").casefold()
        results = search_items(db, category=categoria)
    else:
        nombre = input_nonempty("Texto en el nombre: ")
        results = search_items(db, name=nombre)

    if not results:
        print("Sin coincidencias.")
    else:
        print_table(results)

def editar_articulo(db: Dict) -> None:
    print("\n== Editar artículo ==")
    try:
        item_id = int(input_nonempty("ID del artículo a editar: "))
    except ValueError:
        print("ID inválido.")
        return
    it = get_item(db, item_id)
    if not it:
        print("⚠️  No existe ese ID.")
        return

    print("Deja el campo vacío para mantener el valor actual.")
    print(f"Actual: nombre={it['nombre']}, categoría={it['categoria']}, cantidad={it['cantidad']}, precio={it['precio_unitario']:.2f}")
    nombre = input("Nuevo nombre: ").strip() or it["nombre"]
    categoria = input("Nueva categoría: ").strip() or it["categoria"]

    cant_raw = input("Nueva cantidad: ").strip()
    if cant_raw:
        try: cantidad = int(cant_raw); assert cantidad >= 0
        except Exception: print("Cantidad inválida, se mantiene."); cantidad = it["cantidad"]
    else:
        cantidad = it["cantidad"]

    precio_raw = input("Nuevo precio unitario: ").replace(",", ".").strip()
    if precio_raw:
        try: precio = float(precio_raw); assert precio >= 0
        except Exception: print("Precio inválido, se mantiene."); precio = it["precio_unitario"]
    else:
        precio = it["precio_unitario"]

    descripcion = input("Nueva descripción: ").strip() or it.get("descripcion","")

    update_item(db, item_id, {
        "nombre": nombre,
        "categoria": categoria,
        "cantidad": cantidad,
        "precio_unitario": precio,
        "descripcion": descripcion
    })
    save_db(db)
    print("✅ Artículo actualizado.")

def eliminar_articulo(db: Dict) -> None:
    print("\n== Eliminar artículo ==")
    ident = input_nonempty("Ingresa ID del artículo: ")
    try:
        item_id = int(ident)
    except ValueError:
        print("⚠️  Debes indicar el ID numérico.")
        return

    it = get_item(db, item_id)
    if not it:
        print("⚠️  No existe ese ID.")
        return

    print("Vas a eliminar:")
    print_table([it])
    if ask_yes_no("¿Confirmas eliminar?"):
        ok = delete_item(db, item_id)
        if ok:
            save_db(db)
            print("🗑️  Eliminado.")
        else:
            print("No se pudo eliminar (ya no existe).")
    else:
        print("Cancelado.")

def listar_todos(db: Dict) -> None:
    print("\n== Lista completa de artículos ==")
    items = list(db.get("items", []))
    if not items:
        print("No hay artículos registrados.")
    else:
        # ordenar por id
        items.sort(key=lambda it: int(it["id"]))
        print_table(items)

# -------------------- Menú principal --------------------

def menu():
    db = load_db()
    opciones = {
        "1": ("Registrar un nuevo artículo", registrar_articulo),
        "2": ("Buscar artículos (por nombre o categoría)", buscar_articulos),
        "3": ("Editar un artículo existente", editar_articulo),
        "4": ("Eliminar un artículo", eliminar_articulo),
        "5": ("Listar todos los artículos", listar_todos),
        "6": ("Salir", None),
    }
    while True:
        print("\n=== REGISTRO DE PRESUPUESTO ===")
        for k, (txt, _) in opciones.items():
            print(f"{k}. {txt}")
        op = input("Elige una opción: ").strip()

        if op in opciones and op != "6":
            _, fn = opciones[op]
            try:
                fn(db)
            except Exception as e:
                print(f"❌ Error: {e}")
        elif op == "6":
            print("¡Hasta luego!")
            break
        else:
            print("Opción no válida.")

if __name__ == "__main__":
    menu()