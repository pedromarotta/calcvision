# Auditoría de compras — 7 diciembre 2026

Objetivo: dos TI-84 Plus monocromo ya compradas, demo domingo 13/12. CP1617 recuperado de la conversación ShipBA; no se confirmó dirección ni checkout. No se compró ni contactó vendedores. Búsqueda de memoria semántica no disponible por incompatibilidad de índice; contexto recuperado con búsqueda de sesiones y documentos.

## Recomendación
Primero puente de texto por USB externo y enlace TI en banco; cámara XIAO Sense como extensión, no bloqueo de la demo. Medir ambas TI y validar interfaz antes de soldar internamente. No añadir OLED, PCF8574, otra calculadora o cargadores LiPo a la cesta TI: pertenecen al Plan C de carcasa Casio, no a este montaje.

## Fichas locales consultadas hoy
Candy-Ho HTML de producto, precio publicado y stock; no entrega individual confirmada:
- C3 SuperMini: ARS6567, 409 disponibles. 2 unidades=13134. https://candy-ho.com/producto/placa-desarrollo-esp32-c3-super-mini-wifi-bluetooth/
- Conversor bidireccional 2ch IIC 5V/3.3V: ARS966, 101 disponibles. 3 unidades=2898. Comprobar topología y valores recibidos, no sustituir por RS232 ni unidireccional. https://candy-ho.com/producto/modulo-conversor-de-unidades-logicas-2ch-iic-i2c-5v-3-3v/
- Cable A-miniUSB: ARS3721, 73 disponibles. 2 unidades=7442. El título dice cargador: transmisión de DATOS no confirmada, condición de compra. https://candy-ho.com/producto/cable-usb-a-mini-usb-cargador-camara-celular-mp3-gps-play/
- Kit protoboard+fuente+65 cables MM: ARS14331, 181 disponibles. 1 kit=14331; cables MH/HH y segunda protoboard no incluidos en esa cantidad. https://candy-ho.com/producto/kit-protoboard-fuente-5v-3-3v-65-cables-macho-macho-kit06/
Subtotal parcial de esas cantidades: ARS37805. NO es cesta completa ni checkout; suma incluye cable miniUSB condicionado a datos.
- Política Candy-Ho: despacho24–48h hábiles tras acreditar pago, AMBA1–3 días hábiles estimados, retiro en tienda gratuito seleccionable. No sumar esas políticas como llegada garantizada para el domingo. https://candy-ho.com/envios/

Semak Sense: ficha existe, JSON-LD InStock pero precio99999999 y texto de carrito genérico sin stock. No tratar esa combinación como stock físico ni precio comercial confirmado. https://semakiot.com/productos/xiao-esp32-s3-sense/

Para variante autónoma/Plan C, no imprescindibles para prueba TI-USB:
- TodoPila LP303450500mAh: A pedido,48hs hábiles, no inventario inmediato. https://todopila.com.ar/especiales/baterias-litio-polimero-lipo/bateria-litio-polimero-lp303450-3-7v-500mah-3x34x50mm-me1236
- UNO TP4056 protegido: precio1270 y InStock en datos de producto. No sumar automáticamente a XIAO, que integra cargador; validar protección y corriente para batería específica. https://www.unoelectro.com.ar/productos/modulo-tp4056-bateria-litio-proteccion-tipo-c-unoelectro/
- TodoMicro MT3608: precio2901.60 e InStock. Solo elevador; NO reemplaza buck-boost4AAA→5V. https://www.todomicro.com.ar/226-fuente-step-up-mt3608-arduino.html
- TodoMicro OLED SSD1306: ficha En Stock, precio web7616.70 y lista8189.99; variante Casio solamente. https://www.todomicro.com.ar/806-display-oled-blanco-interfaz-i2c.html

## Pendientes de compra/verificación
- Tres pigtails/fichas2.5mm TRS3contactos y cable3conductores: crítico común con/sin cámara. Alternativa cable TI existente partido solo si se identifica y autoriza. Ficha anterior ML requiere verificación de cuenta hoy: https://www.mercadolibre.com.ar/ficha-mini-plug-25mm-stereo-bakelita-soldar-sp113a-x-2-htec/up/MLAU2350721800
- Tres USB-C de DATOS; adaptador/hubUSB-A si hace falta; powerbank disponible y probado o fuenteUSB de banco. Disponibilidad/precio/plazo actuales no verificados.
- Resistencias100R/1k/4k7/10k, capacitores100nF/10uF/bulk según pruebas; cablefino señales y cable alimentación, MH/HH, Kapton y termocontraíble. Kit de 525 resistencias Candy-Ho a ARS65.249; demasiado grande para esta BOM, no presupuestado. Cotizar valores individuales.
- Multímetro, soldador220V punta fina, estaño, flux, malla, pinza, T6 largo y PH0/púas; verificar inventario, no dar por propio. Estado y entrega actuales pendientes.
- PilasAAA para dos TI y repuestos; soporte externo aislante para placas.
- XIAO exacto debe incluir placaSense/cámara y antena. S3 sinSense no incluye cámara; C3SuperMini requiere adaptación firmware, no reemplazo binario delS3.
- TPS63070/equivalente interno compatible y encaje mecánico: no oferta local validada en esta auditoría. USB externo elimina este bloqueo para prueba funcional, no cumple montaje todo-interno.
- Firmware, modeloAPI/backend y prueba real del enlace continúan requisitos además de recibir las piezas.

## Bloqueos de verificación
No herramienta browser disponible en el catálogo de este turno. ML redirige a verificación de cuenta, por lo que NO se reconfirmaron ETA ni stock de accesoriosML. No se cambió de cuenta ni se intentó evadir esa verificación. Las ofertas históricas del2/12 no se presentan como precios/plazos actuales. No hay total cerrado ni garantía de llegada paraCP1617.
