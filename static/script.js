//Variable global para recordar cuantos mensajes ya hemos dibujado en pantalla
let mensajesCargados = 0;

//---FUNCION ENVIAR TEXTO---
async function enviarTexto() {
    //Obtenemos el elemento input del HTML
    let input = document.getElementById("mensajeInput");
    //Obtenemos su valor y quitamos espacios extra 
    let texto = input.value.trim();
    //Si esta vacio, no hacemos nada
    if(!texto) return;

    //Creamos un objeto FormData para enviar datos como formulario
    let formData = new FormData();
    //Agregamos el campo msg con el texto app.py espera 
    formData.append("msg", texto); 

    //Llamamos a la funcion auxiliar para enviar al servidor
    await enviarAlBackend(formData);
    //Limpiamos el input despues de enviar
    input.value = ""; 
}

//---FUNCION ENVIAR IMAGEN---
async function subirImagen() {
    //Obtenemos el input de archivo
    let fileInput = document.getElementById('fileInput');
    //Sacamos el primer archivo seleccionado
    let archivo = fileInput.files[0];
    
    //Si existe un archivo seleccionado
    if (archivo) {
        //Creamos FormData
        let formData = new FormData();
        //Agregamos el archivo con la clave 'file' 
        formData.append("file", archivo); 
        
        //Enviamos al servidor
        await enviarAlBackend(formData);
    }
    //Reseteamos el input para permitir subir la misma foto de nuevo si se desea
    fileInput.value = ""; 
}

//---FUNCION PETICION FETCH---
async function enviarAlBackend(formData) {
    try {
        //Hacemos una peticion POST a la ruta /enviar de Flask
        await fetch('/enviar', {
            method: 'POST',
            body: formData //El navegador configura automaticamente los headers multipart
        });
    } catch (e) { 
        //Si falla la red mostramos error en consola
        console.error("Error enviando:", e); 
    }
}

//Detectar tecla Enter en el input de texto
function handleEnter(e) { 
    if(e.key === 'Enter') enviarTexto(); 
}

//---FUNCIÓN RECIBIR Y MOSTRAR---
async function actualizarChat() {
    try {
        //Pedimos la lista de mensajes al servidor GET /obtener_mensajes
        let response = await fetch('/obtener_mensajes');
        //Convertimos la respuesta a JSON
        let data = await response.json();
        //Obtenemos el div del chat
        let chatBox = document.getElementById("chat-box");
        
        //Si la cantidad de mensajes recibidos es igual a la que ya tenemos, no hacemos nada
        if (data.mensajes.length <= mensajesCargados) return;

        //Si es la primera carga y hay mensajes, borramos el Conectando...
        if (mensajesCargados === 0 && data.mensajes.length > 0) {
            chatBox.innerHTML = "";
        }

        //Filtramos solo los mensajes nuevos desde el indice mensajesCargados en adelante
        let nuevos = data.mensajes.slice(mensajesCargados);
        
        //Recorremos cada mensaje nuevo
        nuevos.forEach(msg => {
            //msg es el objeto que viene de logic.py { header, body, is_image, is_self }
            
            //Creamos un div nuevo
            let div = document.createElement("div");
            div.className = "msg"; 
        
            //Si el mensaje es propio le añadimos la clase CSS 'propio' burbuja azul
            if (msg.is_self) {
                div.classList.add("propio");
            }

            //Preparamos el HTML de la cabecera Fecha e IP en negrita
            let htmlHeader = `<strong class="meta">${msg.header}</strong><br>`;

            //Verificamos si Python nos dijo que es una imagen
            if (msg.is_image) {
                //Insertamos la imagen usando el string Base64 que viene en msg.body
                div.innerHTML = `${htmlHeader}<img src="${msg.body}" class="chat-img">`;
            } else {
                //Si es texto primero ponemos el header con innerHTML
                div.innerHTML = htmlHeader; 
                //Luego creamos un nodo de texto para el mensaje (seguridad contra XSS)
                let textoNodo = document.createTextNode(msg.body);
                //Añadimos el texto al div
                div.appendChild(textoNodo);
            }

            //Añadimos el mensaje al chat
            chatBox.appendChild(div);
        });

        //Actualizamos el contador de mensajes cargados
        mensajesCargados = data.mensajes.length;
        //Movemos el scroll hacia abajo automaticamente
        chatBox.scrollTop = chatBox.scrollHeight;

    } catch(e) { 
        console.error("Error actualizando chat:", e); 
    }
}

//Ejecutamos actualizarChat cada 1000ms o 1 segundo
setInterval(actualizarChat, 1000);