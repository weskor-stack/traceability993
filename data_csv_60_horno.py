__author__ = "Edgar Bonilla Rivas"
__copyright__ = "Copyright (C) 2025 Author Name"
__license__ = "AUTOMATYCO"
__version__ = "v2.0.0"

import os
import csv
from datetime import datetime
import conexion
import get_name_PC
from datetime import datetime, timezone 
import rfc3339
import getpass

# Encabezados para columnas C a K (las columnas A y B se dejan vacías en el encabezado)
ENCABEZADOS = [
    "Curing",
    "Initial temperature",
    "Final temperature",
    "Start time",
    "Final time",
    "Task result",
    "Lower limit",
    "Upper limit",
    "Total time",
    "Code_error"
]

def csv_file(name_piece):
    """Genera archivo CSV con el formato exacto del ejemplo"""
    try:
        # Obtener timestamp con formato RFC3339 + offset (ej. "2026-03-07T17:49:43Z 06:00")
        tasktimestamp = datetime.now(timezone.utc).astimezone()
        last_digit = str(tasktimestamp).split('-')
        timer2 = rfc3339.rfc3339(tasktimestamp, utc=True, use_system_timezone=False) + " " + last_digit[3]

        # Obtener datos básicos
        station = conexion.stations()
        type_station = station[4]
        station_name = station[2]
        
        name = conexion.pieces(name_piece)
        piece_id = name[0]
        piece_number = name[1]
        
        # Fecha/hora para testtime (mismo timer para todas las pruebas)
        current_time = timer2
        
        # Preparar datos para el CSV
        csv_data = []
        
        # FILAS 1-6: ESTRUCTURA DEL EJEMPLO
        csv_data.append(["Ver.", "1.0.0"])                                      # Fila 1
        csv_data.append([station_name, piece_number])                           # Fila 2
        csv_data.append([])                                                     # Fila 3
        csv_data.append([])                                                     # Fila 4
        csv_data.append([])                                                     # Fila 5
        csv_data.append(["ReadISN", "0", piece_number])                         # Fila 6

                # Agregar los campos llenados del configurador antes de las mediciones.
        datos_config = conexion.configurador()

        if not isinstance(datos_config, (tuple, list)) or len(datos_config) != 7:
            raise ValueError(
                "No se pudo leer la configuración general para generar el CSV."
            )

        campos_configurador = (
            ("program_name + version", datos_config[6]),
            ("machine_id", datos_config[0]),
            ("process_name", datos_config[1]),
            ("operator", datos_config[2]),
            ("station", datos_config[3]),
            ("product", datos_config[4]),
            ("shop_order", datos_config[5]),
        )

        for campo, valor in campos_configurador:
            if valor is not None and str(valor).strip():
                csv_data.append([campo, valor])
        
        # FILA 7: ENCABEZADOS (comenzando en columna C)
        csv_data.append(["", ""] + ENCABEZADOS)
        
        # Obtener todas las filas de datos según el tipo de estación
        filas_datos = []
        
        filas_datos = get_complete_rows(piece_id, station_name, current_time)
        
        # Agregar filas de datos (cada fila ya tiene 11 columnas: A, B, y C-K)
        csv_data.extend(filas_datos)
        
        name = conexion.pieces(name_piece)
        piece_id = name[0]
        duration = conexion.duration_json_horno(station[0], piece_id)
        
        taskresult = duration[0] # tabla duration

        # Generar nombre del archivo (igual que antes)
        name = piece_number
        # divisor = name.index(":")
        name2 = name.replace("-", "_").replace(":", "_")
        name_file = str(timer2[0:19]).replace("-", "_").replace(":", "_").replace(" ", "_")
        name_file = f"{name2}_{name_file}_{taskresult}_{station_name}"
        
        result = save_csv_file(csv_data, name_file)
        return result
        
    except Exception as e:
        print(f"[ERROR] csv_file(): {e}")
        return f"FAILED: {str(e)}"

def get_complete_rows(piece_id, station_name, current_time):
    """Devuelve lista de filas para estación completa (todos los tipos de prueba)"""
    filas = []
        
    station = conexion.stations()
    duracion = conexion.duration_json_horno(station[0], piece_id)
    # taskduration = duracion[2]
    taskresult = duracion[0] # tabla duration
    temp_inicial = duracion[1]
    temp_final = duracion[2]
    start_time = duracion[3]
    tasktimestamp = duracion[4]
    taskduration = duracion[5]
    metadata = duracion[6]
    code_error = duracion[7]
    lowerlimit = duracion[8]
    upperlimit = duracion[9]
    total_time = duracion[10]
    error = ""
    if code_error != "0":
        error = code_error
    else:
        error = ""
    fila = [
        "OVEN TEST",
        "",
        taskduration,
        temp_inicial,
        temp_final,
        start_time,
        tasktimestamp,
        taskresult,
        lowerlimit,
        upperlimit,
        total_time,
        error
    ]
    filas.append(fila)
    
    return filas

def save_csv_file(csv_data, filename):
    """Guarda los datos en archivo CSV con misma estructura de directorios que JSON"""
    try:
        usuario = getpass.getuser()
        today = datetime.now()
        today_year = str(today.year)
        today_month = today.strftime("%m")
        today_day = today.strftime("%d")
        
        file_data_bk = f"C:/AMC/CSV/{today_year}/{today_month}/{today_day}/"
        address_name = conexion.get_address()
        file_data = os.path.join(address_name,"Traceability",today_year,today_month,today_day,)
        
        os.makedirs(file_data_bk, exist_ok=True)
        os.makedirs(file_data, exist_ok=True)
        
        filepath_bk = os.path.join(file_data_bk, f"{filename}.csv")
        filepath = os.path.join(file_data, f"{filename}.csv")
        
        with open(filepath_bk, 'w', newline='', encoding='utf-8-sig') as csvfile:
            writer = csv.writer(csvfile)
            writer.writerows(csv_data)
        
        with open(filepath, 'w', newline='', encoding='utf-8-sig') as csvfile:
            writer = csv.writer(csvfile)
            writer.writerows(csv_data)
        
        print(f"[INFO] Archivo CSV generado: {filename}.csv")
        return "PASSED"
        
    except Exception as e:
        import traceback
        traceback.print_exc()

        print(f"[ERROR] csv_file(): {e}")
        return f"FAILED: {e}"

# Función para pruebas
# if __name__ == "__main__":
#     result = csv_file("P1517040-01-G:REV01:SANN26097000003")
#     print(f"Resultado: {result}")