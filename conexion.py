__author__ = "Edgar Bonilla Rivas"
__copyright__ = "Copyright (C) 2025 Author Name"
__license__ = "AUTOMATYCO"
__version__ = "v2.0.0"

# Module Imports
import mariadb
import sys
from tkinter import  messagebox 
#import history_xlsx
import evaluation
from datetime import datetime, timezone 
import rfc3339

class DatabaseManager:
    """Gestor de conexión a BD con reconexión automática"""
    
    def __init__(self):
        self.connection = None
        self.config = {
            "user": "root",
            "password": "u8ch9Xn4Ol8woLw3E2A6",
            "host": "127.0.0.1",
            "port": 3310,
            "database": "data_tracking",
            "connect_timeout": 10,
            "pool_name": "my_pool",
            "pool_size": 3
        }
        self._connect()
    
    def _connect(self):
        """Establece conexión inicial"""
        try:
            if self.connection:
                try:
                    self.connection.close()
                except:
                    pass
            
            self.connection = mariadb.connect(**self.config)
            # Configurar auto-reconnect y timeouts más largos
            cursor = self.connection.cursor()
            cursor.execute("SET SESSION wait_timeout = 28800")  # 8 horas
            cursor.execute("SET SESSION interactive_timeout = 28800")
            cursor.execute("SET SESSION net_read_timeout = 300")
            cursor.execute("SET SESSION net_write_timeout = 300")
            cursor.close()
            
            
        except mariadb.Error as e:
            #print(f"❌ Error conectando a BD: {e}")
            messagebox.showerror(
                title="Error de Conexión", 
                message="No se pudo conectar. Verifica que MariaDB esté ejecutándose."
            )
            sys.exit(1)
    
    def _ensure_connection(self):
        """Verifica y reconecta si es necesario"""
        try:
            # Probar si la conexión está viva
            if self.connection is None:
                self._connect()
                return
            
            self.connection.ping()
            
        except (mariadb.Error, AttributeError) as e:
            try:
                self._connect()
            except Exception as reconnect_error:
                raise
    
    def get_cursor(self):
        """Obtiene un cursor válido (con reconexión automática)"""
        self._ensure_connection()
        return self.connection.cursor()
    
    def commit(self):
        """Commit con verificación de conexión"""
        self._ensure_connection()
        self.connection.commit()
    
    def close(self):
        """Cierra la conexión"""
        if self.connection:
            try:
                self.connection.close()
            except:
                pass

# Instancia global del gestor
db_manager = DatabaseManager()

def get_connection():
    """Obtiene la conexión actual (con reconexión automática)"""
    db_manager._ensure_connection()
    return db_manager.connection

# Mantener compatibilidad con código existente
conn = db_manager.connection

def server_connection():
    try:
        with conn.cursor() as cursor:
            cursor.execute("SELECT server_port, server_ip_address FROM server")
            servers = cursor.fetchall()
        return servers
    except Exception as e:
        # print(f"[ERROR] server_connection(): {e}")
        return []

def new_model(model):
    project = []
    models = []

    with conn.cursor() as cur:
        cur.execute("SELECT project_id, pro_key, pro_name FROM project WHERE status_id = 1")
        project = cur.fetchall()
    
    if not project:
        raise ValueError("No active project found")

    with conn.cursor() as cur:
        cur.execute("UPDATE model SET status_id = %s WHERE status_id = %s", (2, 1))
        conn.commit()

        cur.execute("INSERT INTO model (name, project_id, status_id) VALUES (%s, %s, %s)", (model, project[0][0], 1))
        conn.commit()

        cur.execute("SELECT model_id, name, project_id FROM model WHERE status_id = 1 AND project_id = %s", (project[0][0],))
        models = cur.fetchall()

    if not models:
        raise ValueError("No models found after insertion")
    return models[0]  

def model():
    try:
        cursor_proj = conn.cursor()
        cursor_proj.execute("SELECT project_id, pro_key, pro_name FROM project WHERE status_id = 1")
        project = cursor_proj.fetchone()
        cursor_proj.close()

        if not project:
            # print("No hay proyecto activo.")
            return None, None, None
        
        project_id = project[0]
        cursor_model = conn.cursor()
        cursor_model.execute(
            "SELECT model_id, name, project_id FROM model WHERE status_id = 1 AND project_id = ?",
            (project_id,)
        )
        model = cursor_model.fetchone()
        cursor_model.close()

        if not model:
            new_model("Model-T1")  
            cursor_model2 = conn.cursor()
            cursor_model2.execute(
                "SELECT model_id, name, project_id FROM model WHERE status_id = 1 AND project_id = ?",
                (project_id,)
            )
            model = cursor_model2.fetchone()
            cursor_model2.close()

        if not model:
            # print("No se pudo obtener o crear un modelo.")
            return project, None, None

        cursor_station = conn.cursor()
        cursor_station.execute("SELECT station_name FROM station WHERE status_id = 1")
        station = cursor_station.fetchone()
        cursor_station.close()

        if not station:
            # print("No hay estaciones activas.")
            return project, model, None

        return project, model, station

    except mariadb.Error as e:
        return None, None, None

################################################# funciones para guardar la ruta #######################################
def get_address():
    conn = get_connection()

    try:
        with conn.cursor() as cursor:
            cursor.execute(
                "SELECT address_name FROM address "
                "ORDER BY address_id LIMIT 2"
            )
            rows = cursor.fetchall()

        if len(rows) > 1:
            raise ValueError(
                "La configuración de la ruta no es válida. "
                "Contacta a soporte."
            )
        return rows[0][0] if rows else None

    finally:
        conn.close()

def save_address(address_name):
    address_name = address_name.strip()

    if not address_name:
        raise ValueError("La ruta no puede estar vacía.")

    conn = get_connection()

    try:
        with conn.cursor() as cursor:
            cursor.execute(
                "SELECT address_id FROM address "
                "ORDER BY address_id"
            )
            rows = cursor.fetchall()

            if len(rows) > 1:
                raise ValueError(
                    "La configuración de la ruta no es válida. "
                    "Contacta a soporte."
                )

            if rows:
                cursor.execute(
                    "UPDATE address SET address_name = ? "
                    "WHERE address_id = ?",
                    (address_name, rows[0][0]),
                )
            else:
                cursor.execute(
                    "INSERT INTO address (address_name) VALUES (?)",
                    (address_name,),
                )

        conn.commit()

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()
############################################# EXPORTACIÓN DE ARCHIVOS ############################                

def get_export_files():
    """Consulta los formatos registrados sin modificar sus estados."""
    try:
        with conn.cursor() as cursor:
            cursor.execute(
                "SELECT export_file_id, `key`, name, status_id "
                "FROM export_file ORDER BY export_file_id"
            )
            return cursor.fetchall()

    except Exception as e:
        #print(f"[ERROR] get_export_files(): {e}")
        raise

def save_export_files(selected_ids):
    selected_ids = set(selected_ids)

    try:
        with conn.cursor() as cursor:
            cursor.execute(
                "SELECT export_file_id, `key`, name "
                "FROM export_file ORDER BY export_file_id"
            )
            rows = cursor.fetchall()

            if not rows:
                raise ValueError(
                    "No hay tipos de archivo registrados."
                )

            available_ids = {row[0] for row in rows}

            if selected_ids - available_ids:
                raise ValueError(
                    "La lista de formatos cambió. "
                    "Pulsa Recargar y selecciona nuevamente."
                )

            if not selected_ids:
                json_ids = [
                    file_id
                    for file_id, file_key, name in rows
                    if str(file_key or "").strip().upper() == "JSON_EXPORT"
                    or str(name or "").strip().upper() == "JSON"
                ]

                if len(json_ids) != 1:
                    raise ValueError(
                        "Debe existir un único formato JSON en export_file "
                        "para usarlo cuando no hay opciones seleccionadas."
                    )

                selected_ids = {json_ids[0]}

            cursor.executemany(
                "UPDATE export_file SET status_id = ? "
                "WHERE export_file_id = ?",
                [
                    (1 if file_id in selected_ids else 2, file_id)
                    for file_id, file_key, name in rows
                ],
            )

        conn.commit()

    except Exception:
        conn.rollback()
        raise

############## EXPORTACION DE DATOS ###################
DATA_FILE_COLUMNS = (
    "value", "low_limit", "high_limit", "data_type", "unit", "result",
    "compoperator", "test_time", "metadata", "description", "defect_code",
)

def get_data_file():
    try:
        with conn.cursor() as cursor:
            cursor.execute(
                "SELECT data FROM data_file "
                "ORDER BY data_file_id LIMIT 1"
            )
            row = cursor.fetchone()

        fields = (
            [field.strip() for field in row[0].split(",") if field.strip()]
            if row and row[0] else []
        )

        fields = fields or list(DATA_FILE_COLUMNS)

        if any(field not in DATA_FILE_COLUMNS for field in fields):
            raise ValueError(
                "La configuración contiene campos no permitidos."
            )

        return fields

    except Exception as e:
        # print(f"[ERROR] get_data_file(): {e}")
        raise

def save_data_file(selected_fields):
    fields = (
        list(selected_fields)
        if selected_fields else list(DATA_FILE_COLUMNS)
    )

    if any(field not in DATA_FILE_COLUMNS for field in fields):
        raise ValueError("La selección contiene campos no permitidos.")

    data = ",".join(fields)

    try:
        with conn.cursor() as cursor:
            cursor.execute(
                "SELECT data_file_id FROM data_file "
                "ORDER BY data_file_id LIMIT 1 FOR UPDATE"
            )
            row = cursor.fetchone()

            if row:
                cursor.execute(
                    "UPDATE data_file SET data = %s "
                    "WHERE data_file_id = %s",
                    (data, row[0]),
                )
            else:
                cursor.execute(
                    "INSERT INTO data_file (data) VALUES (%s)",
                    (data,),
                )

        conn.commit()
        return fields

    except Exception:
        conn.rollback()
        raise

def parameters_data(part_id):
    """Consulta los campos elegidos; as_dict=True permite usarlos por nombre."""
    try:
        print(part_id)
        fields = get_data_file()
        columns = ", ".join(
            f"p.`{field}`" for field in fields
        )

        with conn.cursor() as cursor:
            query = f"""
                SELECT {columns},
                    p.measurement_id,
                    m.name AS measurement_name,
                    tt.test_type_id
                FROM parameters AS p
                INNER JOIN data_tracking.measurement AS m
                    ON m.measurement_id = p.measurement_id
                INNER JOIN data_tracking.test_type AS tt
                    ON tt.test_type_id = m.test_type_id
                WHERE p.part_id = ?
                ORDER BY m.test_type_id ASC
            """

            # print("Consulta SQL:", query)
            # print("ID de pieza:", part_id)

            cursor.execute(query, (part_id,))
            rows = cursor.fetchall()
            return rows

    except Exception as e:
        print(f"[ERROR] parameters_data(): {e}")
        return []

############################ TIPOS DE PRUEBA ############################
def get_test_types():
    """Consulta las pruebas de la estación."""
    try:
        with conn.cursor() as cursor:
            cursor.execute(
                "SELECT test_type_id, name, status_id "
                "FROM test_type ORDER BY test_type_id"
            )
            return cursor.fetchall()
    except Exception:
        raise

def save_test_types(selected_ids):
    """Guarda las pruebas elegidas. HORNO es exclusivo; sin selección usa PRESSFIT."""
    selected_ids = set(selected_ids)

    try:
        with conn.cursor() as cursor:
            cursor.execute(
                "SELECT test_type_id, name "
                "FROM test_type ORDER BY test_type_id"
            )
            rows = cursor.fetchall()
            if not rows:
                raise ValueError("No hay tipos de prueba registrados en.")

            available_ids = {test_id for test_id, name in rows}
            if selected_ids - available_ids:
                raise ValueError(
                    "La lista de pruebas cambió. Cierra y vuelve a abrir el configurador."
                )

            if not selected_ids:
                pressfit_ids = [
                    test_id for test_id, name in rows
                    if str(name or "").strip().upper() == "PRESSFIT"
                ]
                if len(pressfit_ids) != 1:
                    raise ValueError(
                        "Debe existir una prueba PRESSFIT. "
                    )
                selected_ids = {pressfit_ids[0]}

            horno_ids = {
                test_id for test_id, name in rows
                if str(name or "").strip().upper() == "HORNO"
            }
            if selected_ids & horno_ids and len(selected_ids) > 1:
                raise ValueError("HORNO no puede combinarse con otras pruebas.")

            cursor.executemany(
                "UPDATE test_type SET status_id = ? WHERE test_type_id = ?",
                [(1 if test_id in selected_ids else 2, test_id)
                 for test_id, name in rows],
            )

        conn.commit()
        return [test_id for test_id, name in rows if test_id in selected_ids]

    except Exception:
        conn.rollback()
        raise

def add_test_type(name):
    """Inserta únicamente el nombre y el estado inactivo (siempre 2)."""
    name = name.strip().upper()
    if not name:
        raise ValueError("El nombre de la prueba no puede estar vacío.")

    try:
        with conn.cursor() as cursor:
            cursor.execute(
                "INSERT INTO test_type (name, status_id) VALUES (?, 2)",
                (name,),
            )
            test_id = cursor.lastrowid
        conn.commit()
        return test_id
    except Exception:
        conn.rollback()
        raise

######## CONFIG MEASUREMENTS        ########################################

def get_active_test_types():
    """Consulta los tipos de prueba activos para el formulario de mediciones."""
    with conn.cursor() as cursor:
        cursor.execute(
            "SELECT test_type_id, name FROM test_type "
            "WHERE status_id = 1 ORDER BY test_type_id ASC"
        )
        return cursor.fetchall()


def _ensure_measurements_available(cursor):
    """Impide modificar mediciones mientras HORNO está activo."""
    cursor.execute(
        "SELECT test_type_id FROM test_type "
        "WHERE status_id = 1 AND UPPER(TRIM(name)) = 'HORNO' LIMIT 1"
    )
    if cursor.fetchone() is not None:
        raise ValueError(
            "Las mediciones están deshabilitadas mientras HORNO está activo."
        )


def get_measurements():
    """Devuelve ID, identificador, nombre, descripción, tipo e ID del tipo."""
    with conn.cursor() as cursor:
        cursor.execute(
            "SELECT measurement.measurement_id, measurement.`key`, "
            "measurement.name, measurement.description, test_type.name, "
            "measurement.test_type_id "
            "FROM measurement "
            "LEFT JOIN test_type "
            "ON test_type.test_type_id = measurement.test_type_id "
            "ORDER BY measurement.measurement_id ASC"
        )
        return cursor.fetchall()


def save_measurements(changes, new_measurement=None, test_type_id=None):
    """Guarda celdas modificadas y una nueva medición en mayúsculas.

    changes: [(measurement_id, key, name, description), ...].
    new_measurement: (key, name, description), o None.
    test_type_id: tipo de prueba activo obligatorio para una nueva medición.
    Las ediciones de celdas conservan el tipo de prueba ya asignado.
    """
    records = []
    for measurement_id, key, name, description in changes:
        key, name = key.strip().upper(), name.strip().upper()
        description = description.strip().upper() if description else ""
        if not key or not name:
            raise ValueError("Identificador y Nombre son obligatorios.")
        records.append((measurement_id, key, name, description))

    if new_measurement is not None:
        key, name, description = new_measurement
        key, name = key.strip().upper(), name.strip().upper()
        description = description.strip().upper() if description else ""
        if not key or not name:
            raise ValueError("Identificador y Nombre son obligatorios.")
        if test_type_id is None:
            raise ValueError("Selecciona un tipo de prueba activo.")
        new_measurement = (key, name, description)

    try:
        with conn.cursor() as cursor:
            if records or new_measurement is not None:
                _ensure_measurements_available(cursor)
            if new_measurement is not None:
                cursor.execute(
                    "SELECT test_type_id FROM test_type "
                    "WHERE test_type_id = ? AND status_id = 1", (test_type_id,),
                )
                if cursor.fetchone() is None:
                    raise ValueError(
                        "El tipo de prueba seleccionado ya no está activo. "
                        "Vuelve a abrir la lista y selecciona una prueba activa."
                    )

            for measurement_id, key, name, description in records:
                cursor.execute(
                    "SELECT measurement_id FROM measurement "
                    "WHERE measurement_id = ? FOR UPDATE", (measurement_id,),
                )
                if cursor.fetchone() is None:
                    raise ValueError(
                        "Una medición fue eliminada por otro proceso. "
                        "Vuelve a abrir el configurador para actualizar la lista."
                    )
                cursor.execute(
                    "UPDATE measurement SET `key` = ?, name = ?, description = ? "
                    "WHERE measurement_id = ?",
                    (key, name, description, measurement_id),
                )

            new_id = None
            if new_measurement is not None:
                cursor.execute(
                    "INSERT INTO measurement (`key`, name, description, test_type_id) "
                    "VALUES (?, ?, ?, ?)",
                    (*new_measurement, test_type_id),
                )
                new_id = cursor.lastrowid
        conn.commit()
        return new_id
    except Exception:
        conn.rollback()
        raise


def update_measurement_test_type(measurement_id, test_type_id):
    """Cambia únicamente la asociación con un tipo de prueba activo."""
    if test_type_id is None:
        raise ValueError("Selecciona un tipo de prueba activo.")

    try:
        with conn.cursor() as cursor:
            _ensure_measurements_available(cursor)
            cursor.execute(
                "SELECT name FROM test_type "
                "WHERE test_type_id = ? AND status_id = 1 FOR UPDATE",
                (test_type_id,),
            )
            test_type = cursor.fetchone()
            if test_type is None:
                raise ValueError(
                    "El tipo de prueba seleccionado ya no está activo. "
                    "Vuelve a abrir la lista y selecciona una prueba activa."
                )

            cursor.execute(
                "SELECT measurement_id FROM measurement "
                "WHERE measurement_id = ? FOR UPDATE", (measurement_id,),
            )
            if cursor.fetchone() is None:
                raise ValueError(
                    "La medición fue eliminada por otro proceso. "
                    "Vuelve a abrir el configurador para actualizar la lista."
                )
            cursor.execute(
                "UPDATE measurement SET test_type_id = ? WHERE measurement_id = ?",
                (test_type_id, measurement_id),
            )
        conn.commit()
        return test_type[0] or f"Prueba {test_type_id}"
    except Exception:
        conn.rollback()
        raise


def delete_measurement(measurement_id):
    """Elimina únicamente la medición indicada por su ID interno."""
    try:
        with conn.cursor() as cursor:
            _ensure_measurements_available(cursor)
            cursor.execute(
                "DELETE FROM measurement WHERE measurement_id = ?", (measurement_id,),
            )
            if cursor.rowcount == 0:
                raise ValueError("La medición ya no existe en la base de datos.")
        conn.commit()
    except Exception as error:
        conn.rollback()
        if getattr(error, "errno", None) == 1451:
            raise ValueError(
                "No se puede eliminar la medición porque tiene registros asociados."
            ) from error
        raise

########## CASE START ##################
def piece_store(numPiece):
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT project_id, pro_key, pro_name FROM project WHERE status_id = 1 LIMIT 1")
        project = cursor.fetchone()
        cursor.close()

        if not project:
            return "FAILED"

        cursor = conn.cursor()
        cursor.execute("SELECT model_id, name FROM model WHERE status_id = 1 AND project_id = ?", (project[0],))
        model = cursor.fetchone()
        cursor.close()

        if not model:
            return "FAILED"

        # Desactivar piezas anteriores
        # cursor = conn.cursor()
        # cursor.execute("UPDATE part SET status_id = ? WHERE status_id = ?", (2, 1))
        # conn.commit()
        # cursor.close()

        # Insertar nueva pieza
        cursor = conn.cursor()
        cursor.execute("INSERT INTO part (part_number, model_id, status_id) VALUES (?, ?, ?)", (numPiece, model[0], 1))
        conn.commit()
        cursor.close()

        # Exportar a archivo
        # history_xlsx.history_file_xlsx([numPiece, model[1]])

        return "PASSED"

    except mariadb.Error as e:
        # print(f"[DB ERROR] {e}")
        return "FAILED"
    except Exception as e:
        # print(f"[ERROR] {e}")
        return "FAILED"

def parameters_test(elements, name_piece):
    try:
        blocks = []
        for block in elements:
            block[0] = block[0].strip()
            if not block[0]:
                return "FAILED", [], "Falta colocar la clave de medición en uno de los bloques."
            
            block[12] = block[12].strip() if block[12].strip() else ""
            blocks.append(block)

    except (TypeError, ValueError, AttributeError):
        return "FAILED", [], "Error al procesar los datos de las mediciones."
    
    try:
        with conn.cursor() as cursor:
            
            measurements = []
            errores_mediciones = 0
            for block in blocks:
                query = """ SELECT measurement_id, measurement.name, test_type.name FROM measurement 
                                INNER JOIN test_type ON test_type.test_type_id = measurement.test_type_id 
                                WHERE measurement.`key` = ?"""
            
                cursor.execute(query, (block[0], ))
                rows = cursor.fetchall()

                if len(rows) != 1:
                    errores_mediciones += 1
                else:
                    measurements.append(rows[0])

            if errores_mediciones >0:
                conn.rollback()
                return "FAILED", [], "Favor de revisar las mediciones a realizar debido a que hay mediciones sin registrar"
            
            cursor.execute(
                "SELECT station_id FROM station WHERE status_id = 1 "
                "ORDER BY station_id LIMIT 1"
            )
            station = cursor.fetchone()

            if not station:
                return "FAILED", [], "No hay una estación activa." 

            partes_activas = """SELECT part.part_id FROM part 
            WHERE part.status_id = 1 AND part.part_number = ?
            """

            cursor.execute(partes_activas, (name_piece,))
            part = cursor.fetchone()

            if not part:
                return "FAILED", [], "No se encontró la pieza activa"

            sql = '''INSERT INTO parameters
                (value, low_limit, high_limit, data_type, unit, result,
                 compoperator, test_time, metadata, description, defect_code,
                 item, measurement_id, station_id, part_id)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            '''
    
            tasktimestamp = datetime.now(timezone.utc).astimezone()
            last_digit = str(tasktimestamp).split('-')
            timer = rfc3339.rfc3339(tasktimestamp, utc=True, use_system_timezone=False) + " " + last_digit[3]

            for element, measurement in zip(blocks, measurements):
                value = element[1]
                low_limit = element[2]
                high_limit = element[3]
                data_type = element[4]
                units = element[5]
                result = element[6]
                compoperator = evaluation.evaluation(element[1:4])
                test_time = timer
                metadata = element[9]

                if element[10] == "":
                    description = f"{measurement[1]} - {measurement[2]} {element[12]}  "
                else:
                    description = element[10]
                
                defect_code = element[11]
                item = element[12]

                vals = (
                    value, low_limit, high_limit, data_type, units, result,
                    compoperator, test_time, metadata, description, defect_code,
                    item, measurement[0], station[0], part[0],
                )
                try:
                    cursor.execute(sql, vals)
                except Exception as e:
                    return "FAILED", [], e
        conn.commit()
        return "PASSED", measurements, "Ok"

    except Exception as error:
        conn.rollback()
        return "FAILED", [], "Error al procesar los datos de las mediciones."
    

##################Funciones de end process #####################################
def duration(element, name_piece):
    import rfc3339
    from datetime import datetime, timezone

    try:
        # Parsear entrada
        element = element.split(',')
        taskresult = element[1]
        taskduration = element[2]
        metadata = element[3]

        # Generar timestamp RFC3339
        task_timestamp = datetime.now(timezone.utc).astimezone()
        last_digit = str(task_timestamp).split('-')[3]
        tasktimestamp = rfc3339.rfc3339(task_timestamp, utc=True, use_system_timezone=False) + " " + last_digit

        # Obtener estación activa
        with conn.cursor() as cursor:
            cursor.execute('''SELECT station_id FROM station 
                              INNER JOIN data_tracking.type_station ON type_station.ts_id = station.ts_id
                              WHERE status_id = 1 LIMIT 1''')
            station = cursor.fetchone()
            if not station:
                print("[ERROR] No hay estación activa")
                return "FAILED"
            station_id = station[0]

        # Obtener parte activa
        with conn.cursor() as cursor:
            cursor.execute("SELECT part_id, part_number, model_id FROM part WHERE status_id = 1 AND part_number = %s ORDER BY part_id DESC", (name_piece,))
            part = cursor.fetchone()
            if not part:
                print("[ERROR] Pieza no encontrada")
                return "FAILED"
            part_id = part[0]

        # Insertar duración
        with conn.cursor() as cursor:
            sql = '''INSERT INTO duration (station_id, part_id, taskresult, tasktimestamp, taskduration, metadata)
                     VALUES (?, ?, ?, ?, ?, ?)'''
            val = (station_id, part_id, taskresult, tasktimestamp, taskduration, metadata)
            cursor.execute(sql, val)
            conn.commit()

        # Desactivar piezas anteriores
        cursor = conn.cursor()
        cursor.execute("UPDATE part SET status_id = ? WHERE status_id = ? AND part_number = ?", (2, 1, name_piece))
        conn.commit()
        cursor.close()        

        # Registrar en historial
        # num_piece = [""] * 13 + [taskresult, tasktimestamp, taskduration, metadata]
        # history_xlsx.history_file_xlsx(num_piece)

        return "PASSED"

    except Exception as e:
        print(f"[ERROR] {e}")
        return "FAILED"
    
def get_enabled_export_formats():
    """Obtiene los formatos de exportación habilitados (status_id = 1)"""
    try:
        with conn.cursor() as cursor:
            cursor.execute("""
                SELECT name 
                FROM export_file 
                WHERE status_id = 1 
                AND `key` IN ('CSV_EXPORT', 'JSON_EXPORT', 'XML_EXPORT', 'TXT_EXPORT')
                ORDER BY FIELD(name, 'CSV', 'JSON', 'XML', 'TXT')
            """)
            
            results = cursor.fetchall()
            return [result[0].upper() for result in results]
    except Exception as e:
        print(f"[ERROR] get_enabled_export_formats(): {e}")
        return []

#######End process del horno######################
def duration_horno(element, name_piece):
    import rfc3339
    from datetime import datetime, timezone
    
    try:
        # Parsear entrada
        element = element.split(',')
        taskresult = element[1]
        temp_inicial = element[2]
        temp_final = element[3]
        start_time = element[4]
        tasktimestamp = element[5]
        taskduration = element[6]
        metadata = element[7]
        code_error = element[8]
        low_limit = element[9]
        high_limit = element[10]
        total_time = element[11]

        # Generar timestamp RFC3339
        # task_timestamp = tasktimestamp #datetime.now(timezone.utc).astimezone()
        # last_digit = str(task_timestamp).split('-')[3]
        # tasktimestamp = rfc3339.rfc3339(task_timestamp, utc=True, use_system_timezone=False) + " " + last_digit

        # Obtener estación activa
        with conn.cursor() as cursor:
            cursor.execute('''SELECT station_id FROM station 
                              INNER JOIN data_tracking.type_station ON type_station.ts_id = station.ts_id
                              WHERE status_id = 1 LIMIT 1''')
            station = cursor.fetchone()
            if not station:
                #print("[ERROR] No hay estación activa")
                return "FAILED"
            station_id = station[0]

        # Obtener parte activa
        with conn.cursor() as cursor:
            cursor.execute("SELECT part_id FROM part WHERE status_id = 1 and part_number = ?", (name_piece,))
            part = cursor.fetchone()
            if not part:
                #print("[ERROR] Pieza no encontrada")
                return "FAILED"
            part_id = part[0]

        # Insertar duración
        with conn.cursor() as cursor:
            sql = '''INSERT INTO duration_horno (station_id, part_id, taskresult, temp_inicial, temp_final, start_time, end_time, task_duration, metadata, code_error, low_limit, high_limit, total_time)
                     VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)'''
            val = (station_id, part_id, taskresult, temp_inicial, temp_final, start_time, tasktimestamp, taskduration, metadata, code_error, low_limit, high_limit, total_time)
            cursor.execute(sql, val)
            conn.commit()

        cursor = conn.cursor()
        cursor.execute("UPDATE part SET status_id = ? WHERE status_id = ? and part_number = ?", (2, 1, name_piece))
        conn.commit()
        cursor.close()

        # Registrar en historial
        # num_piece = [""] * 13 + [taskresult, tasktimestamp, taskduration, metadata]
        # history_xlsx.history_file_xlsx(num_piece)

        return "PASSED"

    except Exception as e:
        #print(f"[ERROR] {e}")
        return "FAILED"


###
def select_model(model):
    with conn.cursor() as cur:
        cur.execute("SELECT model_id, name, project_id FROM model WHERE name = %s", (model,))
        search_models = cur.fetchall()

        if not search_models:
            return "0"

        cur.execute("SELECT project_id FROM project WHERE status_id = 1")
        project = cur.fetchone()
        if not project:
            return "0"

        cur.execute("UPDATE model SET status_id = %s WHERE status_id = %s", (2, 1))
        conn.commit()

        cur.execute("UPDATE model SET status_id = %s WHERE status_id = %s AND name = %s", (1, 2, model))
        conn.commit()

       
        cur.execute("SELECT model_id, name, project_id FROM model WHERE status_id = 1 AND project_id = %s", (project[0],))
        models = cur.fetchall()

        if not models:
            return "0"
        
        return models[0]

def stations():
    with conn.cursor() as cur:
        cur.execute('''SELECT station_id, station_key, station_name, status_id, type_station.ts_id, type_station.ts_name AS Name 
                       FROM station 
                       INNER JOIN data_tracking.type_station ON type_station.ts_id = station.ts_id
                       WHERE status_id = 1''')
        result = cur.fetchone()  #
    return result

def pieces(parte):
    try:
        print(parte)
        with conn.cursor() as cursor:
            cursor.execute("SELECT part_id, part_number, model_id, create_registration FROM part WHERE status_id = 2 AND part_number = %s ORDER BY part_id DESC LIMIT 1",(parte,))
            part = cursor.fetchone()
            if not part:
                return None  # O podrías lanzar una excepción si prefieres

            return part

    except Exception as e:
        print(f"[ERROR] pieces(): {e}")
        return None

def duration_json(station_id, part_id):
    try:
        with conn.cursor() as cursor:
            cursor.execute(
                "SELECT taskresult, tasktimestamp, taskduration, metadata, create_registration FROM duration WHERE station_id = %s AND part_id = %s ORDER BY duration_id DESC LIMIT 1",
                (station_id, part_id)
            )
            result = cursor.fetchone()
            return result if result else None

    except Exception as e:
        print(f"[ERROR] duration_json(): {e}")
        return None

def component_data(part_id):
    try:
        with conn.cursor() as cursor:
            cursor.execute('''
                SELECT 
                    component_name
                FROM component
                WHERE part_id = %s
                ORDER BY component_id ASC
            ''', (part_id,))
            # print(cursor.fetchall())
            return cursor.fetchall()
    except Exception as e:
        # print(f"[ERROR] electrical_data(): {e}")
        return []

def duration_json_horno(station_id, part_id):
    try:
        with conn.cursor() as cursor:
            cursor.execute(
                "SELECT taskresult, temp_inicial, temp_final, start_time, end_time, task_duration, metadata, code_error, low_limit, high_limit, total_time FROM duration_horno WHERE station_id = %s AND part_id = %s ORDER BY duration_horno_id DESC LIMIT 1",
                (station_id, part_id)
            )
            result = cursor.fetchone()
            return result if result else None

    except Exception as e:
        print(f"[ERROR] duration_json(): {e}")
        return None

def component_store(component_name,descripcion,parte):
    try:
        # --- Obtener part activo ---
        cursor = conn.cursor()
        cursor.execute("SELECT part_id, part_number, model_id FROM part WHERE status_id = 1 AND part_number = %s ORDER BY part_id DESC LIMIT 1",(parte,))
        part = cursor.fetchone()
        cursor.close()
        if not part:
            #print("[ERROR] No se encontró una pieza activa.")
            return "FAILED"

        part_id = part[0]

        # --- Insertar componente ---
        cursor = conn.cursor()
        sql = """
            INSERT INTO component (part_id, component_name, description)
            VALUES (?, ?, ?)
        """
        cursor.execute(sql, (part_id, component_name, descripcion))
        conn.commit()
        cursor.close()

        return "PASSED"

    except mariadb.Error as e:
        #print(f"[DB ERROR] component_store(): {e}")
        return "FAILED"
    except Exception as e:
        #print(f"[ERROR] component_store(): {e}")
        return "FAILED"


################################ ventana de configurador ###########################

def update_configurator(
    program_name_version, machine_id, process_name, operator, station,
    product, shop_order,
):
    try:
        with conn.cursor() as cursor:
            sql_update = """
                UPDATE configurador
                SET `machine_id` = ?,
                    `process_name` = ?,
                    `operator` = ?,
                    `station` = ?,
                    `product` = ?,
                    `shop_order` = ?
            """
            cursor.execute(
                sql_update,
                (machine_id, process_name, operator, station, product, shop_order),
            )

            if cursor.rowcount == 0:
                cursor.execute("SELECT COUNT(*) FROM configurador")
                if cursor.fetchone()[0] == 0:
                    sql_insert = """
                        INSERT INTO configurador (
                            `machine_id`, `process_name`, `operator`,
                            `station`, `product`, `shop_order`
                        ) VALUES (?, ?, ?, ?, ?, ?)
                    """
                    cursor.execute(
                        sql_insert,
                        (machine_id, process_name, operator, station, product, shop_order),
                    )

            sql_update_program = """
                UPDATE programs
                SET `name` = ?
            """
            cursor.execute(sql_update_program, (program_name_version,))

            if cursor.rowcount == 0:
                cursor.execute("SELECT COUNT(*) FROM programs")
                if cursor.fetchone()[0] == 0:
                    sql_insert_program = """
                        INSERT INTO programs (`name`)
                        VALUES (?)
                    """
                    cursor.execute(sql_insert_program, (program_name_version,))

            conn.commit()
            return True

    except Exception as e:
        conn.rollback()
        # Lanzamos el error hacia la interfaz gráfica para que aparezca en pantalla
        raise Exception(f"Fallo en Base de Datos: {e}")


def configurador():
    try:
        conn.commit()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT machine_id, process_name, `operator`, station, product, shop_order
            FROM configurador
            LIMIT 1
        """)
        datos_config = cursor.fetchone()

        cursor.execute("""
            SELECT name
            FROM programs
            LIMIT 1
        """)
        datos_program = cursor.fetchone()
        cursor.close()

        # Si aún no existen registros, el formulario muestra los campos vacíos.
        if not datos_config:
            datos_config = (None,) * 6

        program_name = datos_program[0] if datos_program else None
        return (*datos_config, program_name)

    except Exception as e:
        print(f"[ERROR] Error en función configurador(): {e}")
        return "FAILED"

######## CONFIG PRODUCTION STATUS (ONLINE / OFFLINE) ########################
def get_production_status():
    """Lee el production_status_id actual (1=Online, 2=Offline).
    Si no hay registro o falla, retorna 1 (Online) por defecto."""
    try:
        with conn.cursor() as cursor:
            cursor.execute("SELECT production_status_id FROM configurator LIMIT 1")
            row = cursor.fetchone()
            if row and row[0] is not None:
                return int(row[0])
            return 1
    except Exception:
        return 1


def save_production_status(status_id):
    """Guarda el estado de producción en la tabla configurator.
    1 = Online, 2 = Offline.
    Si ya existe un registro solo se actualiza; si no, se inserta."""
    if status_id not in (1, 2):
        raise ValueError("Estado no válido (solo 1=Online o 2=Offline).")

    try:
        with conn.cursor() as cursor:
            cursor.execute("SELECT COUNT(*) FROM configurator")
            existe = cursor.fetchone()[0] > 0

            if existe:
                cursor.execute(
                    "UPDATE configurator SET production_status_id = %s",
                    (status_id,),
                )
            else:
                cursor.execute(
                    "INSERT INTO configurator (production_status_id) VALUES (%s)",
                    (status_id,),
                )
        conn.commit()
    except Exception:
        conn.rollback()
        raise

######## CONFIG MATERIALES / PAQUETES ########################
def get_materiales():
    """Lista todos los materiales (más reciente primero)."""
    try:
        with conn.cursor() as cursor:
            cursor.execute(
                "SELECT material_id, serie, package_number, quantity_parts, status_id "
                "FROM material ORDER BY material_id DESC"
            )
            return cursor.fetchall()
    except Exception:
        raise


def get_material(serie):
    """Busca un material por número de serie."""
    try:
        with conn.cursor() as cursor:
            cursor.execute(
                "SELECT material_id, serie, package_number, quantity_parts, status_id "
                "FROM material WHERE serie = %s",
                (serie.strip().upper(),),
            )
            return cursor.fetchone()
    except Exception:
        raise


def save_material(serie, quantity_parts):
    """Registra un nuevo material con status habilitado (1)."""
    serie = serie.strip().upper()
    if not serie:
        raise ValueError("El número de serie no puede estar vacío.")

    try:
        quantity_parts = int(quantity_parts)
    except (TypeError, ValueError):
        raise ValueError("La cantidad debe ser un número entero.")
    if quantity_parts <= 0:
        raise ValueError("La cantidad debe ser mayor que cero.")

    try:
        with conn.cursor() as cursor:
            cursor.execute(
                "SELECT material_id FROM material WHERE serie = %s", (serie,)
            )
            if cursor.fetchone() is not None:
                raise ValueError(f"El paquete '{serie}' ya está registrado.")

            cursor.execute(
                "INSERT INTO material (serie, quantity_parts, status_id) "
                "VALUES (%s, %s, 1)",
                (serie, quantity_parts),
            )
            new_id = cursor.lastrowid
        conn.commit()
        return new_id
    except Exception:
        conn.rollback()
        raise


def toggle_material_status(material_id, new_status):
    """Habilita (1) o deshabilita (2) un material."""
    if new_status not in (1, 2):
        raise ValueError("Estado no válido (solo 1 o 2).")
    try:
        with conn.cursor() as cursor:
            cursor.execute(
                "UPDATE material SET status_id = %s WHERE material_id = %s",
                (new_status, material_id),
            )
            if cursor.rowcount == 0:
                raise ValueError("El material ya no existe en la base de datos.")
        conn.commit()
    except Exception:
        conn.rollback()
        raise

######## CONFIG MODELOS ######################################
def get_modelos():
    """Lista todos los modelos del proyecto activo."""
    try:
        with conn.cursor() as cursor:
            cursor.execute(
                "SELECT project_id FROM project WHERE status_id = 1 LIMIT 1"
            )
            project = cursor.fetchone()
            if not project:
                return []

            cursor.execute(
                "SELECT model_id, name, quantity, status_id "
                "FROM model WHERE project_id = %s "
                "ORDER BY model_id DESC",
                (project[0],),
            )
            return cursor.fetchall()
    except Exception:
        raise


def save_modelo(name, quantity):
    """Registra un nuevo modelo en el proyecto activo.
    Siempre replica el comportamiento de new_model():
    - Todos los modelos existentes pasan a status_id = 2 (deshabilitado)
    - El nuevo modelo se crea con status_id = 1 (habilitado)
    """
    name = name.strip().upper()
    if not name:
        raise ValueError("El nombre del modelo no puede estar vacío.")

    try:
        quantity = int(quantity)
    except (TypeError, ValueError):
        raise ValueError("La cantidad debe ser un número entero.")
    if quantity <= 0:
        raise ValueError("La cantidad debe ser mayor que cero.")

    try:
        with conn.cursor() as cursor:
            # Evitar duplicados
            cursor.execute("SELECT model_id FROM model WHERE name = %s", (name,))
            if cursor.fetchone() is not None:
                raise ValueError(f"El modelo '{name}' ya está registrado.")

            # Proyecto activo
            cursor.execute(
                "SELECT project_id FROM project WHERE status_id = 1 LIMIT 1"
            )
            project = cursor.fetchone()
            if not project:
                raise ValueError("No hay un proyecto activo en la base de datos.")

            # Deshabilitar TODOS los modelos activos (igual que new_model)
            cursor.execute("UPDATE model SET status_id = 2 WHERE status_id = 1")

            # Insertar el nuevo como habilitado
            cursor.execute(
                "INSERT INTO model (name, quantity, project_id, status_id) "
                "VALUES (%s, %s, %s, 1)",
                (name, quantity, project[0]),
            )
            new_id = cursor.lastrowid
        conn.commit()
        return new_id, 1   # siempre queda habilitado
    except Exception:
        conn.rollback()
        raise

def activate_modelo(model_id):
    """Habilita el modelo seleccionado y deshabilita todos los demás
    (misma lógica que new_model()). Solo un modelo activo a la vez."""
    try:
        with conn.cursor() as cursor:
            cursor.execute(
                "SELECT model_id FROM model WHERE model_id = %s", (model_id,)
            )
            if cursor.fetchone() is None:
                raise ValueError("El modelo ya no existe en la base de datos.")

            cursor.execute("UPDATE model SET status_id = 2 WHERE status_id = 1")
            cursor.execute(
                "UPDATE model SET status_id = 1 WHERE model_id = %s", (model_id,)
            )
        conn.commit()
    except Exception:
        conn.rollback()
        raise