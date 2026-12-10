import commands
#Estructura de la cadena
#commit,measurement,value,low_limit,high_limit,data_type, unit, result, compoperator, test_time, metadata, description, defect_code, item, #pieza,1/

# Una medición: 13 campos.
cadena_1 = "commit,F,10,5,30,Numeric,N,PASSED,compoperator,test_time,metadata(comodin),description,defect_code,,312654,1/"

# Dos mediciones: 26 campos.
cadena_2 = "commit,A,10,5,30,Numeric,N,PASSED,COMPOPERATOR,test_time,metadata(comodin),description,defect_code,,T,10,5,30,Numeric,N,PASSED,COMPOPERATOR,test_time,metadata(comodin),description,defect_code,,312654,1/"

# Tres mediciones:  39 campos.
cadena_3 = "commit,T,10,5,30,Numeric,N,PASSED,GELE,test_time,metadata(comodin),,,1,F,10,5,30,Numeric,N,PASSED,GELE,test_time,metadata(comodin),,defect_code,,Q,10,5,30,Numeric,N,PASSED,GELE,test_time,metadata(comodin),description,defect_code,,312654,1/"

#es igual a 3 pero debería de fallar (Tiene A en lugar de F )
cadena_4 = "commit,T,10,5,30,Numeric,N,PASSED,GELE,test_time,metadata(comodin),description,defect_code,1,A,10,5,30,Numeric,N,PASSED,GELE,test_time,metadata(comodin),description,defect_code,item,Q,10,5,30,Numeric,N,PASSED,GELE,test_time,metadata(comodin),description,defect_code,item,312654,1/"

#Seis mediciones: 78 campos
cadena_5 = "commit,T,10,5,30,Numeric,N,PASSED,GELE,test_time,metadata(comodin),,,1,F,10,5,30,Numeric,N,PASSED,GELE,test_time,metadata(comodin),,defect_code,,Q,10,5,30,Numeric,N,PASSED,GELE,test_time,metadata(comodin),description,defect_code,,T,10,5,30,Numeric,N,PASSED,GELE,test_time,metadata(comodin),,,1,F,10,5,30,Numeric,N,PASSED,GELE,test_time,metadata(comodin),,defect_code,,Q,10,5,30,Numeric,N,PASSED,GELE,test_time,metadata(comodin),description,defect_code,,312654,1/"
if __name__ == "__main__":

    cadena = cadena_1
    name_piece = "312654"

    print("Cadena enviada:", cadena)
    respuesta = commands.commit(cadena, name_piece)
    print("Respuesta:", respuesta)