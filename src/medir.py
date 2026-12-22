from motor import Entrada, motor

casos = [
    Entrada(consulta="Armame el mensaje para este cliente", id_cliente="C-1001",
            nombre="Juan", dias_mora=5, monto_cuota=45000, saldo_caja_ahorro=12000),
    Entrada(consulta="Armame el mensaje para este cliente", id_cliente="C-1002",
                nombre="Maxi", dias_mora=6, monto_cuota=35000, saldo_caja_ahorro=19000),
    Entrada(consulta="Armame el mensaje para este cliente", id_cliente="C-1003",
                nombre="Graciela", dias_mora=10, monto_cuota=25000, saldo_caja_ahorro=15000),
    Entrada(consulta="eh, lo de este, fijate", id_cliente="C-1004",
                nombre="Mario", dias_mora=15, monto_cuota=15000, saldo_caja_ahorro=11000),
    Entrada(consulta="Pasame una receta de milanesas", id_cliente="C-1005",
            nombre="Laura", dias_mora=20, monto_cuota=18000, saldo_caja_ahorro=5000),
]

for numero, caso in enumerate(casos, 1):
    print(numero, caso.consulta)
    print(motor(caso))