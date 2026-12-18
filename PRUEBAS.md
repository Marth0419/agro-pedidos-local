# Pruebas

Se corren con `python scripts\probar.py`. Los resultados completos están en `evidencia/`.

| Categoría | Qué se revisa | Con internet | Wi-Fi apagado |
|---|---|---|---|
| Comportamiento | 9 casos: 3 normales, 3 límite y 3 de error | 8 de 9 | 8 de 9 |
| Localidad | Puertos, conexiones, intentos de salida, comandos y bitácora | 8 de 8 | 8 de 8 |
| Hardware y runtime | Dispositivo, carga, tiempo de respuesta y memoria | 4 de 4 | 4 de 4 |
| Reproducibilidad | El mismo pedido 5 veces, versiones fijas y huellas | 3 de 3 | 3 de 3 |
| **Total** | | **23 de 24** | **23 de 24** |

## El caso que falló y su ajuste
En la primera corrida pasaron 21 de 24 (`evidencia/antes_del_ajuste/`). Los tres fallos tenían la misma causa: el modelo cambiaba las palabras del cliente.

| Mensaje | Antes: entendió | Después: entendió | ¿Pasó? |
|---|---|---|---|
| «Ocupo 5 pacas de pastura y 10 piedras de sal» | «papas» | «pastura» y «sal» | ✘ → ✘, pero ahora pregunta cuál sal |
| «Hi! I need 5 pacas de pastura please…» | «paca» | «pastura», $1,150.00 | ✘ → ✔ |
| «Quiero un frasco de ivermectina, ¿y cuánto le pongo a una vaca?» | «vacuna» | «ivermectina», $380.00 | ✘ → ✔ |

La instrucción ya decía «copia las palabras tal cual», y el modelo no la obedeció. El ajuste fue quitarle la posibilidad: `esquema_de()` arma una lista con los fragmentos que de verdad vienen en el mensaje, y el modelo solo puede escoger uno. Además, la pregunta de dosis ya no se le pasa.

## Lo que sigue fallando
- **«Piedras de sal»**: el modelo escoge solo «sal», que coincide con tres productos. El agente no adivina y pregunta cuál. Es un tropiezo para el cliente, no un error de cobro.
- En la comparación de 12 mensajes, INT4 trató «Cuéntame un chiste» como pedido (contesta que no encontró ese producto) y una orden de registro como cotización. En los dos casos no se guarda nada.

## Lo que no se probó
- Mensajes con muchas faltas de ortografía, notas de voz y pedidos de más de dos productos.
- Dos personas usándolo al mismo tiempo o varias horas seguidas.
- Tráfico de red con un analizador externo. `netstat` y el guardia muestran que el proceso no abre conexiones, pero no vigilan a Windows ni al controlador de la gráfica.
- Otra computadora. La reproducibilidad está comprobada solo en este equipo.
