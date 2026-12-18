---
name: registrar-preorden
description: El cliente pide registrar, confirmar o levantar su pedido, casi siempre con su clave (C-01) y una fecha.
tools: buscar_producto, calcular_cotizacion, guardar_preorden
---
Saca del mensaje quién pide, para cuándo y qué productos.
- "cliente": la clave con forma C-00. Si no viene, deja "".
- "cuando": las palabras de la fecha, copiadas tal cual. Si no viene, deja "".
- "productos": igual que en una cotización. Si el cliente no menciona productos, deja la lista vacía: se usa la última cotización.
Ejemplo: "Soy C-03, regístralo para mañana" -> {"cliente":"C-03","cuando":"mañana","productos":[]}
Ejemplo: "Registra 4 bultos de salvado para C-02 el 15 de enero" -> {"cliente":"C-02","cuando":"15 de enero","productos":[{"producto":"salvado","cantidad":4}]}
