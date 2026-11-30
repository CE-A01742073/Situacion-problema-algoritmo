import argparse

from algoritmo import Optimizador
from archivos import Archivo, guardar_pedido
from verificacion import CarpetaPruebas, FuerzaBruta


def miles(numero):
    return "{:,}".format(numero)


def mostrar_entrada(contenedor, productos):
    print("Contenedor " + contenedor.nombre + ": " + miles(contenedor.peso_max)
          + " kg, " + miles(contenedor.volumen_util) + " L")
    if len(productos) > 12:
        print(str(len(productos)) + " productos")
    else:
        for p in productos:
            print("  " + p.nombre + ": " + str(p.peso) + " kg, " + str(p.volumen)
                  + " L, $" + miles(p.ganancia) + ", hay " + str(p.disponibles))
    print()


def mostrar_resultado(contenedor, productos, res):
    numero = 1
    for carga in res.soluciones:
        ganancia, peso, volumen = contenedor.totales(productos, carga)
        if len(res.soluciones) > 1:
            print("--- Opcion " + str(numero) + " de " + str(len(res.soluciones)) + " ---")
        for i in range(len(productos)):
            if carga[i] > 0:
                print("  " + productos[i].nombre + ": " + str(carga[i]))
        print("  Ganancia $" + miles(ganancia))
        print("  Peso " + miles(peso) + "/" + miles(contenedor.peso_max) + " kg ("
              + "{:.1f}".format(100 * peso / contenedor.peso_max) + " %)")
        print("  Volumen " + miles(volumen) + "/" + miles(contenedor.volumen_util) + " L ("
              + "{:.1f}".format(100 * volumen / contenedor.volumen_util) + " %)")
        if peso * contenedor.volumen_util >= volumen * contenedor.peso_max:
            print("  Se lleno primero el peso")
        else:
            print("  Se lleno primero el volumen")
        print()
        numero += 1

    if res.mas_empates:
        print("Hay mas cargas con la misma ganancia; se muestran " + str(len(res.soluciones)) + ".")
    if res.certificado:
        print("Optimo comprobado.")
    else:
        print("Se acabo el tiempo: es la mejor carga encontrada.")
        print("Ninguna carga puede ganar mas de $" + miles(res.cota_superior)
              + " (brecha maxima " + "{:.3f}".format(100 * res.brecha()) + " %).")
    print("Voraz inicial: $" + miles(res.ganancia_voraz) + " | nodos: " + miles(res.nodos)
          + " | podas: " + miles(res.podas) + " | tiempo: "
          + "{:.3f}".format(res.segundos) + " s")


def resolver_archivo(ruta, args):
    try:
        contenedor, productos = Archivo(ruta).leer(args.contenedor)
    except (ValueError, OSError) as error:
        print("Error en la entrada: " + str(error))
        return
    res = Optimizador(contenedor, productos, args.tiempo, args.empates).resolver()
    mostrar_entrada(contenedor, productos)
    mostrar_resultado(contenedor, productos, res)

    if args.verificar:
        juez = FuerzaBruta(contenedor, productos)
        if not juez.es_posible():
            print("No se pudo verificar: demasiadas combinaciones para fuerza bruta.")
        else:
            mejor, cargas = juez.resolver()
            print("Fuerza bruta: $" + miles(mejor) + " con " + str(len(cargas))
                  + " carga(s) optima(s)")
            if mejor == res.ganancia:
                print("Coincide con ramificacion y poda.")
            else:
                print("NO coincide con ramificacion y poda.")
    if args.pedido:
        guardar_pedido(args.pedido, productos, res.soluciones[0])
        print("Pedido guardado en " + args.pedido)


# corre todos los archivos de la carpeta y los compara con fuerza bruta
def modo_prueba(carpeta):
    try:
        pruebas = CarpetaPruebas(carpeta).correr()
    except (ValueError, OSError) as error:
        print("Error en las pruebas: " + str(error))
        return
    pasan = 0
    for prueba in pruebas:
        res = prueba.resultado
        if prueba.esperado is None:
            esperado = "sin fuerza bruta (muy grande); carga valida"
        else:
            esperado = "esperado $" + miles(prueba.esperado)
        if prueba.pasa:
            estado = "PASA "
            pasan += 1
        else:
            estado = "FALLA"
        print(estado + " " + prueba.nombre + ": " + str(len(prueba.productos))
              + " productos | " + esperado + " | obtenido $" + miles(res.ganancia)
              + " | " + str(len(res.soluciones)) + " carga(s) | "
              + miles(res.nodos) + " nodos | " + "{:.3f}".format(res.segundos) + " s")
    print()
    print(str(pasan) + " de " + str(len(pruebas)) + " pruebas pasaron")


def main():
    parser = argparse.ArgumentParser(description="Optimizador de carga de un contenedor")
    parser.add_argument("archivo", nargs="?", help="archivo .txt, .csv o .xlsx con los productos")
    parser.add_argument("--pruebas", action="store_true",
                        help="modo de prueba: corre todos los archivos de la carpeta pruebas/")
    parser.add_argument("--contenedor", choices=["20ft", "40ft"],
                        help="contenedor estandar en lugar del que trae el archivo")
    parser.add_argument("--tiempo", type=float, default=10.0,
                        help="limite de segundos (0 = sin limite)")
    parser.add_argument("--empates", type=int, default=20,
                        help="maximo de cargas empatadas que se guardan")
    parser.add_argument("--verificar", action="store_true",
                        help="compara contra fuerza bruta (solo casos chicos)")
    parser.add_argument("--pedido", help="guarda la carga en un archivo CSV")
    args = parser.parse_args()

    # modo prueba
    if args.pruebas:
        modo_prueba("pruebas")
    elif args.archivo:
        resolver_archivo(args.archivo, args)
    else:
        ruta = input("Nombre del archivo (.txt, .csv o .xlsx): ").strip()
        resolver_archivo(ruta, args)


if __name__ == "__main__":
    main()
