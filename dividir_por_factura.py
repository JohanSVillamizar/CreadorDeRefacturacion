import os
import pandas as pd
import tkinter as tk
from tkinter import filedialog, messagebox
import threading

COLOR_FONDO = '#F0F0F0'
COLOR_TEXTO = '#333333'
COLOR_PRINCIPAL = '#D12203'
COLOR_BOTON = '#D12203'
COLOR_BOTON_HOVER = '#A91A02'
COLOR_INFO = '#4564A8'

def on_enter(e):
    if btn_procesar['state'] == 'normal':
        e.widget['bg'] = COLOR_BOTON_HOVER

def on_leave(e):
    if btn_procesar['state'] == 'normal':
        e.widget['bg'] = COLOR_BOTON

def procesar_archivo_thread(ruta_excel, directorio_salida):
    try:
        dtype_map = {'numero': str, 'codigo': str, 'bodega': str}
        df = pd.read_excel(ruta_excel, dtype=dtype_map)

        grupos = list(df.groupby(['numero', 'nit']))

        for (numero, nit), group in grupos:
            columnas = ['codigo', 'precio', 'cantidad', 'bodega']
            df_out = group[columnas].copy()
            df_out['bodega'] = df_out['bodega'].astype(str)
            fin_row = pd.DataFrame([['FIN'] + [''] * (len(columnas) - 1)], columns=columnas)
            df_out = pd.concat([df_out, fin_row], ignore_index=True)
            nombre_archivo = f'{numero}_{nit}.xlsx'
            ruta_archivo = os.path.join(directorio_salida, nombre_archivo)
            df_out.to_excel(ruta_archivo, index=False)

        def finalizar():
            lbl_status.config(text="")
            btn_procesar.config(state='normal')
            messagebox.showinfo("Proceso completado", "Archivos generados correctamente.")

        root.after(0, finalizar)

    except Exception as e:
        def error():
            lbl_status.config(text="")
            btn_procesar.config(state='normal')
            messagebox.showerror("Error", f"Ocurrió un error: {e}")

        root.after(0, error)

def iniciar_proceso():
    messagebox.showinfo(
        "Instrucción",
        "Seleccione el archivo base completo para procesar las facturas.\n"
        "Debe contener las columnas: numero(pedido original), codigo, precio, cantidad, bodega, nit.\n"
        "Recuerde que las columnas codigo y bodega deben ser de tipo texto."
    )

    ruta_excel = filedialog.askopenfilename(
        title="Seleccionar archivo Excel",
        filetypes=[("Archivos Excel", "*.xlsx *.xls")]
    )
    if not ruta_excel:
        return

    directorio_salida = filedialog.askdirectory(title="Seleccionar carpeta donde guardar archivos")
    if not directorio_salida:
        return

    btn_procesar.config(state='disabled')
    lbl_status.config(text="Procesando, por favor espere...")
    threading.Thread(target=procesar_archivo_thread, args=(ruta_excel, directorio_salida), daemon=True).start()

root = tk.Tk()
root.title("Procesar facturas - SUMATEC SAS BIC")
root.geometry("480x290")
root.configure(bg=COLOR_FONDO)

icon_label = tk.Label(root, text="📁", font=("Segoe UI Emoji", 45), bg=COLOR_FONDO)
icon_label.pack(pady=(25, 8))

label_info = tk.Label(
    root,
    text="Seleccione el archivo base completo para procesar",
    bg=COLOR_FONDO,
    fg=COLOR_TEXTO,
    font=("Segoe UI", 13, "bold"),
    wraplength=440,
    justify="center"
)
label_info.pack(pady=(0, 15))

btn_procesar = tk.Button(
    root,
    text="Seleccionar archivo y procesar",
    bg=COLOR_BOTON,
    fg='white',
    activebackground=COLOR_BOTON_HOVER,
    font=("Segoe UI", 14, "bold"),
    relief="flat",
    padx=25,
    pady=12,
    borderwidth=0,
    command=iniciar_proceso
)
btn_procesar.pack()

btn_procesar.bind("<Enter>", on_enter)
btn_procesar.bind("<Leave>", on_leave)

lbl_status = tk.Label(
    root,
    text="",
    bg=COLOR_FONDO,
    fg=COLOR_INFO,
    font=("Segoe UI", 12, "bold")
)
lbl_status.pack(pady=20)

root.mainloop()