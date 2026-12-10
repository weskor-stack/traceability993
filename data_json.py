__author__ = "Edgar Bonilla Rivas"
__copyright__ = "Copyright (C) 2025 Author Name"
__license__ = "AUTOMATYCO"
__version__ = "v2.0.0"

from datetime import datetime, timezone
import rfc3339
import conexion
import generate_json_pressfit
import pytz

def json_file(parte):
    #print(parte)
    action = "completetask"
    tasktimestamp = datetime.now(timezone.utc).astimezone()

    mexico_tz = pytz.timezone('America/Mexico_City')
    task_timestamp = datetime.now(mexico_tz)
    timer2 = rfc3339.rfc3339(task_timestamp, utc=False)

    parameters = []

    station = conexion.stations()
    model = conexion.model()
    
    task_name = model[2][0]

    name = conexion.pieces(parte)
    piece_id = name[0]
    duration = conexion.duration_json(station[0], piece_id)
    # print("station_id:", station[0])
    # print("part_id:", piece_id)
    # print("duration:", duration)
    if duration is None:
        raise ValueError(f"No hay duración"
                         f"{station[0]} pieza id {piece_id}")
    name = name[1]
    station = station[2]
    # divisor = name.index(":")

    flowversion = 1
    flowstepname = model[1][1]
    flowname = ""
    actorname = model[0][2]
    actorversion = ""
    actorlocation = model[0][2]

    mediciones = conexion.parameters_data(piece_id)
    fields = conexion.get_data_file()
    # columns = ", ".join(
    #             f"parameters.`{field}`" for field in fields
    #         )
    resultado = ""

    resultados = {}

    # print(columns)

    for x in mediciones:
        parameter = {"name": x[-2]}
        for index, field in enumerate(fields):
            if field == "value":
                parameter["value"] = x[index]

            if field == "low_limit":
                parameter["low_limit"] = x[index]

            if field == "high_limit":
                parameter["high_limit"] = x[index]

            if field == "data_type":
                parameter["data_type"] = x[index]

            if field == "unit":
                parameter["unit"] = x[index]  

            if field == "result":
                parameter["result"] = x[index]

            if field == "compoperator":
                parameter["compoperator"] = x[index]

            if field == "test_time":
                parameter["test_time"] = x[index]

            if field == "metadata":
                parameter["metadata"] = x[index]

            if field == "description":
                parameter["description"] = x[index]

            if field == "defect_code":
                parameter["defect_code"] = x[index]

        # if "value" in fields:
        #     resultados.update({"value": x[1]})
        #     if str(parameter["result"]).strip().upper() == "PASSED":
        #         resultado = "Passed"
        #     else:
        #         resultado = "Failed"
        #     parameter["result"] = resultado

        parameters.append(parameter)
        
    componente = conexion.component_data(piece_id)
    indice = 1
    
    for x in componente:
        parameters.append(
            {
                "name": "Component" + str(indice)+' - '+station, # Nombre de la estación más nombre del elemento a probar
                "key_part": x[0]
            }
        )
        indice += 1

    partnumber = parte
    schema = ""
    sitecode = ""
    taskduration = duration[2]
    taskname = task_name
    taskresult = duration[0]
    tasktimestamp = timer2
    thingname = ""

    name2 = name.replace("-","_")
    name2 = name2.replace(":","_")
    name_file = str(tasktimestamp[0:19])
    name_file = name_file.replace("-","_")
    name_file = name_file.replace(":","_")
    name_file = name_file.replace(" ","_")

    name2 = name.replace("-", "_").replace(":", "_")

    name_file = str(timer2[0:19]).replace("-", "_").replace(":", "_").replace(" ", "_")
    name_file = name2 + "_" + name_file + "_" + taskresult + "_" + taskname

    json_file = generate_json_pressfit.pressfitJson4(
        action, flowstepname, flowname, actorname, actorversion, actorlocation,
        parameters, partnumber, schema, sitecode, taskduration, taskname,
        taskresult, tasktimestamp, thingname, name_file, flowversion,
    )
    return json_file

#json_file(125)