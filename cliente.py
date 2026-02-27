import socket       # para crear la conexion con el servidor
import threading    # para hacer dos cosas a la vez
import sys          # para cerrar el programa completo
import time         # para hacer pausas

HOST = '127.0.0.1'  # direccion de mi propia pc
PORT = 55555        # tiene que ser el mismo que el del servidor

# variable compartida entre los dos hilos
# True = conectado, False = desconectado
conectado = False

def recibir_mensajes(sock):
    global conectado # uso la variable de afuera, no creo una nueva

    while conectado:
        try:
            mensaje = sock.recv(1024) # espero hasta que llegue algo

            if mensaje:
                print(mensaje.decode('utf-8')) # convierto bytes a texto y muestro
            else:
                # bytes vacios = el servidor se cerro
                print("\n[!] El servidor cerró la conexión.")
                conectado = False
                sock.close()
                break
        except:
            if conectado:
                print("\n[!] Error de conexión recibiendo datos.")
                conectado = False
            break

def ciclo_principal():
    global conectado

    print(f"[*] Buscando servidor en {HOST}:{PORT}...")

    while True: # si me desconecto, vuelvo a intentar en vez de cerrarme

        # FASE A: intentar conectarme
        while not conectado:
            try:
                client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM) # creo el socket
                client_socket.connect((HOST, PORT)) # intento conectarme

                conectado = True
                print(f"\n[*] ¡Conectado! Escribe tus mensajes:")

                # arranco el segundo hilo para escuchar mensajes mientras escribo
                hilo = threading.Thread(target=recibir_mensajes, args=(client_socket,))
                hilo.daemon = True # si el programa se cierra, este hilo muere tambien
                hilo.start()

            except ConnectionRefusedError:
                print(f"[!] No encuentro al servidor. Reintentando en 5 seg...", end='\r')
                time.sleep(5)
            except Exception as e:
                print(f"[!] Error: {e}. Reintentando...")
                time.sleep(5)

        # FASE B: chatear
        while conectado:
            try:
                msg = input() # espero a que escriba algo

                if not conectado: # puede haberse caido mientras escribia
                    print("[!] Mensaje no enviado: Sin conexión. Presiona Enter para reconectar.")
                    break

                if msg.lower() == 'salir':
                    conectado = False
                    client_socket.close()
                    print("[*] Saliendo...")
                    sys.exit()

                client_socket.send(msg.encode('utf-8')) # convierto texto a bytes y envio

            except OSError:
                print("[!] Error al enviar. Posiblemente el servidor cayó.")
                conectado = False
                client_socket.close()
            except KeyboardInterrupt:
                print("\n[*] Saliendo...")
                client_socket.close()
                sys.exit()

if __name__ == "__main__":
    ciclo_principal()