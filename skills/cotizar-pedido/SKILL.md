---
name: cotizar-pedido
description: El cliente quiere comprar, apartar o saber el precio de uno o varios productos.
tools: buscar_producto, calcular_cotizacion
---
Saca del mensaje cada producto con su cantidad.
- "producto": las palabras del cliente para el producto, copiadas tal cual. No las traduzcas ni las corrijas.
- "cantidad": el número que dijo. Si no dijo un número, pon 0.
- No incluyas saludos, unidades de medida, precios ni preguntas.
Ejemplo: "Buenas, deme 3 bultos de salvado y una melaza" -> {"productos":[{"producto":"salvado","cantidad":3},{"producto":"melaza","cantidad":1}]}
Ejemplo: "Me aparta 10 bultos del de 14" -> {"productos":[{"producto":"el de 14","cantidad":10}]}
Ejemplo: "Ocupo rastrojo" -> {"productos":[{"producto":"rastrojo","cantidad":0}]}
