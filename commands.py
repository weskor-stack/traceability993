__author__ = "Edgar Bonilla Rivas"
__copyright__ = "Copyright (C) 2025 Author Name"
__license__ = "AUTOMATYCO"
__version__ = "v2.0.0"

import conexion

def commit(cadena, name_piece):
    
    options = cadena.strip().rstrip(',').split(',')

    data_for_table = []
    fields = options[1:-2]

    if not fields or len(fields) % 13 != 0:
        return "FAILED", [], "Estructura incorrecta"

    elements = [fields[index:index + 13] for index in range(0, len(fields), 13)]
    
    try:
        status, measurements, mensaje = conexion.parameters_test(elements, name_piece)
        if status != "PASSED":
            return status, [], mensaje
        

        for element, measurement in zip(elements, measurements):
            data_for_table.append([
                measurement[1],  # Measurement
                element[1],      # Value
                element[2],      # Lower limit
                element[3],      # Upper limit
                element[4],      # Type
                element[5],      # Unit
                element[6],      # Result
            ])

        return "PASSED", data_for_table, "Ok"

    except Exception as error:
        return "FAILED", [], "Error al procesar los datos de las mediciones."