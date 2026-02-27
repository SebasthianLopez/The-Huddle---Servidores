import socket   # para crear conexiones de red
import select   # para vigilar multiples conexiones a la vez
import sys      # para cerrar el programa

HOST = '0.0.0.0'  # acepta conexiones de cualquier red
PORT = 55555      # tiene que coincidir con el del cliente

# creo el socket servidor con protocolo TCP
server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

# para poder reutilizar el puerto si reinicio el servidor rapido
server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)

try:
    server_socket.bind((HOST, PORT)) # ato el socket a la direccion y puerto
except OSError:
    print(f"[!] El puerto {PORT} está ocupado. Espera unos segundos o cambia el puerto.")
    sys.exit()

server_socket.listen() # pongo el servidor a escuchar conexiones
print(f"[*] Servidor escuchando en {HOST}:{PORT}")
print("[*] Presiona Ctrl+C para apagar el servidor.")

lista_sockets = [server_socket] # todos los sockets, lo usa select
clientes = []                   # solo clientes, lo uso para el broadcast

def broadcast(mensaje, remitente_socket):
    # mando el mensaje a todos menos al que lo envio
    for cliente in clientes:
        if cliente != remitente_socket:
            try:
                cliente.send(mensaje)
            except:
                # si falla el envio lo elimino de la lista
                cliente.close()
                if cliente in clientes:
                    clientes.remove(cliente)

def apagar_servidor():
    print("\n\n[!] Apagando servidor...")
    for sock in lista_sockets:
        sock.close()
    print("[*] Servidor apagado correctamente. Cambio y fuera.")

try:
    while True:
        # select me dice que sockets tienen actividad
        # el 1.0 es para que no se congele y pueda detectar el Ctrl+C
        read_sockets, _, exception_sockets = select.select(lista_sockets, [], lista_sockets, 1.0)

        for sock in read_sockets:

            if sock == server_socket:
                # alguien nuevo se quiere conectar
                client_socket, client_address = server_socket.accept()
                lista_sockets.append(client_socket)
                clientes.append(client_socket)
                print(f"[+] Nueva conexión desde: {client_address}")
                broadcast(f"Alguien se ha unido al chat desde {client_address}\n".encode('utf-8'), client_socket)

            else:
                try:
                    mensaje = sock.recv(1024) # recibo el mensaje

                    if mensaje:
                        print(f"Mensaje: {mensaje.decode('utf-8').strip()}")
                        broadcast(mensaje, sock) # lo reenvio a todos los demas
                    else:
                        # bytes vacios = el cliente se desconecto voluntariamente
                        if sock in lista_sockets: lista_sockets.remove(sock)
                        if sock in clientes: clientes.remove(sock)
                        broadcast("Un usuario se ha desconectado.\n".encode('utf-8'), sock)
                        sock.close()
                        print("[-] Cliente desconectado voluntariamente")
                except:
                    # error de red, lo elimino para que no rompa el servidor
                    if sock in lista_sockets: lista_sockets.remove(sock)
                    if sock in clientes: clientes.remove(sock)
                    sock.close()
                    continue

except KeyboardInterrupt:
    apagar_servidor()
    sys.exit()