__author__ = "Edgar Bonilla Rivas"
__copyright__ = "Copyright (C) 2025 Author Name"
__license__ = "AUTOMATYCO"
__version__ = "v2.0.0"

import os
import xml.etree.ElementTree as ET
from xml.dom import minidom
from datetime import datetime
import conexion
import get_name_PC
from datetime import datetime, timezone 
import rfc3339
import getpass
import pytz

def xml_file(name_piece):
    """Genera archivo XML estructurado por tipos de test"""
    try:
        # Obtener timestamp (mismo formato que json_file)
        mexico_tz = pytz.timezone("America/Mexico_City")
        tasktimestamp = datetime.now(mexico_tz)
        timer = rfc3339.rfc3339(tasktimestamp, utc=False)

        # Obtener datos básicos (mismo que json_file)
        station = conexion.stations()
        type_station = station[4]
        station_name = station[2]
        
        name = conexion.pieces(name_piece)
        piece_id = name[0]
        piece_number = name[1]
        
        duration = conexion.duration_json_horno(station[0], piece_id)
        
        # Extraer partnumber y sitecode (mismo que json_file)
        #divisor = piece_number.index(":")
        partnumber = name_piece
        sitecode = ""
        
        # Crear elemento raíz
        root = ET.Element("TraceabilityData")
        
        # Información general (Header)
        header = ET.SubElement(root, "Header")
        
        ET.SubElement(header, "FlowStepName").text = ""
        ET.SubElement(header, "FlowName").text = ""
        ET.SubElement(header, "ActorName").text = get_name_PC.getName()
        ET.SubElement(header, "ActorVersion").text = "1.1-130-g12b05f3"
        ET.SubElement(header, "ActorLocation").text = ""
        
        ET.SubElement(header, "Station").text = str(station_name)
        ET.SubElement(header, "PieceID").text = str(piece_id)
        ET.SubElement(header, "PieceNumber").text = str(piece_number)
        ET.SubElement(header, "PartNumber").text = str(partnumber)
        ET.SubElement(header, "Schema").text = ""
        ET.SubElement(header, "SiteCode").text = str(sitecode)
        
        ET.SubElement(header, "TaskDuration").text = str(duration[5])
        ET.SubElement(header, "TaskName").text = str(station_name)
        ET.SubElement(header, "TaskResult").text = str(duration[0])
        ET.SubElement(header, "TaskTimestamp").text = str(timer)
        ET.SubElement(header, "ThingName").text = str(piece_number)
        
        # Sección de Tests
                # Datos opcionales de la configuración general.
        datos_config = conexion.configurador()

        if not isinstance(datos_config, (tuple, list)) or len(datos_config) != 7:
            raise ValueError(
                "No se pudo leer la configuración general para generar el XML."
            )

        campos_configurador = (
            ("Program_Name_Version", datos_config[6]),
            ("Machine_ID", datos_config[0]),
            ("Process_name", datos_config[1]),
            ("Operator", datos_config[2]),
            ("Station_ID", datos_config[3]),
            ("Product", datos_config[4]),
            ("Shop_order", datos_config[5]),
        )

        for campo, valor in campos_configurador:
            if valor is not None and str(valor).strip():
                ET.SubElement(header, campo).text = safe_str(valor)

        # Sección de Tests
        tests_element = ET.SubElement(root, "Tests")
        add_complete_xml(tests_element, piece_id, station_name)

        # Generar nombre del archivo (mismo formato que json_file)
        name2 = str(piece_number).replace("-", "_").replace(":", "_")
        name_file = str(timer[0:19]).replace("-", "_").replace(":", "_").replace(" ", "_")
        name_file = f"{name2}_{name_file}_{duration[0]}_{station_name}"
        
        # Guardar archivo XML
        result = save_xml_file(root, name_file)
        return result
        
    except Exception as e:
        print(f"[ERROR] xml_file(): {e}")
        return f"FAILED: {str(e)}"

def add_complete_xml(parent, piece_id, station_name):
    """Añade todos los tipos de tests al XML para estación completa"""

    duration_element = ET.SubElement(parent, "OVEN_TEST")

    indice = 1
    station = conexion.stations()
    duracion = conexion.duration_json_horno(station[0], piece_id)
    # taskduration = duracion[2]
    
    taskresult = duracion[0] # tabla duration
    temp_inicial = duracion[1]
    temp_final = duracion[2]
    start_time = duracion[3]
    tasktimestamp = duracion[4]
    taskduration = duracion[5]
    code_error = duracion[7]
    lowerlimit = duracion[8]
    upperlimit = duracion[9]
    total_time = duracion[10]
    error = ""

    if code_error != "0":
        error = code_error
    else:
        error = ""

    test = ET.SubElement(duration_element, "Test")
    ET.SubElement(test, "Number").text = str(indice)
    ET.SubElement(test, "Name").text = f"{station_name} Test"
    ET.SubElement(test, "Curing").text = f"{safe_str(taskduration)}"
    ET.SubElement(test, "Initial_temperature").text = f"{safe_str(temp_inicial)}"
    ET.SubElement(test, "Final_temperature").text = f"{safe_str(temp_final)}"
    ET.SubElement(test, "Start_time").text = f"{safe_str(start_time)}"
    ET.SubElement(test, "Final_time").text = f"{safe_str(tasktimestamp)}"
    ET.SubElement(test, "Task_result").text = f"{safe_str(taskresult)}"
    ET.SubElement(test, "Lower_limit").text = f"{safe_str(lowerlimit)}"
    ET.SubElement(test, "Upper_limit").text = f"{safe_str(upperlimit)}"
    ET.SubElement(test, "Total_time").text = f"{safe_str(total_time)}"
    ET.SubElement(test, "Code_error").text = f"{safe_str(error)}"
    

def safe_str(value):
    """Convierte cualquier valor a string de forma segura, manejando None"""
    if value is None:
        return ""
    return str(value)

def save_xml_file(root, filename):
    """Guarda los datos en archivo XML con misma estructura de directorios que JSON"""
    try:
        usuario = getpass.getuser()
        today = datetime.now()
        today_year = str(today.year)
        today_month = today.strftime("%m")
        today_day = today.strftime("%d")
        
        # Directorios de salida (misma estructura que generate_json_pressfit.pressfitJson3)
        file_data_bk = f"C:/AMC/XML/{today_year}/{today_month}/{today_day}/"
        address_name = conexion.get_address()
        

        file_data = os.path.join(address_name,"Traceability",today_year,today_month,today_day,
        )
        
        # Crear directorios si no existen
        os.makedirs(file_data_bk, exist_ok=True)
        os.makedirs(file_data, exist_ok=True)
        
        # Formatear XML
        xml_str = ET.tostring(root, encoding='utf-8')
        xml_pretty = minidom.parseString(xml_str).toprettyxml(indent="  ")
        
        # Rutas completas de archivos
        filepath_bk = os.path.join(file_data_bk, f"{filename}.xml")
        filepath = os.path.join(file_data, f"{filename}.xml")
        
        # Guardar en backup
        with open(filepath_bk, 'w', encoding='utf-8') as xmlfile:
            xmlfile.write(xml_pretty)
        
        # Guardar en directorio principal
        with open(filepath, 'w', encoding='utf-8') as xmlfile:
            xmlfile.write(xml_pretty)
        
        print(f"[INFO] Archivo XML generado: {filename}.xml")
        return "PASSED"
        
    except Exception as e:
        print(f"[ERROR] save_xml_file(): {e}")
        return f"FAILED: {str(e)}"

# Función para pruebas
# if __name__ == "__main__":
#     result = xml_file("P1517040-01-G:REV01:SANN26097000003")
#     print(f"Resultado: {result}")