import json
import os
import requests
from dataclasses import dataclass, asdict
from datetime import date



@dataclass
class Gasto:
    nombre: str
    precio: float
    categoria: str
    fecha: str

class Control_Gasto:
    def __init__(self, nombre=None, salario=None, archivo="usuario_gastos.json") -> None:
        """Pide nombre, salario y los guarda."""

        self.nombre = nombre
        self._salario = salario
        self.archivo = archivo
        self.lista_gastos = []

        if os.path.exists(self.archivo):

            try:
                with open(self.archivo, "r", encoding="utf-8") as archivo:
                    datos = json.load(archivo)

                    if self.nombre is None:
                        self.nombre = datos.get("nombre")

                    if self._salario is None:
                        self._salario = datos.get("salario")


                    self.lista_gastos = [Gasto(d["nombre"], d["precio"], d.get("categoria", "Sin categoria"), d.get("fecha", "Sin fecha")) for d in datos["gastos"]]

            except (json.JSONDecodeError, KeyError, TypeError):
                print("El archivo esta dañado, se empezara desde cero.")

        if self.nombre is None:
            self.nombre = pedir_nombre()
            
        if self._salario is None:
            self._salario = pedir_salario()
        
        self.guardar()

    @property
    def total(self) -> float:
        """Devuelve el total de todos los precios."""
        return sum(gastos.precio for gastos in self.lista_gastos)
            

    def registrar_gasto(self) -> None:
        """Registra un gasto nuevo y lo guarda en el archivo."""

        nombre_producto = input("Escribe el nombre del producto que compraste: ").capitalize().strip()
        categoria = input("Escribe la categoria de tu gasto: ").capitalize().strip()
        hoy = date.today()
        fecha = str(hoy)
        try:
            precio_producto = float(input("Escribe el precio del producto: "))
        except ValueError:
            print(f"{self.nombre} Escribe un valor valido.")
            return
        
        if precio_producto <= 0:
            print("Solo puedes agregar numeros mayores que (0).")
            return
        gasto = Gasto(nombre_producto, precio_producto, categoria, fecha)
        self.lista_gastos.append(gasto)
        self.guardar()
                
       
    def eliminar_gasto(self) -> None:
        """Elimina el producto elegido."""

        while True:

            if not self.lista_gastos:
                print("No has registrado ningun gasto todavia.")
                break


            for indice, gastos in enumerate(self.lista_gastos, start=1):
                print(f"{indice} {gastos.nombre} - {gastos.precio}")

            try:
                eliminar = int(input("Escribe el numero del producto que quieres eliminar, si deseas cancelar escribe (0): "))
            except ValueError:
                print("Solo puedes escribir numeros")
                continue

            if 1 <= eliminar <= len(self.lista_gastos):
                self.lista_gastos.pop(eliminar -1)
                self.guardar()
                print("Producto eliminado.")
                break

            elif eliminar == 0:
                print("Eliminación cancelada.")
                break
                
            else:
                print("Gasto no encontrado.\n")
            
       
    def mostrar_gastos(self) -> None:
        """Muestra todos los atributos de los productos, el porcentaje gastado, total de todo lo gastado, lo que queda."""

        if not self.lista_gastos:
            print("No has hecho ningún gasto.")
            return
        
        print("---Gastos---\n")

        datos_ordenados = sorted(self.lista_gastos, key=lambda gasto: gasto.precio, reverse=True)
        for gasto in datos_ordenados:
            print(f"Nombre: {gasto.nombre} - Precio: {gasto.precio} - Categoria: {gasto.categoria} - Fecha: {gasto.fecha}")

        porcentaje = (self.total / self._salario) * 100
        restante = self._salario - self.total
        
        print("\n---Otros---")
        print(f"\nHas gastado un {porcentaje:.2f}% de tu salario") 
        print(f"Total de todo lo que has gastado: {self.total}")
        print(f"Esto es lo que te queda: {restante}")

    
    def guardar(self) -> None:
        """Guarda todo en un archivo json."""
        datos = {"nombre": self.nombre,"salario": self._salario, "gastos": [asdict(gasto) for gasto in self.lista_gastos]}
        with open(self.archivo, "w", encoding="utf-8") as archivo:
            json.dump(datos, archivo, indent=4, ensure_ascii=False)

    def cambiar_salario(self) -> None:
        """Quita el salario viejo y guarda el nuevo salario."""
        while True:
            try:
                opcion_cambiar_salario = int(input("Escribe (0) si deseas cancelar, (1) para continuar: "))
            except ValueError:
                print("Debes escribir un valor valido.")
                continue

            if opcion_cambiar_salario == 0:
                print("Cambio cancelado")
                break

            elif opcion_cambiar_salario == 1:
                print(f"Tu salario actual es {self._salario}")
                self._salario = pedir_salario()
                self.guardar()
                break
                

            else:
                print("Respuesta invalida")

def obtener_tasa() -> float:
    """recibe informacion de una api y regresa la tasa equivalente de un 1 dolar en pesos"""
    try:
        respuesta = requests.get("https://open.er-api.com/v6/latest/USD", timeout=5)
    except requests.exceptions.Timeout:
        raise TimeoutError("La API tardó demasiado en responder")

    except requests.exceptions.ConnectionError:
        raise ConnectionError("No hay conexión con la API")

    if respuesta.status_code == 200:
        datos = respuesta.json()
        tasa = datos["rates"]["COP"]
        return tasa
                
    else:
        raise ConnectionError(f"La api respondio con el codigo {respuesta.status_code}")

def dolares_a_pesos() -> float:
    """Devuelve la cantidad de pesos."""
    print("Vamos a cambiar de dolares a pesos colombianos")

    num2 = obtener_tasa()

    while True:
        try:
            num1 = float(input("Escribe el monto de dolares: "))

            if num1 <= 0:
                print("Debes escribir numeros mayores que (0).")
                continue

            else:
                resultado = num1 * num2
                return resultado
                
        except ValueError:
            print("Solo puedes escribir numeros.")


def pesos_a_dolares() -> float:
    """Devuelve la cantidad de dolares."""
    print("Vamos a cambiar de pesos a dolares")

    num2 = obtener_tasa()

    while True:
        try:
            num1 = float(input("Escribe el monto de pesos colombianos: "))
        
            if num1 <= 0:    
                print("Escribe numeros mayores que (0)")
                continue
        
            else:
                resultado = num1 / num2
                return resultado
            
                        
        except ValueError:
            print("Solo puedes escribir numeros.")

def pedir_nombre() -> str:
    """Devuelve el nombre del usuario."""
    while True:

        nombre = input("Escribe tu nombre: ").strip().title()
        if nombre == "":
            print("Debes escribir algo.")
        else:
            print("Nombre guardado correctamente.")
            return nombre



def pedir_salario() -> float:
     """Devuelve el salario del usuario."""
     while True:
            
        try:
            salario = float(input("Escribe tu salario neto: "))
            if salario <= 0:
                print("Debes escribir un valor mayor que cero")
                continue
            else:
                print("Valor guardado correctamente.")
                return salario
            
    
        except ValueError:
            print("Escribe un valor valido, vuelve a intentarlo")



if __name__ == "__main__":
    persona = Control_Gasto()
    

    while True:
        print("\n----Control de gastos----\n")
        print("-Menú-")
        print("escribe (1): si quieres agregar un gasto")
        print("escribe (2): si quieres eliminar un gasto")
        print("escribe (3): si quieres ver tus gastos")
        print("escribe (4): si quieres cambiar de moneda")
        print("escribe (5): si quieres cambiar tu salario")
        print("escribe (6): si quieres salir del programa\n")

        try:
            opcion = int(input("Escribe tu respuesta: "))

        except ValueError:
            print("No puedes escribir letras.")
            continue

        if opcion == 1:
            persona.registrar_gasto()

        elif opcion == 2:
            persona.eliminar_gasto()
    
        elif opcion == 3:
            persona.mostrar_gastos()

        elif opcion == 4:
            while True:
                print("\nescribe (1): si quieres cambiar de dolares a pesos")
                print("escribe (2): si quieres cambiar de pesos a dolares")
                print("escribe (3): si quieres salir\n")

                try:
                    opcion_moneda = int(input("Escribe tu respuesta: "))

                except ValueError:
                    print("\nsolo puedes escribir numeros.")
                    continue

                if opcion_moneda == 1:
                    try:
                        print(dolares_a_pesos())

                    except TimeoutError:
                        print("Esta tardando demasiado,prueba mas tarde")

                    except ConnectionError:
                        print("No se puede ver, intenta mas tarde")

                elif opcion_moneda == 2:
                    try:
                        print(pesos_a_dolares())

                    except TimeoutError:
                        print("Esta tardando demasiado,prueba mas tarde")

                    except ConnectionError:
                        print("No se puede ver, intenta mas tarde")
    
                elif opcion_moneda == 3:
                    print("Gracias por tu respuesta.")
                    break
                else:
                    print("Respuesta incorrecta.")

        elif opcion == 5:
            persona.cambiar_salario()
    
        elif opcion == 6:
            print("Gracias por usar el programa.")
            break

        else:
            print("Respuesta no válida.")
            continue


    

    

