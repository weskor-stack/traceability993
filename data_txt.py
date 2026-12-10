__author__ = "Edgar Bonilla Rivas"
__copyright__ = "Copyright (C) 2025 Author Name"
__license__ = "AUTOMATYCO"
__version__ = "v3.0.0"

import os
import csv
from datetime import datetime
import conexion
import get_name_PC
from datetime import datetime, timezone 
import rfc3339
import getpass
import pytz

# Encabezados para columnas C a K (las columnas A y B se dejan vacías en el encabezado)
# ENCABEZADOS se construye en csv_file según get_data_file().

def csv_file(name_piece):
    """Genera archivo CSV y archivo TXT con formato de tabla"""
    try:
        # Obtener timestamp con formato RFC3339 + offset (ej. "2026-03-07T17:49:43Z 06:00")
        mexico_tz = pytz.timezone("America/Mexico_City")
        tasktimestamp = datetime.now(mexico_tz)
        timer2 = rfc3339.rfc3339(tasktimestamp, utc=False)

        # Obtener datos básicos
        station = conexion.stations()
        if not station:
            raise ValueError("No hay una estación activa.")
        station_name = station[2]
        
        name = conexion.pieces(name_piece)
        if not name:
            raise ValueError("No se encontró la pieza.")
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
        
        fields = conexion.get_data_file()
        nombres_encabezados = {
            "value": "value",
            "low_limit": "lowerlimit",
            "high_limit": "upperlimit",
            "data_type": "data type",
            "unit": "units",
            "result": "result",
            "compoperator": "compoperator",
            "test_time": "testtime",
            "metadata": "metadata",
            "description": "description",
            "defect_code": "defect_code",
        }
        ENCABEZADOS = [nombres_encabezados[field] for field in fields]
        ENCABEZADOS.append("duration")

        # Agregar los campos llenados del configurador antes de las mediciones.
        datos_config = conexion.configurador()
        if not isinstance(datos_config, (tuple, list)) or len(datos_config) != 7:
            raise ValueError("No se pudo leer la configuración general para generar el TXT.")

        campos_configurador = (
            ("program_name + version", datos_config[6]),
            ("machine_id", datos_config[0]),
            ("process_name", datos_config[1]),
            ("operator", datos_config[2]),
            ("station", datos_config[3]),
            ("product", datos_config[4]),
            ("workorder", datos_config[5]),
        )
        for campo, valor in campos_configurador:
            if valor is not None and str(valor).strip():
                csv_data.append([campo, valor])

        # FILA 7: ENCABEZADOS (comenzando en columna C)
        csv_data.append(["", ""] + ENCABEZADOS)
        
        # Obtener todas las filas de datos según el tipo de estación
        filas_datos = []
        filas_datos = get_complete_rows(piece_id, station_name, current_time, fields)

        # Referencia original por tipo; ahora se usan las mediciones comunes.
        # if type_station == 1:  # Screwing
        # filas_datos = get_screwing_rows(piece_id, station_name, current_time)
        # elif type_station == 2:  # Pressfit
        # filas_datos = get_pressfit_rows(piece_id, station_name, current_time)
        # elif type_station == 3:  # Inspection
        # filas_datos = get_inspection_rows(piece_id, station_name, current_time)
        # elif type_station == 4:  # Completa
        # filas_datos = get_complete_rows(piece_id, station_name, current_time)

        # Agregar filas de datos (cada fila ya tiene 11 columnas: A, B, y C-K)
        csv_data.extend(filas_datos)
        
        duration = conexion.duration_json(station[0], piece_id)
        if duration is None:
            raise ValueError(f"No hay duración para la estación {station[0]} y pieza ID {piece_id}.")

        taskresult = duration[0] # tabla duration
        csv_data.append(["Taskduration", ""] + [""] * len(fields) + [duration[2]])

        # Generar nombre del archivo (igual que antes)
        name = piece_number
        name2 = name.replace("-", "_").replace(":", "_")
        name_file = str(timer2[0:19]).replace("-", "_").replace(":", "_").replace(" ", "_")
        name_file = f"{name2}_{name_file}_{taskresult}_{station_name}"
        
        # Guardar archivo CSV (función original)
        # result_csv = save_csv_file(csv_data, name_file)
        
        # Guardar archivo TXT con formato de tabla (nueva función)
        result_txt = save_txt_table_file(csv_data, name_file)
        
        if result_txt == "PASSED":
            return "PASSED"
        else:
            return result_txt
        
    except Exception as e:
        print(f"[ERROR] csv_file(): {e}")
        return f"FAILED: {str(e)}"

def format_as_table(data):
    """Dibuja una tabla con columnas alineadas según su contenido."""
    if not data:
        return ""

    total_columnas = max(len(fila) for fila in data)
    if total_columnas == 0:
        return ""

    filas = []

    # Convertir los valores a texto y completar todas las filas.
    for fila in data:
        nueva_fila = []

        for columna in range(total_columnas):
            valor = fila[columna] if columna < len(fila) else ""
            texto = "" if valor is None else str(valor)

            texto = (
                texto.replace("\r", " ")
                .replace("\n", " ")
                .replace("\t", " ")
            )

            nueva_fila.append(texto)

        filas.append(nueva_fila)

    # Cada columna tendrá el ancho de su contenido más largo.
    anchos = []
    for columna in range(total_columnas):
        ancho = max(len(fila[columna]) for fila in filas)
        anchos.append(ancho)

    # Usar exactamente los mismos anchos en bordes y filas.
    separador = "+"
    for ancho in anchos:
        separador += "-" * (ancho + 2) + "+"

    lineas = [separador]

    for fila in filas:
        linea = "|"

        for columna, texto in enumerate(fila):
            linea += " " + texto.ljust(anchos[columna]) + " |"

        lineas.append(linea)
        lineas.append(separador)

    return "\n".join(lineas)

def save_txt_table_file(csv_data, filename):
    """Guarda los datos en archivo TXT con formato de tabla (archivo independiente)"""
    try:
        today = datetime.now(pytz.timezone("America/Mexico_City"))
        today_year = str(today.year)
        today_month = today.strftime("%m")
        today_day = today.strftime("%d")
        
        # Rutas específicas para archivos TXT
        txt_data_bk = f"C:/AMC/TXT_TABLA/{today_year}/{today_month}/{today_day}/"
        address_name = conexion.get_address()
        if not address_name or not address_name.strip():
            raise ValueError("Selecciona y guarda una carpeta en Configuración.")
        txt_data = os.path.join(
            address_name, "Traceability", today_year, today_month, today_day,
        )
        
        os.makedirs(txt_data, exist_ok=True)
        
        # Generar formato de tabla
        table_text = format_as_table(csv_data)
        
        # Guardar archivo TXT en documentos del usuario
        filepath_txt = os.path.join(txt_data, f"{filename}.txt")
        with open(filepath_txt, 'w', encoding='utf-8') as txtfile:
            txtfile.write(table_text)
        
        # Guardar archivo TXT en backup
        try:
            os.makedirs(txt_data_bk, exist_ok=True)
            filepath_txt_bk = os.path.join(txt_data_bk, f"{filename}.txt")
            with open(filepath_txt_bk, 'w', encoding='utf-8') as txtfile:
                txtfile.write(table_text)
        except Exception as e:
            print(f"[ERROR] Respaldo TXT: {e}")

        print(f"[INFO] Archivo TXT con formato tabla generado: {filename}.txt")
        print(f"      Ubicación: {txt_data}")
        return "PASSED"
        
    except Exception as e:
        print(f"[ERROR] save_txt_table_file(): {e}")
        return f"FAILED: {str(e)}"

def save_csv_file(csv_data, filename):
    """Guarda los datos en archivo CSV (función original sin modificar)"""
    try:
        usuario = getpass.getuser()

        today = datetime.now()
        today_year = str(today.year)
        today_month = today.strftime("%m")
        today_day = today.strftime("%d")
        
        file_data_bk = f"C:/AMC/CSV/{today_year}/{today_month}/{today_day}/"
        file_data = f"C:/Users/{usuario}/Documents/Traceability/{today_year}/{today_month}/{today_day}/"
        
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
        print(f"[ERROR] save_csv_file(): {e}")
        return f"FAILED: {str(e)}"

def get_complete_rows(piece_id, station_name, current_time, fields=None):
    """Arma filas con los campos seleccionados, en el orden configurado."""
    filas = []
    if fields is None:
        fields = conexion.get_data_file()
    mediciones = conexion.parameters_data(piece_id)

    for x in mediciones:
        # Campos seleccionados + measurement_id, measurement_name y test_type_id.
        if len(x) != len(fields) + 3:
            raise ValueError("Las mediciones no coinciden con los campos configurados.")
        fila = [x[-2], ""]

        for index, field in enumerate(fields):
            if field == "value":
                fila.append(x[index])

            if field == "low_limit":
                fila.append(x[index])

            if field == "high_limit":
                fila.append(x[index])

            if field == "data_type":
                fila.append(x[index])

            if field == "unit":
                fila.append(x[index])

            if field == "result":
                fila.append(x[index])

            if field == "compoperator":
                fila.append(x[index])

            if field == "test_time":
                fila.append(x[index])

            if field == "metadata":
                fila.append(x[index])

            if field == "description":
                fila.append(x[index])

            if field == "defect_code":
                fila.append(x[index])

        # La duración general se agrega en la fila Taskduration de csv_file.
        fila.append("")
        filas.append(fila)

    componente = conexion.component_data(piece_id)
    for x in componente:
        fila = [
            "Component",
            "",
            "Numeric",
            "",
            "",  # lowerlimit
            "",  # upperlimit
            x[0] if len(x) > 0 else "",   # nombre del componente como value
            "Installed component",
            "",  # result
            current_time,
            ""
        ]
        filas.append(fila)

    return filas

# Funciones conservadas como referencia; csv_file usa get_complete_rows.
# ==================== TUS FUNCIONES ORIGINALES (sin modificar) ====================
def get_screwing_rows(piece_id, station_name, current_time):
    """Devuelve lista de filas (11 columnas) para pruebas de screwing"""
    screwing = conexion.screwing_data(piece_id)
    filas = []
    
    indice = 0
    indice2 = 0
    indice3 = 0
    indice4 = 0
    
    for x in screwing:
        if x[0] == 1:
            indice += 1
        if x[0] == 2:
            indice2 += 1
            indice = indice2
        if x[0] == 3:
            indice3 += 1
            indice = indice3
        if x[0] == 4:
            indice4 += 1
            indice = indice4
        
        fila = [
            "Screwing",
            "",
            "Numeric",
            "",
            str(x[2]) if len(x) > 2 else "",
            str(x[3]) if len(x) > 3 else "",
            str(x[1]) if len(x) > 1 else "",
            f"Step {indice} - {x[10] if len(x) > 10 else ''}",
            x[6] if len(x) > 6 else "",
            current_time,
            x[5] if len(x) > 5 else ""
        ]
        filas.append(fila)
    
    return filas

def get_pressfit_rows(piece_id, station_name, current_time):
    """Devuelve lista de filas para pruebas de pressfit"""
    pressfit = conexion.pressfit_data(piece_id)
    filas = []
    
    indice = 0
    indice2 = 0
    indice3 = 0
    
    for x in pressfit:
        if x[0] == 1:
            indice += 1
        if x[0] == 2:
            indice2 += 1
            indice = indice2
        if x[0] == 3:
            indice3 += 1
            indice = indice3
        
        fila = [
            "Pressfit",
            "",
            "Numeric",
            "",
            str(x[2]) if len(x) > 2 else "",
            str(x[3]) if len(x) > 3 else "",
            str(x[1]) if len(x) > 1 else "",
            f"Step {indice} - {x[10] if len(x) > 10 else ''}",
            x[6] if len(x) > 6 else "",
            current_time,
            x[5] if len(x) > 5 else ""
        ]
        filas.append(fila)
    
    return filas

def get_inspection_rows(piece_id, station_name, current_time):
    """Devuelve lista de filas para pruebas de inspection"""
    inspections = conexion.inspection_data(piece_id)
    filas = []
    
    indice = 0
    indice2 = 0
    indice3 = 0
    indice4 = 0
    indice5 = 0
    indice6 = 0
    
    for x in inspections:
        if x[0] == 1:
            indice += 1
        if x[0] == 2:
            indice2 += 1
            indice = indice2
        if x[0] == 3:
            indice3 += 1
            indice = indice3
        if x[0] == 4:
            indice4 += 1
            indice = indice4
        if x[0] == 5:
            indice5 += 1
            indice = indice5
        if x[0] == 6:
            indice6 += 1
            indice = indice6
        
        fila = [
            "Inspection",
            "",
            "Numeric",
            "",
            str(x[2]) if len(x) > 2 else "",
            str(x[3]) if len(x) > 3 else "",
            str(x[1]) if len(x) > 1 else "",
            f"Step {indice} - {x[10] if len(x) > 10 else ''}",
            x[6] if len(x) > 6 else "",
            current_time,
            x[5] if len(x) > 5 else ""
        ]
        filas.append(fila)
    
    return filas

def get_complete_rows_original(piece_id, station_name, current_time):
    """Devuelve lista de filas para estación completa (todos los tipos de prueba)"""
    filas = []
    resultado = ""
    
    # taskresult = duration[0] # tabla duration
    
    # Screwing tests (data3)
    screwing = conexion.screwing_data(piece_id)
    for x in screwing:
        if x[6] == "1":
            resultado = "Passed"
        else:
            resultado = "Failed"
        
        fila = [
            x[11],
            "",
            str(x[4]),
            str(x[7]),
            str(x[2]),
            str(x[3]),
            str(x[1]),
            resultado,
            str(x[8]),
            str(x[5]),
            "" 
        ]
        filas.append(fila)
    
    # Pressfit tests (data3)
    pressfit = conexion.pressfit_data(piece_id)
    for x in pressfit:
        if x[6] == "1":
            resultado = "Passed"
        else:
            resultado = "Failed"
        fila = [
            x[11],
            "",
            str(x[4]),
            str(x[7]),
            str(x[2]),
            str(x[3]),
            str(x[1]),
            resultado,
            str(x[8]),
            str(x[5]),
            ""
        ]
        filas.append(fila)
    
    # Electrical tests 
    electrical = conexion.electrical_data(piece_id)
    for x in electrical:
        if x[6] == "1":
            resultado = "Passed"
        else:
            resultado = "Failed"
        fila = [
            x[11],
            "",
            str(x[4]),
            str(x[7]),
            str(x[2]),
            str(x[3]),
            str(x[1]),
            resultado,
            str(x[8]),
            str(x[5]),
            ""
        ]
        filas.append(fila)

    # Inspection tests (data3)
    inspections = conexion.inspection_data(piece_id)
    for x in inspections:
        if x[6] == "1":
            resultado = "Passed"
        else:
            resultado = "Failed"
        
        low_limit = str(x[2])
        hig_limit = str(x[3])
        
        if low_limit == '0.0':
            low_limit = ""
        
        if hig_limit == '0.0':
            hig_limit = ""
        
        fila = [
            x[11],
            "",
            str(x[4]),
            str(x[7]),
            low_limit,
            hig_limit,
            str(x[1]),
            resultado,
            str(x[8]),
            str(x[5]),
            ""
        ]
        filas.append(fila)
    
    # Continuity tests (data3)
    continuity = conexion.continuity_data(piece_id)
    for x in continuity:
        tiempo = x[9].astimezone()
        last_digit = str(tiempo).split('-')
        timer = rfc3339.rfc3339(tiempo, utc=True, use_system_timezone=False) + " " + last_digit[3]
        
        if x[6] == "1":
            resultado = "Passed"
        else:
            resultado = "Failed"
        fila = [
            str(x[0]),
            "",
            "Numeric",
            str(x[2]),
            str(x[3]),
            str(x[4]),
            str(x[7]),
            resultado,
            timer,
            str(x[5]),
            ""
        ]
        filas.append(fila)
    
    # Leak tests (data3)
    leak = conexion.leaktest_data(piece_id)
    for x in leak:
        tiempo = x[11].astimezone()
        last_digit = str(tiempo).split('-')
        timer = rfc3339.rfc3339(tiempo, utc=True, use_system_timezone=False) + " " + last_digit[3]
        
        if x[3] == "1":
            resultado = "Passed"
        else:
            resultado = "Failed"
        
        fila = [
            str(x[9]),
            "",
            str(x[1]),
            str(x[8]),
            str(x[6]),
            str(x[7]),
            str(x[2]),
            resultado,
            timer,
            str(x[4]),
            ""
        ]
        filas.append(fila)
    
    # Welding tests (data3)
    welding = conexion.welding_data(piece_id)
    for x in welding:
        tiempo = x[9].astimezone()
        last_digit = str(tiempo).split('-')
        timer = rfc3339.rfc3339(tiempo, utc=True, use_system_timezone=False) + " " + last_digit[3]
        
        if x[5] == "1":
            resultado = "Passed"
        else:
            resultado = "Failed"
        
        fila = [
            str(x[0]),
            "",
            "Numeric",
            str(x[8]),
            "-",
            "-",
            str(x[3]),
            # str(x[4]),
            resultado,
            timer,
            str(x[6]),
            ""
        ]
        filas.append(fila)
    
    # Temperature tests (data3)
    temperature = conexion.temperature_data(piece_id)
    for x in temperature:
        fila = [
            "Temperature",
            "",
            "Numeric",
            "",
            "",
            "",
            f"Initial: {x[3]}, Final: {x[4]}" if len(x) > 4 else str(x[3]),
            f"Start: {x[1]}, End: {x[2]}",
            "",
            current_time,
            x[5] if len(x) > 5 else ""
        ]
        filas.append(fila)
    
    # Component tests
    componente = conexion.component_data(piece_id)
    for x in componente:
        fila = [
            "Component",
            "",
            "Numeric",
            "",
            "",
            "",
            x[0] if len(x) > 0 else "",
            "Componente instalado",
            "",
            current_time,
            ""
        ]
        filas.append(fila)
    
    station = conexion.stations()
    duracion = conexion.duration_json(station[0], piece_id)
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

# Función para pruebas
# if __name__ == "__main__":
#     result = csv_file("P1517040-01-G:REV01:SANN26097000003")
#     print(f"Resultado: {result}")