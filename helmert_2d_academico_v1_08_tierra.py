import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import math

try:
    import numpy as np
except ImportError:
    raise SystemExit("Falta NumPy. Instale con: python -m pip install numpy")

try:
    from openpyxl import load_workbook, Workbook
except ImportError:
    raise SystemExit("Falta openpyxl. Instale con: python -m pip install openpyxl")


def calcular_helmert(puntos):
    if len(puntos) < 2:
        raise ValueError("Se requieren al menos 2 puntos comunes.")
    A, L = [], []
    for nombre, n1, e1, n2, e2 in puntos:
        A.append([1.0, 0.0, n1, -e1]); L.append(n2)
        A.append([0.0, 1.0, e1, n1]); L.append(e2)
    A = np.array(A, dtype=float); L = np.array(L, dtype=float)
    if np.linalg.matrix_rank(A) < 4:
        raise ValueError("La geometria de los puntos no permite determinar los 4 parametros.")
    X = np.linalg.lstsq(A, L, rcond=None)[0]
    calculado = A @ X; residuos = calculado - L
    No, Eo, a, b = map(float, X)
    k = math.hypot(a, b); angulo = math.degrees(math.atan2(b, a))
    gl = 2 * len(puntos) - 4; vtv = float(residuos @ residuos)
    sigma0 = math.sqrt(vtv / gl) if gl > 0 else None
    return {"No": No, "Eo": Eo, "a": a, "b": b, "k": k, "angulo": angulo,
            "ppm": (k - 1.0) * 1000000.0, "gl": gl, "vtv": vtv,
            "sigma0": sigma0, "residuos": residuos}


def transformar(norte, este, parametros):
    norte_2 = parametros["No"] + parametros["a"] * norte - parametros["b"] * este
    este_2 = parametros["Eo"] + parametros["b"] * norte + parametros["a"] * este
    return norte_2, este_2


def gms(angulo):
    signo = "-" if angulo < 0 else "+"
    valor = abs(angulo); grados = int(valor); md = (valor - grados) * 60.0
    minutos = int(md); segundos = (md - minutos) * 60.0
    return f"{signo}{grados} grados {minutos:02d} min {segundos:08.5f} seg"


class App:
    def __init__(self, root):
        self.root = root
        self.parametros = None
        root.title("Transformacion Helmert 2D - Academico V1.08")
        root.geometry("1450x850")
        root.minsize(1150, 700)
        root.configure(bg="#F3EFE7")
        self.crear_interfaz()

    def crear_interfaz(self):
        cabecera = tk.Frame(self.root, bg="#5B4636")
        cabecera.pack(fill="x")
        cabecera.grid_columnconfigure(0, weight=3)
        cabecera.grid_columnconfigure(1, weight=2)

        izquierda = tk.Frame(cabecera, bg="#5B4636")
        izquierda.grid(row=0, column=0, sticky="nsew", padx=(20, 10), pady=12)
        tk.Label(izquierda, text="TRANSFORMACION HELMERT 2D", bg="#5B4636", fg="white",
                 font=("Segoe UI", 19, "bold"), anchor="w").pack(anchor="w")
        tk.Label(izquierda,
                 text="Transformacion de semejanza bidimensional de 4 parametros, para uso academico",
                 bg="#5B4636", fg="#E9DDCF", font=("Segoe UI", 10), anchor="w",
                 justify="left", wraplength=650).pack(anchor="w", pady=(3, 0))

        derecha = tk.Frame(cabecera, bg="#3E3026")
        derecha.grid(row=0, column=1, sticky="nsew")
        tk.Label(derecha, text="Creado por Rodrigo Orellana Ramírez", bg="#3E3026", fg="white",
                 font=("Segoe UI", 10, "bold"), anchor="w").pack(anchor="w", padx=18, pady=(8, 1))
        tk.Label(derecha, text="Ingeniero Geomensor", bg="#3E3026", fg="#E9DDCF",
                 font=("Segoe UI", 9, "bold"), anchor="w").pack(anchor="w", padx=18, pady=1)
        tk.Label(derecha,
                 text=("Para consultas académicas, profesionales o relacionadas con la aplicación, "
                       "puede utilizar los datos de contacto:"),
                 bg="#3E3026", fg="#E9DDCF", font=("Segoe UI", 8), anchor="w",
                 justify="left", wraplength=480).pack(anchor="w", padx=18, pady=(2, 1))
        tk.Label(derecha,
                 text="rodrigo.orellana@ingeodat.cl / rodrigo.orellana74@gmail.com",
                 bg="#3E3026", fg="white", font=("Segoe UI", 8, "bold"), anchor="w",
                 justify="left", wraplength=480).pack(anchor="w", padx=18, pady=(1, 8))

        notebook = ttk.Notebook(self.root)
        notebook.pack(fill="both", expand=True, padx=10, pady=10)
        self.tab_transformacion = tk.Frame(notebook, bg="#F3EFE7")
        self.tab_modelo = tk.Frame(notebook, bg="#F3EFE7")
        self.tab_instrucciones = tk.Frame(notebook, bg="#F3EFE7")
        notebook.add(self.tab_transformacion, text=" Transformacion ")
        notebook.add(self.tab_modelo, text=" Modelo matematico ")
        notebook.add(self.tab_instrucciones, text=" Instrucciones de uso ")
        self.crear_transformacion(); self.crear_modelo(); self.crear_instrucciones()

        pie = tk.Frame(self.root, bg="#3E3026")
        pie.pack(fill="x", side="bottom")
        tk.Label(pie, text="Transformacion Helmert 2D - Aplicacion para uso academico",
                 bg="#3E3026", fg="white", font=("Segoe UI", 9)).pack(pady=6)

    def crear_transformacion(self):
        area = tk.Frame(self.tab_transformacion, bg="#F3EFE7")
        area.pack(fill="both", expand=True, padx=6, pady=6)
        area.grid_columnconfigure(0, weight=1, uniform="columnas")
        area.grid_columnconfigure(1, weight=1, uniform="columnas")
        area.grid_rowconfigure(0, weight=1)
        izq = ttk.LabelFrame(area, text="1. Determinacion de parametros Helmert 2D")
        der = ttk.LabelFrame(area, text="2. Puntos a transformar")
        izq.grid(row=0, column=0, sticky="nsew", padx=(0, 5))
        der.grid(row=0, column=1, sticky="nsew", padx=(5, 0))
        self.crear_columna_parametros(izq)
        self.crear_columna_transformacion(der)

    def crear_columna_parametros(self, parent):
        tk.Label(parent, text="Ingrese puntos comunes con coordenadas conocidas en ambos sistemas.",
                 justify="left", wraplength=600).pack(anchor="w", padx=8, pady=(8, 4))
        ingreso = tk.Frame(parent); ingreso.pack(fill="x", padx=8)
        etiquetas = ["Vertice", "Norte S1", "Este S1", "Norte S2", "Este S2"]
        self.ent_control = []
        for i, etiqueta in enumerate(etiquetas):
            tk.Label(ingreso, text=etiqueta, font=("Segoe UI", 8, "bold")).grid(row=0, column=i, padx=2)
            caja = ttk.Entry(ingreso, width=13); caja.grid(row=1, column=i, padx=2, pady=3)
            self.ent_control.append(caja)
        ttk.Button(ingreso, text="Agregar", command=self.agregar_control).grid(row=2, column=0, padx=2, pady=4, sticky="ew")
        ttk.Button(ingreso, text="Eliminar", command=self.eliminar_control).grid(row=2, column=1, padx=2, pady=4, sticky="ew")

        columnas = ("vertice", "n1", "e1", "n2", "e2")
        self.tabla_control = ttk.Treeview(parent, columns=columnas, show="headings", height=7)
        for columna, titulo in zip(columnas, etiquetas):
            self.tabla_control.heading(columna, text=titulo)
            self.tabla_control.column(columna, width=112, anchor="center")
        self.tabla_control.pack(fill="x", padx=8, pady=5)

        botones = tk.Frame(parent); botones.pack(fill="x", padx=8, pady=5)
        tk.Button(botones, text="CALCULAR PARAMETROS", command=self.calcular, bg="#6F7550", fg="white",
                  font=("Segoe UI", 9, "bold"), relief="flat", padx=10, pady=6).pack(side="left")
        ttk.Button(botones, text="Cargar ejemplo", command=self.cargar_ejemplo).pack(side="left", padx=6)
        ttk.Button(botones, text="Limpiar", command=self.limpiar_parametros).pack(side="left")

        ttk.Label(parent, text="Resultado del ajuste", font=("Segoe UI", 10, "bold")).pack(anchor="w", padx=8, pady=(6, 2))
        frame_resultados = tk.Frame(parent); frame_resultados.pack(fill="both", expand=True, padx=8, pady=(0, 8))
        scroll = ttk.Scrollbar(frame_resultados, orient="vertical"); scroll.pack(side="right", fill="y")
        self.resultados = tk.Text(frame_resultados, font=("Consolas", 9), height=14, yscrollcommand=scroll.set)
        self.resultados.pack(fill="both", expand=True); scroll.config(command=self.resultados.yview)

    def crear_columna_transformacion(self, parent):
        tk.Label(parent,
                 text="Agregue puntos individualmente o importe un archivo Excel con las columnas: Vertice, Norte y Este.",
                 justify="left", wraplength=600).pack(anchor="w", padx=8, pady=(8, 4))
        ingreso = tk.Frame(parent); ingreso.pack(fill="x", padx=8)
        etiquetas = ["Vertice", "Norte S1", "Este S1"]
        self.ent_nuevo = []
        for i, etiqueta in enumerate(etiquetas):
            tk.Label(ingreso, text=etiqueta, font=("Segoe UI", 8, "bold")).grid(row=0, column=i, padx=3)
            caja = ttk.Entry(ingreso, width=18); caja.grid(row=1, column=i, padx=3, pady=3)
            self.ent_nuevo.append(caja)
        ttk.Button(ingreso, text="Agregar punto", command=self.agregar_nuevo).grid(row=1, column=3, padx=5)

        barra = tk.Frame(parent); barra.pack(fill="x", padx=8, pady=5)
        ttk.Button(barra, text="IMPORTAR EXCEL", command=self.importar_excel).pack(side="left")
        ttk.Button(barra, text="Eliminar seleccionado", command=self.eliminar_nuevo).pack(side="left", padx=6)
        ttk.Button(barra, text="Limpiar puntos", command=self.limpiar_nuevos).pack(side="left")

        columnas = ("vertice", "n1", "e1", "n2", "e2")
        encabezados = ["Vertice", "Norte S1", "Este S1", "Norte S2", "Este S2"]
        self.tabla_nuevos = ttk.Treeview(parent, columns=columnas, show="headings", height=12)
        for columna, titulo in zip(columnas, encabezados):
            self.tabla_nuevos.heading(columna, text=titulo)
            self.tabla_nuevos.column(columna, width=112, anchor="center")
        self.tabla_nuevos.pack(fill="both", expand=True, padx=8, pady=5)

        acciones = tk.Frame(parent); acciones.pack(fill="x", padx=8, pady=(4, 8))
        tk.Button(acciones, text="TRANSFORMAR PUNTOS", command=self.transformar_puntos, bg="#5B4636", fg="white",
                  font=("Segoe UI", 9, "bold"), relief="flat", padx=10, pady=6).pack(side="left")
        ttk.Button(acciones, text="EXPORTAR RESULTADOS A EXCEL", command=self.exportar_excel).pack(side="left", padx=7)

    def crear_modelo(self):
        texto = """TRANSFORMACION HELMERT 2D
Transformacion de semejanza bidimensional de 4 parametros

MODELO MATEMATICO
============================================================

N2 = No + a*N1 - b*E1
E2 = Eo + b*N1 + a*E1

donde:
N1, E1 = Coordenadas del Sistema 1
N2, E2 = Coordenadas del Sistema 2
No = Traslacion Norte
Eo = Traslacion Este

a = k*cos(theta)
b = k*sin(theta)

k = sqrt(a^2 + b^2)
theta = atan2(b,a)

PARAMETROS
============================================================
1. Traslacion Norte (No)
2. Traslacion Este (Eo)
3. Rotacion (theta)
4. Factor de escala (k)

USO DE DOS PUNTOS COMUNES
============================================================
Dos puntos proporcionan 4 observaciones para 4 incognitas.
El sistema queda exactamente determinado y los grados de libertad son cero.
No existe redundancia para un analisis estadistico interno.

USO DE TRES O MAS PUNTOS
============================================================
Con tres o mas puntos existe redundancia.
El sistema se resuelve mediante minimos cuadrados.

Modelo matricial:
A * X = L

Se busca minimizar:
vT * v

En este programa:
v = calculado - observado

Cuando existen grados de libertad:
sigma0 = sqrt((vT*v) / gl)

INTERPRETACION ACADEMICA
============================================================
Un residuo elevado constituye un indicador que debe ser revisado, pero no demuestra por si solo que un punto sea incorrecto.
El analisis debe considerar precision, calidad, identificacion, distribucion geometrica, sistema de referencia y adecuacion del modelo."""
        self.crear_texto_pestana(self.tab_modelo, texto)

    def crear_instrucciones(self):
        texto = """INSTRUCCIONES DE USO
============================================================

1. DEFINIR LOS PUNTOS COMUNES
En la columna izquierda ingrese al menos dos vertices cuyas coordenadas sean conocidas en los dos sistemas.

2. CALCULAR LOS PARAMETROS
Presione CALCULAR PARAMETROS.
Con 2 puntos el sistema queda exactamente determinado.
Con 3 o mas puntos se realiza un ajuste por minimos cuadrados y se muestran los residuos.

3. INGRESAR PUNTOS A TRANSFORMAR
En la columna derecha puede ingresar puntos manualmente indicando Vertice, Norte S1 y Este S1.

4. IMPORTAR DESDE EXCEL
Puede utilizar IMPORTAR EXCEL.
La primera hoja debe tener en la fila 1 exactamente:
Vertice | Norte | Este
Los datos comienzan en la fila 2.

5. TRANSFORMAR
Despues de calcular los parametros, presione TRANSFORMAR PUNTOS.
Se completaran las columnas Norte S2 y Este S2.

6. EXPORTAR RESULTADOS
Presione EXPORTAR RESULTADOS A EXCEL para guardar Vertice, Norte S1, Este S1, Norte S2 y Este S2.

7. RECOMENDACION ACADEMICA
Con dos puntos no existe redundancia. Con tres o mas puntos pueden analizarse residuos, considerando tambien la distribucion geometrica y la calidad de los controles.

8. FORMATO NUMERICO
El ingreso manual acepta punto o coma decimal. En Excel, Norte y Este deben ser valores numericos.

AUTOR Y CONTACTO
============================================================
Aplicacion desarrollada con fines academicos por Rodrigo Orellana Ramírez, Ingeniero Geomensor.

Para consultas académicas, profesionales o relacionadas con la aplicación, puede utilizar los datos de contacto indicados en la cabecera."""
        self.crear_texto_pestana(self.tab_instrucciones, texto)

    def crear_texto_pestana(self, parent, texto):
        frame = tk.Frame(parent); frame.pack(fill="both", expand=True, padx=15, pady=15)
        scroll = ttk.Scrollbar(frame, orient="vertical"); scroll.pack(side="right", fill="y")
        caja = tk.Text(frame, wrap="word", font=("Consolas", 11), yscrollcommand=scroll.set)
        caja.pack(fill="both", expand=True); scroll.config(command=caja.yview)
        caja.insert("1.0", texto); caja.config(state="disabled")

    def agregar_control(self):
        try:
            valores = [caja.get().strip() for caja in self.ent_control]
            nombre = valores[0] or str(len(self.tabla_control.get_children()) + 1)
            numeros = [float(valor.replace(",", ".")) for valor in valores[1:]]
            self.tabla_control.insert("", "end", values=(nombre,) + tuple(format(n, ".4f") for n in numeros))
            for caja in self.ent_control: caja.delete(0, tk.END)
            self.parametros = None
        except ValueError:
            messagebox.showerror("Error", "Ingrese coordenadas numericas validas.")

    def eliminar_control(self):
        for item in self.tabla_control.selection(): self.tabla_control.delete(item)
        self.parametros = None

    def obtener_control(self):
        puntos = []
        for item in self.tabla_control.get_children():
            valores = self.tabla_control.item(item, "values")
            puntos.append((str(valores[0]), float(valores[1]), float(valores[2]), float(valores[3]), float(valores[4])))
        return puntos

    def calcular(self):
        try:
            puntos = self.obtener_control()
            self.parametros = calcular_helmert(puntos)
            p = self.parametros
            lineas = [
                "TRANSFORMACION HELMERT 2D", "=" * 62,
                "Puntos comunes       : " + str(len(puntos)),
                "No                   : " + format(p["No"], ".6f") + " m",
                "Eo                   : " + format(p["Eo"], ".6f") + " m",
                "a                    : " + format(p["a"], ".12f"),
                "b                    : " + format(p["b"], ".12f"),
                "Factor escala k       : " + format(p["k"], ".12f"),
                "Diferencia de escala : " + format(p["ppm"], ".3f") + " ppm",
                "Rotacion             : " + format(p["angulo"], ".10f") + " grados",
                "Rotacion GMS         : " + gms(p["angulo"]), ""
            ]
            if len(puntos) == 2:
                lineas += ["ANALISIS ACADEMICO", "Sistema exactamente determinado.",
                           "Grados de libertad = 0.", "",
                           "Con dos puntos comunes se determinan los cuatro parametros.",
                           "No existe redundancia para analizar estadisticamente inconsistencias."]
            else:
                lineas += ["AJUSTE POR MINIMOS CUADRADOS",
                           "Grados de libertad   : " + str(p["gl"]),
                           "Sigma 0              : " + format(p["sigma0"], ".6f") + " m",
                           "vT*v                 : " + format(p["vtv"], ".8f") + " m2", "",
                           "{:<15}{:>13}{:>13}{:>13}".format("Punto", "vN (m)", "vE (m)", "Modulo")]
                modulos = []
                for i, punto in enumerate(puntos):
                    vN = float(p["residuos"][2 * i]); vE = float(p["residuos"][2 * i + 1]); modulo = math.hypot(vN, vE)
                    modulos.append((punto[0], modulo))
                    lineas.append("{:<15}{:>13.5f}{:>13.5f}{:>13.5f}".format(punto[0], vN, vE, modulo))
                mayor = max(modulos, key=lambda elemento: elemento[1])
                lineas += ["", "Mayor residuo 2D: " + str(mayor[0]) + " (" + format(mayor[1], ".5f") + " m)"]
            self.resultados.delete("1.0", tk.END)
            self.resultados.insert("1.0", "\n".join(lineas))
        except Exception as error:
            messagebox.showerror("Error de calculo", str(error))

    def cargar_ejemplo(self):
        for item in self.tabla_control.get_children(): self.tabla_control.delete(item)
        datos = [
            ("PR-BP3", 5749.507, 19548.540, 7405377.625, 519365.953),
            ("AUX4", 4340.350, 19698.944, 7403969.684, 519516.603)
        ]
        for punto in datos:
            self.tabla_control.insert("", "end", values=(punto[0], format(punto[1], ".4f"), format(punto[2], ".4f"),
                                                          format(punto[3], ".4f"), format(punto[4], ".4f")))
        self.parametros = None
        self.resultados.delete("1.0", tk.END)
        self.resultados.insert("1.0", "Ejemplo cargado.\n\nPresione CALCULAR PARAMETROS.")

    def limpiar_parametros(self):
        for item in self.tabla_control.get_children(): self.tabla_control.delete(item)
        self.resultados.delete("1.0", tk.END)
        self.parametros = None

    def agregar_nuevo(self):
        try:
            nombre = self.ent_nuevo[0].get().strip() or str(len(self.tabla_nuevos.get_children()) + 1)
            norte = float(self.ent_nuevo[1].get().replace(",", "."))
            este = float(self.ent_nuevo[2].get().replace(",", "."))
            self.tabla_nuevos.insert("", "end", values=(nombre, format(norte, ".4f"), format(este, ".4f"), "", ""))
            for caja in self.ent_nuevo: caja.delete(0, tk.END)
        except ValueError:
            messagebox.showerror("Error", "Ingrese Norte y Este numericos.")

    def eliminar_nuevo(self):
        for item in self.tabla_nuevos.selection(): self.tabla_nuevos.delete(item)

    def limpiar_nuevos(self):
        for item in self.tabla_nuevos.get_children(): self.tabla_nuevos.delete(item)

    def importar_excel(self):
        ruta = filedialog.askopenfilename(title="Seleccionar archivo Excel",
                                          filetypes=[("Archivos Excel", "*.xlsx")])
        if not ruta: return
        libro = None
        try:
            libro = load_workbook(ruta, data_only=True, read_only=True)
            hoja = libro.active
            encabezados = []
            for columna in range(1, 4):
                valor = hoja.cell(1, columna).value
                encabezados.append("" if valor is None else str(valor).strip().lower())
            if encabezados != ["vertice", "norte", "este"]:
                raise ValueError("La primera fila debe contener exactamente:\n\nVertice | Norte | Este")
            contador = 0
            for fila in hoja.iter_rows(min_row=2, values_only=True):
                nombre, norte, este = fila[0], fila[1], fila[2]
                if nombre is None and norte is None and este is None: continue
                if nombre is None or norte is None or este is None:
                    raise ValueError("Existe una fila incompleta en el archivo Excel.")
                norte = float(norte); este = float(este)
                self.tabla_nuevos.insert("", "end", values=(str(nombre), format(norte, ".4f"), format(este, ".4f"), "", ""))
                contador += 1
            messagebox.showinfo("Importacion", "Puntos importados correctamente: " + str(contador))
        except Exception as error:
            messagebox.showerror("Error al importar", str(error))
        finally:
            if libro is not None: libro.close()

    def transformar_puntos(self):
        if self.parametros is None:
            messagebox.showwarning("Aviso", "Primero calcule los parametros Helmert 2D.")
            return
        items = self.tabla_nuevos.get_children()
        if not items:
            messagebox.showwarning("Aviso", "No hay puntos para transformar.")
            return
        try:
            contador = 0
            for item in items:
                valores = self.tabla_nuevos.item(item, "values")
                nombre = valores[0]; norte = float(valores[1]); este = float(valores[2])
                norte_2, este_2 = transformar(norte, este, self.parametros)
                self.tabla_nuevos.item(item, values=(nombre, format(norte, ".4f"), format(este, ".4f"),
                                                      format(norte_2, ".4f"), format(este_2, ".4f")))
                contador += 1
            messagebox.showinfo("Transformacion completada", "Puntos transformados: " + str(contador))
        except Exception as error:
            messagebox.showerror("Error de transformacion", str(error))

    def exportar_excel(self):
        items = self.tabla_nuevos.get_children()
        if not items:
            messagebox.showwarning("Aviso", "No hay puntos para exportar.")
            return
        for item in items:
            valores = self.tabla_nuevos.item(item, "values")
            if valores[3] == "" or valores[4] == "":
                messagebox.showwarning("Aviso", "Primero transforme todos los puntos.")
                return
        ruta = filedialog.asksaveasfilename(title="Guardar resultados Helmert 2D", defaultextension=".xlsx",
                                            filetypes=[("Archivos Excel", "*.xlsx")],
                                            initialfile="resultados_helmert_2d.xlsx")
        if not ruta: return
        try:
            libro = Workbook(); hoja = libro.active; hoja.title = "Resultados Helmert 2D"
            hoja.append(["Vertice", "Norte S1", "Este S1", "Norte S2", "Este S2"])
            for item in items:
                valores = self.tabla_nuevos.item(item, "values")
                hoja.append([valores[0], float(valores[1]), float(valores[2]), float(valores[3]), float(valores[4])])
            hoja.freeze_panes = "A2"; hoja.auto_filter.ref = hoja.dimensions
            for columna, ancho in {"A": 18, "B": 18, "C": 18, "D": 20, "E": 20}.items():
                hoja.column_dimensions[columna].width = ancho
            libro.save(ruta)
            messagebox.showinfo("Exportacion completada", "Los resultados fueron exportados correctamente a Excel.")
        except Exception as error:
            messagebox.showerror("Error al exportar", str(error))


def main():
    root = tk.Tk()
    App(root)
    root.mainloop()


if __name__ == "__main__":
    main()
