import csv
import os
from datetime import datetime
import pytz
import rfc3339
import conexion

def csv_file(parte):
    """Genera el CSV con los campos seleccionados en la configuración."""
    #print(parte)
    try:
    # Obtener timestamp con formato RFC3339 + offset (ej. "2026-03-07T17:49:43Z 06:00")
        #print(parte)
        mexico_tz = pytz.timezone("America/Mexico_City")
        tasktimestamp = datetime.now(mexico_tz)
        timer2 = rfc3339.rfc3339(tasktimestamp, utc=False)

        # Obtener datos básicos
        station = conexion.stations()
        #type_station = station[4]
        station_name = station[2]

        name = conexion.pieces(parte)
        piece_id = name[0]
        piece_number = name[1]

        # Fecha/hora para testtime (mismo timer para todas las pruebas)
        current_time = timer2

        duration = conexion.duration_json(station[0], piece_id)

        taskresult = duration[0]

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

        ENCABEZADOS = [
            nombres_encabezados[field] for field in fields
        ]
        ENCABEZADOS.append("duration")

        #FILAS 1-6: ESTRUCTURA DEL EJEMPLO
        csv_data = []
        csv_data.append(["Ver.", "1.0.0"])
        csv_data.append([station_name, piece_number])
        csv_data.append([])
        csv_data.append([])
        csv_data.append([])
        csv_data.append(["ReadISN", "0", piece_number])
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
            ("workorder", datos_config[5]),
        )

        for campo, valor in campos_configurador:
            if valor is not None and str(valor).strip():
                csv_data.append([campo, valor])

        # FILA 7: ENCABEZADOS (comenzando en columna C)
        csv_data.append(["", ""] + ENCABEZADOS)

        filas_datos = get_complete_rows(
            piece_id, station_name, current_time, fields
        )
        #print(filas_datos)
        csv_data.extend(filas_datos)

        # Duración general en la última columna.
        csv_data.append(
            ["Taskduration", ""]
            + [""] * len(fields)
            + [duration[2]]
        )

        name2 = piece_number.replace("-", "_").replace(":", "_")
        name_file = (
            str(timer2[0:19])
            .replace("-", "_")
            .replace(":", "_")
            .replace(" ", "_")
        )
        name_file = f"{name2}_{name_file}_{taskresult}_{station_name}"

        result = save_csv_file(csv_data, name_file)
        return result

    except Exception as e:
        #print(f"[ERROR] csv_file(): {e}")
        return f"FAILED: {e}"

def get_complete_rows(piece_id, station_name, current_time, fields=None):
    """Arma las filas con los campos seleccionados y en su mismo orden."""
    filas = []

    if fields is None:
        fields = conexion.get_data_file()

    mediciones = conexion.parameters_data(piece_id)

    for x in mediciones:
      
        if len(x) != len(fields) + 3:
            raise ValueError(
                "Las mediciones no coinciden con los campos configurados."
            )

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

        # Columna duration: solo se llena en la fila Taskduration.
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

def save_csv_file(csv_data, filename):
    """Guarda el CSV en la ruta configurada y en la carpeta de respaldo."""
    try:
        mexico_tz = pytz.timezone("America/Mexico_City")
        today = datetime.now(mexico_tz)
        today_year = str(today.year)
        today_month = today.strftime("%m")
        today_day = today.strftime("%d")

        address_name = conexion.get_address()
        if not address_name or not address_name.strip():
            raise ValueError(
                "Selecciona y guarda una carpeta en Configuración."
            )

        file_data_bk = (
            f"C:/AMC/CSV/{today_year}/{today_month}/{today_day}/"
        )
        file_data = os.path.join(
            address_name,
            "Traceability",
            today_year,
            today_month,
            today_day,
        )

        # El guardado principal determina si la exportación fue exitosa.
        os.makedirs(file_data, exist_ok=True)
        filepath = os.path.join(file_data, f"{filename}.csv")

        with open(
            filepath, "w", newline="", encoding="utf-8-sig"
        ) as csvfile:
            writer = csv.writer(csvfile)
            writer.writerows(csv_data)

        # Un error en el respaldo no impide el guardado principal.
        try:
            os.makedirs(file_data_bk, exist_ok=True)
            filepath_bk = os.path.join(file_data_bk, f"{filename}.csv")

            with open(
                filepath_bk, "w", newline="", encoding="utf-8-sig"
            ) as csvfile:
                writer = csv.writer(csvfile)
                writer.writerows(csv_data)

        except Exception as e:
            print(f"[ERROR] Respaldo CSV: {e}")

        print(f"CSV guardado en: {os.path.abspath(filepath)}")
        return "PASSED"

    except Exception as e:
        print(f"[ERROR] save_csv_file(): {e}")
        return f"FAILED: {e}"
    
# if __name__ == "__main__":
#     result = csv_file("312654")
#     print(f"Resultado: {result}")