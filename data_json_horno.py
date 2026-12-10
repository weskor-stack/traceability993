__author__ = "Edgar Bonilla Rivas"
__copyright__ = "Copyright (C) 2025 Author Name"
__license__ = "AUTOMATYCO"
__version__ = "v2.0.0"


import generate_json_pressfit
import get_name_PC
from datetime import datetime, timezone 
import rfc3339
import conexion

def json_file(name_piece):
    
    action = "completetask"
    tasktimestamp = datetime.now(timezone.utc).astimezone()#"2024-04-02T10:00:32Z 18:46:54"
    last_digit = str(tasktimestamp)
    last_digit = last_digit.split('-')
    timer2 = rfc3339.rfc3339(tasktimestamp, utc=True, use_system_timezone=False)+" "+last_digit[3]

    indice = 0
    indice2 = 0
    indice3 = 0
    indice4 = 0
    indice5 = 0
    indice6 = 0

    parameters = []

    station = conexion.stations()

    model = conexion.model()

    task_name = model[2][0]
    
    type_station = station[4]

    name = conexion.pieces(name_piece)
    piece_id = name[0]
    duration = conexion.duration_json_horno(station[0], piece_id)
    name = name[1]

    station = station[2]

    #divisor = name.index(":")

    flowversion = 1
    flowstepname = model[1][1] #"DummyGoldenStateFlow" #model[2][1]
    flowname = "" #"DummyGoldenStateFlow"
    actorname = conexion.model() #get_name_PC.getName()
    actorname = actorname[0][2]
    actorversion = ""
    actorlocation = model[0][2]
    
    if type_station == 4:
        parameters = []

        taskresult = duration[0] # tabla duration

        temp_inicial = duration[1]
        temp_final = duration[2]
        start_time = duration[3]
        tasktimestamp = duration[4]
        taskduration = duration[5]
        code_error = duration[7]
        lowerlimit = duration[8]
        upperlimit = duration[9]
        total_time = duration[10]
        error = ""

        if code_error != "0":
            error = code_error
        else:
            error = ""

        parameters.append({
            "test": "OVEN TEST",
            "curing": taskduration,
            "initial_temperature": temp_inicial,
            "final_temperature": temp_final,
            "start_time": start_time,
            "final_time": tasktimestamp,
            "lowerlimit": lowerlimit,
            "upperlimit": upperlimit,
            "total_time": total_time,
            "result": taskresult,
            "code_error": error
        })
    
    
    partnumber = name_piece 
    schema = ""
    sitecode = ""
    taskduration = duration[5] # tabla duration
    taskname = task_name
    taskresult = duration[0] # tabla duration
    tasktimestamp = timer2
    thingname = ""
   
    # name2 = name.replace("-","_")
    # name2 = name2.replace(":","_")

    # name_file = str(tasktimestamp[0:19])
    # name_file = name_file.replace("-","_")
    # name_file = name_file.replace(":","_")
    # name_file = name_file.replace(" ","_")
    name2 = name.replace("-", "_").replace(":", "_")
    name_file = str(timer2[0:19]).replace("-", "_").replace(":", "_").replace(" ", "_")

    name_file = name2+"_"+name_file+"_"+taskresult+"_"+taskname
    
    # json_file = generate_json_pressfit.pressfitJson3(flowstepname, flowname,actorname, actorversion, actorlocation, parameters, partnumber, schema, sitecode, taskduration, taskname, taskresult, tasktimestamp, thingname, name_file)

    json_file = generate_json_pressfit.pressfitJson4(action, flowstepname, flowname,actorname, actorversion, actorlocation, parameters, partnumber, schema, sitecode, taskduration, taskname, taskresult, tasktimestamp, thingname, name_file, flowversion)
    return json_file
#############################################################################################################################################################################################################################################################


# json_file("P1517040-01-G:REV01:SANN26097000002")