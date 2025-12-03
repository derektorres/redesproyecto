#Importamos Flask y sus utilidades para crear el servidor web
from flask import Flask, render_template, request, jsonify
#Importamos nuestros modulos personalizados
from utilities import logic
from utilities import connection

#Inicializamos la aplicacion Flask
app = Flask(__name__)

#Al iniciar este script arrancamos inmediatamente el servidor TCP en segundo plano
connection.iniciar_servidor_tcp()

#---RUTA PRINCIPAL---
@app.route('/')
def index():
    #Renderizamos el HTML index.html
    #Pasamos variables destino y puerto para mostrarlas en la web
    return render_template('index.html', destino=connection.DESTINO_IP, puerto=connection.TCP_PORT)

#---RUTA PARA RECIBIR DATOS DEL FRONTEND---
@app.route('/enviar', methods=['POST'])
def enviar():
    #Variable para guardar el mensaje final a enviar
    msg_to_send = ""

    #El usuario subió una imagen
    #Verificamos si file esta en los archivos de la peticiin y no esta vacio
    if 'file' in request.files and request.files['file'].filename != '':
        #Llamamos a logic.py para que convierta el archivo a Base64
        msg_to_send = logic.procesar_imagen_flask(request.files['file'])
    
    #El usuario envió texto
    #Verificamos si 'msg' está en los datos del formulario
    elif 'msg' in request.form:
        #Asignamos el texto directamente
        msg_to_send = request.form['msg']

    #Si tenemos algo para enviar
    if msg_to_send:
        #Llamamos a connection.py para enviarlo por TCP
        exito, error = connection.enviar_mensaje_tcp(msg_to_send)
        
        #Si se envi bien, respondemos JSON OK
        if exito:
            return jsonify({"status": "ok"})
        #Si fallo respondemos error
        else:
            return jsonify({"status": "error", "error": error})

    #si no habia ni texto ni imagen respondemos "empty"
    return jsonify({"status": "empty"})

#---RUTA PARA QUE EL FRONTEND PIDA NUEVOS MENSAJES---
@app.route('/obtener_mensajes')
def obtener():
    #Pedimos a connection.py la lista de mensajes ya limpia y procesada
    data = connection.obtener_mensajes_limpios()
    #Devolvemos eso como JSON al navegador
    return jsonify({"mensajes": data})

#---PUNTO DE ENTRADA PRINCIPAL---
if __name__ == "__main__":
    #Imprimimos mensaje de inicio
    print("🚀 Interfaz Web iniciada en puerto 5000")
    #Arrancamos Flask en el puerto 5000, accesible desde cualquier IP (0.0.0.0)
    app.run(host="0.0.0.0", port=5000, debug=True, use_reloader=False)