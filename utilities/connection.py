#Importamos la libreria de sockets para la comunicacion TCP
import socket
#Importamos threading para poder escuchar mensajes sin congelar el programa
import threading
#Importamos nuestro archivo de logica para la subida de imagenes
from utilities import logic

#---CONFIGURACION DE RED---
TCP_IP = "0.0.0.0"       #Escuchar en todas las interfaces de red disponibles
TCP_PORT = 6000          #Puerto donde escucharemos 
DESTINO_IP = "127.0.0.1" #IP a donde enviaremos mensajes 
BUFFER_SIZE = 1048576    #Tamaño del buffer 1 MB 


#Lista donde guardaremos todos los mensajes recibidos y enviados
mensajes_raw = []

#Funcion para arrancar el servidor
def iniciar_servidor_tcp():
    #Creamos un hilo que ejecutara la función _loop_recepcion
    #daemon=True significa que el hilo morira si se cierra el programa 
    hilo = threading.Thread(target=_loop_recepcion, daemon=True)
    #Se Inicia el hilo
    hilo.start()
    #Avisamos en consola que el servidor arranco
    print(f"📡 Servidor TCP escuchando en puerto {TCP_PORT}")


#Funcion que escucha conexiones
def _loop_recepcion():
    #Creamos el socket IPv4 AF_INET y TCP SOCK_STREAM
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    
    #Configuración para poder reutilizar el puerto si reiniciamos el script
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    
    
    server.bind((TCP_IP, TCP_PORT))
    
    #Ponemos el socket en modo escucha con 5 segundos de espera
    server.listen(5)

    #Bucle infinito para aceptar conexiones constantemente
    while True:
        try:
            #Aceptamos una conexion entrante. 
            #client es el socket del cliente add es su IP y puerto
            client, addr = server.accept()
            
            #Recibimos los datos 
            data = client.recv(BUFFER_SIZE)
            
            #Si hay datos
            if data:
                #Decodificamos los bytes a texto UTF-8
                texto = data.decode('utf-8')
                
                #Usamos logic.py para crear el string formateado con fecha e IP
                msg_formateado = logic.crear_mensaje_log(addr[0], texto)
                
                #Guardamos ese mensaje en nuestra lista global
                mensajes_raw.append(msg_formateado)
                
                #Imprimimos en consola solo los primeros 50 caracteres 
                print(f"Recibido: {msg_formateado[:50]}...")
            
            #Cerramos la conexion con ese cliente específico
            client.close()
            
        except Exception as e:
            #Si hay error en el servidor lo imprimimos y rompemos el bucle
            print(f"Error TCP Server: {e}")
            break

#Funcion para enviar un mensaje a otra computadora
def enviar_mensaje_tcp(mensaje_str):
    try:
        #Creamos un nuevo socket para actuar como cliente
        cliente = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        
        #Nos conectamos a la IP destino y al puerto 6000
        cliente.connect((DESTINO_IP, TCP_PORT))
        
        #Enviamos todo el mensaje codificado en UTF-8
        cliente.sendall(mensaje_str.encode('utf-8'))
        
        #Cerramos la conexión
        cliente.close()

        #Usamos logic.py para formatear nuestro propio mensaje como "[TÚ]"
        msg_propio = logic.crear_mensaje_log("[TÚ]", mensaje_str)
        
        #Lo agregamos a la lista para verlo en nuestra pantalla también
        mensajes_raw.append(msg_propio)
        
        #Retornamos Tru y un mensaje vacio de error
        return True, ""
        
    except Exception as e:
        #Si falla retornamos False y el error
        return False, str(e)

#Funcion para obtener los mensajes listos para el frontend
def obtener_mensajes_limpios():
    #Llamamos a logic.py pasandole la lista cruda para que nos devuelva JSON
    return logic.preparar_historial_para_json(mensajes_raw)