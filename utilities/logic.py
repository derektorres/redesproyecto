#Importamos la libreria base64 para convertir imágenes binarias a texto
import base64
#Importamos datetime para obtener la hora actual 
import datetime

#Definimos una constante marker para identificar cuando un mensaje es una imagen
MARKER_IMG = "IMG_MARKER:"

#Funcion para procesar la imagen que viene desde Flask
def procesar_imagen_flask(file_storage):
    """Convierte el archivo subido a un string Base64"""
    try:
        #Leemos todos los bytes del archivo subido
        img_bytes = file_storage.read()
        
        #Codificamos esos bytes a Base64 y lo convertimos a string 
        b64_string = base64.b64encode(img_bytes).decode('utf-8')
        
        #Obtenemos el nombre del archivo y lo pasamos a minusculas
        filename = file_storage.filename.lower()
        
        #Definimos MIME por defecto
        mime = "image/png"
        
        #Si termina en jpg o jpeg, cambiamos el tipo MIME
        if filename.endswith(('.jpg', '.jpeg')):
            mime = "image/jpeg"
        #Si termina en gif, cambiamos el tipo MIME
        elif filename.endswith('.gif'):
            mime = "image/gif"
            
        #Retornamos el string final con el marcador el tipo de dato y la imagen codificada
        return f"{MARKER_IMG}data:{mime};base64,{b64_string}"
    
    #Si ocurre un error
    except Exception as e:
        #Imprimimos el error en consola para depurar
        print(f"Error lógica imagen: {e}")
        #Retornamos None para indicar fallo
        return None

#Función para formatear el texto crudo que guardaremos en la lista
def crear_mensaje_log(ip, contenido):
    #Obtenemos la hora actual en formato hora minuto segunfo
    timestamp = datetime.datetime.now().strftime("%H:%M:%S")
    #Devolvemos el string formateado Hora De IP Mensaje
    return f"[{timestamp}] De {ip}: {contenido}"

#Función para limpiar los datos antes de enviarlos al frontend HTML/JS
def preparar_historial_para_json(lista_mensajes_raw):
    #Creamos una lista vacia para guardar los diccionarios limpios
    datos = []
    
    #Recorremos cada mensaje crudo de la lista original
    for raw in lista_mensajes_raw:
        try:
            #Separamos el string en 2 partes usando ":" como separador 
            #Esto separa "Hora De IP" del "Contenido real"
            parts = raw.split(": ", 1)
            
            #La parte 0 es la cabecera Fecha + IP Le agregamos los dos puntos al final
            cabecera = parts[0] + ":"
            
            #La parte 1 es el mensaje Si no existe  asignamos string vacío.
            body = parts[1] if len(parts) > 1 else ""

            #Verificamos si el mensaje es nuestro 
            es_propio = "[TÚ]" in cabecera
            
            #Por defecto asumimos que no es imagen
            es_imagen = False
            
            #Si el cuerpo del mensaje empieza con nuestro marcador de imagen
            if body.startswith(MARKER_IMG):
                #Marcamos que si es imagen
                es_imagen = True
                #Borramos el marcador para dejar solo los datos de la imagen
                body = body.replace(MARKER_IMG, "") 

            #Agregamos un diccionario estructurado a la lista final
            datos.append({
                "header": cabecera,  #Quien y cuando
                "body": body,        #El mensaje o el codigo base64
                "is_image": es_imagen, #Booleano: Es foto?
                "is_self": es_propio   #Booleano: Fui yo?
            })
        except:
            #Si falla algo en este mensaje lo ignoramos y seguimos con el siguiente
            continue
            
    #Devolvemos la lista limpia
    return datos