# EC: entrega y retiro, verificación 8dic2026 15:45–15:49 ART

No compra, pago, registro, contacto externo ni modificación MercadoLibre. t14 reutilizada sin foco; t13 checkout ML preservado.

## Estado real
Al abrir https://www.electrocomponentes.com/Cart apareció **“AÚN NO HAY ITEMS EN EL CARRITO!”**. El carrito huésped anterior no persistió; por eso NO era correcto seguir afirmando que cuatro artículos seguían allí sin revalidación. Se restauraron los cuatro códigos originales, uno por uno y cantidad1, sin agregar otros productos. Verificado finalmente: POLYMFR075 $711, MULZ5UM0,47 $140, ELE47X25-105 $67, EXP.SFAZ.5070 $464; cuatro inputsquantity=1; subtotal/total **$1382**, descuentos0. Precios fichas indican IVA INCLUIDO. Los cuatro productos muestran **En Stock**, sin desglose por local ni fecha de preparación.

## Qué muestra realmente el sitio
Ficha POLYMFR075: **“Retiro en Sucursal: GRATIS!”** y **“Retiro en Sucursal de Correo”**. Tiene calculador real PostalCode + Calcular, no exige login. Se introdujo **1112** y pulsó Calcular. Resultado DOM `.result-envio`: **“Retirar en local” / “Gastos por Retirar en Sucursal: $0”**. No devolvió tarifa de correo/moto, fecha de entrega ni selección de sucursal específica. No interpretar $0 como envío gratuito a domicilio: es retiro.

Página oficial puntos/Envíos y footer: **Casa Central Solís225 CABA, lunes a viernes9–18; Suc.Liniers Cosquín77 CABA, lunes a viernes9–18**. No plazo de preparación ni stock particular de esos cuatro códigos por sucursal. No garantía retiro hoy ni antes10; hoy8dic feriado nacional y no hay excepción festiva publicada observada.

Carrito permite **CONTINUAR SIN REGISTRARTE**, texto **“Ingresá tu email y código postal para iniciar la compra”**. Campos visibles requeridos: email, provincia, localidad, CP. Alternativa usuario/registro. Por tanto **NO hace falta afirmar que crear cuenta es obligatorio**. No se envió email ni identidad a EC: no inventé datos para avanzar. Sí se inspeccionó el control Continuar sin completar identidad para verificar validaciones, sin generar pedido.

## FAQ/condiciones, fuentes exactas
https://www.electrocomponentes.com/tienda/preguntas-frecuentes no publica un SLA de retiro; dirige consultas a departamentos.
https://www.electrocomponentes.com/tienda/envios recupera horarios/locales, no tarifa ni fecha CP1112.
https://www.electrocomponentes.com/tienda/condiciones dice: **“la recepción de un pedido ... no constituye aceptación del mismo”**; **“salvo disposición en contrario ... entrega ... en las sucursales y/o depósito de EC”**; **“Los plazos de entrega son estimados, y podrán ser modificados ... en función a la disponibilidad”**. Condiciones generales dicen precio sin impuestos y transporte noincluido, pero las fichas/carrito actuales muestran explícitamenteIVAincluido: prevalece evidencia transaccional de1382 para esta selección, no sumarIVAotra vez por el texto genérico.

## Bloqueo preciso, no genérico “hay que llamar”
Sitio permite acreditar **4productos disponibles globalmente + retiro$0 + horarios de amboslocales**, pero NO acredita **qué sucursal los tiene preparados, cuándo, ni precio/fecha envíoCP1112**. Para inspeccionar etapa Envío y Pago hay gate de email/provincia/localidad/CP como huésped; faltaría autorización/dato de email para enviarlo si se exige ese paso. No se creó cuenta ni pedido. No hay evidencia para prometer llegada≤10 ni afirmar que contactarlos sea la única vía: primero puede completarse checkout huésped con datos autorizados sin finalizar compra; si esa etapa tampoco da fecha/stock por local, recién hace falta confirmación comercial.

Validación guest pulsandoContinuar camposvacíos: **“Email es obligatorio” / “El campo Código Postal es obligatorio.” / “Falta seleccionar Localidad”**. No navegación/pedido. Confirma gate, no loginobligatorio. Carrito reconstruido4×1$1382 luego preservado; t14 se reutilizó para inspección ML urgente solicitada15:47.
