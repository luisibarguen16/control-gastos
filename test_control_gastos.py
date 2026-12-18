from control_de_gastos import Control_Gasto, Gasto

def test_total_sin_gastos(tmp_path):
    ruta = tmp_path / "usuario_gastos.json"
    control = Control_Gasto("luis", 1000, str(ruta))
    assert control.total == 0

def test_total_gasto(tmp_path):
    ruta = tmp_path / "usuario_gastos.json"
    control = Control_Gasto("luis", 1000, str(ruta))
    control.lista_gastos = [
        Gasto("arroz", 10, "comida", "2026-11-25"),
        Gasto("carne", 5, "comida", "2026-11-25")
    ]

    assert control.total == 15

def test_guardar_y_leer(tmp_path):
    ruta = str(tmp_path / "usuario_gastos.json")

    control = Control_Gasto("luis", 1000, ruta)
    control.lista_gastos = [Gasto("arroz", 10, "comida", "2026-11-25")]
    control.guardar()

    segundo = Control_Gasto(archivo=ruta)

    assert segundo.nombre == "luis"
    assert segundo._salario == 1000
    assert segundo.lista_gastos[0].nombre == "arroz"
    
    