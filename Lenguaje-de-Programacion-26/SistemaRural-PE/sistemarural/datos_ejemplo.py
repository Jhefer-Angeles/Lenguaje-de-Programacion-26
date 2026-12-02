"""Datos de ejemplo para probar el sistema (personas ficticias).

Se cargan solo la primera vez, cuando no hay pacientes ni personal.
Las citas se programan desde mañana en adelante para que nunca
queden en el pasado.
"""

# 20 pacientes: (nombres, apellidos, DNI, fecha de nacimiento, celular)
PACIENTES = (
    ("Rosa Elvira", "Chávez Huamán", "45879632", "12/03/1985", "976543210"),
    ("Juan Carlos", "Llanos Tello", "41236587", "05/08/1972", ""),
    ("María Luz", "Quispe Ruiz", "73215498", "21/11/2001", "954123678"),
    ("Pedro Pablo", "Mendoza Vásquez", "42587413", "30/01/1968", "965874123"),
    ("Ana Lucía", "Cabrera Sánchez", "76321458", "14/07/1998", "987451236"),
    ("Luis Alberto", "Rojas Cueva", "44785236", "09/09/1979", ""),
    ("Carmen Rosa", "Terrones Gálvez", "40125896", "25/12/1965", "943215678"),
    ("José Manuel", "Alcántara Díaz", "72589641", "03/04/1995", "912365478"),
    ("Flor de María", "Becerra Mestanza", "47852369", "17/06/1988", "978563214"),
    ("Segundo Teodoro", "Vargas Chilón", "26987451", "11/02/1955", ""),
    ("Elena Beatriz", "Cotrina Silva", "71458963", "28/10/1999", "925874136"),
    ("Miguel Ángel", "Zamora Ocas", "45632178", "07/05/1983", "936987412"),
    ("Lucía Fernanda", "Malca Ruiz", "78963214", "19/08/2004", "947123658"),
    ("Víctor Hugo", "Sáenz Cerna", "43215874", "22/01/1976", ""),
    ("Gladys Noemí", "Cueva Ortiz", "46325871", "02/12/1986", "958741236"),
    ("Wilmer Antonio", "Huamán Tafur", "74125896", "15/03/1997", "969852147"),
    ("Delia Margarita", "Romero Abanto", "27458963", "30/07/1958", "971236548"),
    ("Kevin Jhonatan", "Correa Infante", "79852364", "08/09/2006", "982145673"),
    ("Silvia Patricia", "Aguilar Chuquimango", "44123698", "26/04/1981", ""),
    ("Hernán Eduardo", "Pajares Muñoz", "70236985", "13/11/1993", "993214587"),
)

# 15 profesionales: (cargo, nombres, apellidos, colegiatura)
PERSONAL = (
    ("Médico", "Carlos", "Díaz Vargas", "45123"),
    ("Médico", "Patricia", "Ortiz Cabanillas", "45789"),
    ("Médico", "Raúl", "Sánchez Cerdán", "46201"),
    ("Médico", "Martha", "Huaccha León", "46955"),
    ("Médico", "Jorge", "Bazán Quiroz", "47318"),
    ("Médico", "Liliana", "Ramírez Tello", "47862"),
    ("Enfermero", "Luis", "Mendoza Ríos", "28741"),
    ("Enfermero", "Diana", "Chuquilín Rojas", "29356"),
    ("Enfermero", "Fredy", "Castillo Jara", "29874"),
    ("Enfermero", "Mónica", "Ventura Saldaña", "30412"),
    ("Enfermero", "Óscar", "Linares Paredes", "30985"),
    ("Obstetra", "Elena", "Cruz Rojas", "32145"),
    ("Obstetra", "Karina", "Leiva Guevara", "32687"),
    ("Obstetra", "Nelly", "Marín Coronado", "33210"),
    ("Obstetra", "Sandra", "Villanueva Rabanal", "33754"),
)

# 20 citas: (días desde hoy, hora, AM/PM, DNI, especialidad, colegiatura o None)
CITAS = (
    (1, "08:00", "AM", "45879632", "Medicina general", "45123"),
    (1, "08:30", "AM", "73215498", "Obstetricia", "32145"),
    (1, "09:00", "AM", "41236587", "Medicina general", "45789"),
    (1, "10:00", "AM", "40125896", "Enfermería", "28741"),
    (1, "03:00", "PM", "42587413", "Medicina general", "45123"),
    (2, "08:00", "AM", "76321458", "Obstetricia", "32687"),
    (2, "08:30", "AM", "44785236", "Medicina general", "46201"),
    (2, "09:30", "AM", "72589641", "Enfermería", "29356"),
    (2, "11:00", "AM", "47852369", "Obstetricia", "33210"),
    (2, "02:30", "PM", "26987451", "Medicina general", "46955"),
    (3, "08:00", "AM", "71458963", "Obstetricia", "33754"),
    (3, "09:00", "AM", "45632178", "Medicina general", "47318"),
    (3, "10:30", "AM", "78963214", "Enfermería", "29874"),
    (3, "04:00", "PM", "43215874", "Medicina general", "47862"),
    (4, "08:00", "AM", "46325871", "Obstetricia", "32145"),
    (4, "09:00", "AM", "74125896", "Medicina general", "45123"),
    (4, "11:30", "AM", "27458963", "Enfermería", "30412"),
    (5, "08:30", "AM", "79852364", "Medicina general", "45789"),
    (5, "10:00", "AM", "44123698", "Obstetricia", None),
    (5, "03:30", "PM", "70236985", "Medicina general", None),
)
