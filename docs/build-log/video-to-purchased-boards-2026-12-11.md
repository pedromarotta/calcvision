# Del video a LAS DOS placas compradas — 11 diciembre 2026

Complementa, sin reemplazar, wiring-software-review-2026-12-11.md y las capturas originales de video-internals-2026-12-11/. No se modificó firmware, ni se conectó/energizó hardware. Diagrama: video-to-purchased-boards-2026-12-11.html.

**Estados:** CONFIRMADO = función/conexión lógica comprobada en archivos locales o visible en imagen; CONDICIONAL = requiere identificar y verificar hardware real; BLOQUEADO = falta dato esencial. Confirmación lógica NO equivale a autorización eléctrica para soldar.

## 1. Correspondencia completa, no copiar etiquetas XIAO

| Cable/función del video | C3 SuperMini comprado | ESP32-CAM clásico comprado | Estado |
|---|---|---|---|
| Línea TI tip, extremo puntiagudo de plug TRS 2,5 mm | GPIO4 numérico → canal A de interfaz bidireccional open-drain → tip | GPIO13 numérico → canal A → tip | CONFIRMADO en firmware; conexión física CONDICIONAL a interfaz validada |
| Línea TI ring, banda metálica central del plug | GPIO5 → canal B → ring | GPIO14 → canal B → ring | CONFIRMADO en firmware; conexión física CONDICIONAL |
| Referencia TI sleeve, cuerpo/base del plug | GND SuperMini + GND interfaz → sleeve | GND CAM + GND interfaz → sleeve | CONFIRMADO como topología; identificar punto real por continuidad |
| Alimentación de placa mostrada desde contactos internos TI | NO copiar. Primer banco: USB propio del SuperMini | NO copiar. Primer banco: USB del CAM-MB que alimenta CAM compatible | USB de banco CONDICIONAL a placa identificada; batería interna BLOQUEADA |
| Cable rojo a pad TI marcado + en diagrama ajeno | Ninguna conexión aprobada al SuperMini | Ninguna conexión aprobada al CAM | BLOQUEADO; batería TI no es salida regulada 3V3/5V |
| Cable negro del diagrama a pad grande inferior izquierdo | Su función propuesta es masa; no usar por posición sin medir | Igual | Pad físico BLOQUEADO en calculadora de Pedro |
| Cable verde a punto superior derecho en diagrama ajeno | No traducir automáticamente a GND: primero medir | Igual | Función exacta BLOQUEADA; no deducir del color |
| Cámara / flex | Sin cámara en este puerto de texto; no cablear OV2640 a GPIO4/5 | OV2640 por conector flex de CAM, no cables TI | CONFIRMADO diseño, funcionamiento CONDICIONAL |
| Antena externa del montaje ChromaLock / XIAO | Usar antena de la variante real; no cable soldado a GPIO | Igual; revisar variante y selección de antena si tiene IPEX | CONDICIONAL; no asumir conector ni resistencia selectora en clones |
| Programador USB/UART | USB nativo SuperMini; BOOT normalmente GPIO9 | CAM-MB desmontable; UART GPIO1/3, descarga GPIO0 bajo al reset | CONDICIONAL a versión CAM-MB y arranque real |

El diagrama fallback-repo-linked-diagram.jpeg muestra un **Seeed XIAO ESP32C3**, con trazos naranja→D0, celeste→D1, verde→D2, rojo→VUSB y negro→GND. Esos cinco extremos de XIAO se distinguen visualmente; eso NO prueba qué nodo TI toca cada trazo ni su seguridad. No es el SuperMini comprado, no representa un ESP32-CAM y no se trasladan D0/D1/D2 por nombre. La revisión local del repo ivan-grebe describe S3 Sense y D0 tip/D2 ring: esa documentación tampoco resuelve una discrepancia de tres trazos del diagrama C3. Solo la función eléctrica medida permite la traducción de la tabla.

## 2. Qué prueban realmente las capturas internas

- bug-15m15-top-jack-soldering.png: el soldador toca región superior derecha junto al jack; mano y escala impiden identificar inequívocamente pata/pad. NO prueba tip/ring/sleeve.
- chromalock-03m05-link-port-closeup.png: región del puerto visible, pero el jack está parcialmente pixelado; se ven pads cercanos y componentes, sin continuidad ni rótulos tip/ring verificables. No asignar coordenadas como identidades eléctricas.
- fallback-repo-linked-diagram.jpeg: fotografía/diagrama de otra PCB (serigrafía GECKO y TI-84 Plus). Los trazos son orientación visual, no medición. Dos contactos inferiores muestran +/− impresos, pero su tensión/corriente y topología bajo carga no están verificadas aquí.
- bug-14m47.206-battery-pad-soldering.png: soldadura en contacto inferior; polaridad exacta oculta en este frame. bug-14m50 y bug-15m30 permiten seguir recorrido físico, no nivel eléctrico.
- chromalock-02m30: se lee TI-84 Plus Silver Edition; no asumir idéntica revisión interna a TI-84 Plus estándar. Las capturas de cierre y holgura documentan el montaje del autor, no el de las placas compradas.

### Método preciso para identificar los pads del jack de Pedro

1. Retirar alimentación de calculadora (principales y respaldo según procedimiento del modelo), desconectar USB, ESP y cualquier interfaz. No medir resistencia sobre equipo energizado. Respetar precauciones ESD y descarga.
2. Usar plug TRS 2,5 mm conocido, preferentemente cable suelto/breakout. Con cable fuera, mapear cada conductor a **tip/ring/sleeve metálicos** mediante ohmímetro; registrar resistencia y colores, sin usar color como evidencia.
3. Insertar completamente plug en jack de TI. Con punta fina medir desde cada conductor confirmado hacia cada pata/pad accesible del jack, sin puentear pads adyacentes. Registrar matriz de resistencias, no solo pitido. Una conexión directa debe ser comparable a puntas+cable; resistencias a través de circuitos/pullups no identifican un contacto directo.
4. Repetir retirando y reinsertando plug. Un jack puede tener patas **conmutadas normalmente cerradas**: sin plug dos contactos pueden parecer el mismo nodo, pero al insertarlo se abren. Elegir exclusivamente pads que mantengan continuidad directa con el metal correcto **con plug completamente insertado**. Una pata de detección o soporte no es línea TI por su ubicación.
5. Fotografiar ambas caras y marcar T/R/S en imagen de ESA revisión. Verificar que cada candidato no tenga cortocircuito directo no esperado a las otras líneas. Mantener el mapeo separado de la futura medida de voltaje.
6. Solo después, con ESP/interfaz aún desconectados, hacer mediciones de tensión TI tip–sleeve y ring–sleeve en reposo con multímetro adecuado. Corriente/pullup y pulsos requieren caracterización adicional; no usar modo resistencia con TI energizada.

**Bloqueo concreto:** faltan foto trasera/modelo/revisión de Pedro, fotos macro nítidas de ambas caras del jack/PCB con orientación, y matriz de continuidad con plug insertado/retirado. Hasta entonces no existe pad interno T/R/S autorizado. **Se puede evitar todo ese bloqueo usando el cable/plug externo**, pero NO se evita la validación eléctrica de la interfaz.

## 3. Interfaz comprada: qué queda pendiente

Son dos canales bidireccionales de comportamiento open-drain, nunca salidas push-pull. Lado ESP: referencia 3V3 apropiada de la placa; lado TI: referencia compatible con su rail/pullups medidos. No asignar todavía HV/LV ni H1/L1 concretos: faltan fotos de ambas caras, esquema/transistor/resistencias del módulo y mediciones de TI. No alimentar HV ciegamente a 5V ni al pack de cuatro AAA. La serigrafía “5V/3.3V I2C” no demuestra compatibilidad con TI DBUS ni timing.

Verificar además pullups integrados, carga, capacidad de hundir corriente, nivel alto/bajo, ambos sentidos y backfeed cuando TI o ESP está apagado. Unir GND no autoriza a unir los positivos. Confirmar canales A/B por continuidad, mantener asignación tip/ring igual en ambas caras. No se ha validado eléctricamente este módulo concreto; la expresión “interfaz validada” es una condición de instalación, no un resultado ya conseguido.

## 4. Reserva de pines y montaje

**SuperMini:** GPIO4/5 reservados para link; no habilitar JTAG externo sobre ellos. Evitar straps 2/8/9 (BOOT=9, LED frecuentemente=8), USB18/19, flash12–17 y UART20/21. Identificar números GPIO de serigrafía/PCB real, no posición copiada de una foto XIAO.

**ESP32-CAM clásico AI-Thinker compatible:** link13/14 compartido con SD: **microSD vacío**, sin inicialización SD. Cámara ocupa PWDN32, XCLK0, SIOD26, SIOC27, datos35/34/39/36/21/19/18/5, VSYNC25, HREF23, PCLK22; reset=-1. PSRAM16/17 no disponibles; flash del módulo no tocar; UART1/3 para CAM-MB; evitar straps12/15 y usos SD/flash2/4. GPIO0 es reloj de cámara en ejecución y selección de descarga al reset: **no dejarlo puenteado a GND después de programar**. Puerto local requiere PSRAM.

CAM-MB: insertar CAM en orientación verificada por 5V/GND y filas correctas, sin desfase. Algunos adaptadores resuelven descarga automáticamente; otros requieren BOOT/IO0 y RESET. Leer serigrafía real, entrar en descarga con GPIO0 bajo al reset, cargar, liberar BOOT/puente y resetear para ejecutar. No asumir que botón de adaptador desconocido cumple una función concreta. Desconectar link y batería para primer flash. CAM-MB no necesita quedar dentro.

Flex OV2640: sin alimentación, abrir cierre sin arrancarlo, insertar plano y hasta tope según contactos del conector real y volver a bloquear. No inferir orientación solo por “cara azul”. Evitar pellizco y doblez agudo. La antena necesita zona libre de metal, batería y blindaje; confirmar si PCB/cerámica o IPEX y su selector. El montaje de video no garantiza RF ni holgura del CAM. Probar con carcasa abierta; sin cerrar a presión sobre flex/soldaduras.

## 5. Software: dos rutas distintas y completas

| Placa | Firmware local | Programa TI emparejado | Backend y red |
|---|---|---|---|
| C3 SuperMini | firmware/esp32c3_text | validation/plan_b/AITEXT.8xp | validation/plan_b/server.mjs en Mac con API key privada; C3→HTTP LAN privada→Mac→API HTTPS. Hotspot sin Mac/backend no basta. |
| ESP32-CAM | firmware/esp32cam_calcvision | calculator/AITUTOR.8xp (fuente AITUTOR.tib), protocolo docs/protocol.md | HTTPS directo al proveedor con configuración privada, hora NTP/TLS y acceso Internet. Mac no necesario durante ejecución tras preparar/flashear, pendiente prueba real. |

C3: comandos escalares C=2 + Str0 y C=15 + P, sondeo S, error E, páginas N/Str1; entrada ASCII mayúscula 240, página 96 (6×16), respuesta hasta1536. Funciones TI nativas no todas soportadas: escribir SQRT/SIN textual. No cámara.

CAM: listas SNAP {1,W,H}, PAGE {2,P}, PLOT {4,P}, BYE {9}; Get(L1) estado de cuatro números y Get(Str1) si N>0. AITUTOR usa W22/H8 y requiere este protocolo; no intercambiar con AITEXT ni con TIAI de otro proyecto. Prompt no sustituye límites de paginado y verificación de longitud.

Verificado previamente: pruebas host y validaciones Plan A/B según wiring-software-review. Esta extensión revisa fuentes y evidencia visual; **no afirma ejecución física, upload, captura, WiFi, API, seguridad eléctrica ni autonomía**.

## 6. Cierre por conexión

- CONFIRMADO: traducción funcional tip/ring/GND a **ambas** placas y reserva de GPIO, pares firmware/programa/backend.
- CONDICIONAL: interfaz real, alimentación por USB en banco, CAM-MB variante, flex, antena y holgura.
- BLOQUEADO: pads internos precisos de Pedro, HV/LV del convertidor comprado y alimentación interna/batería. Ninguno se resuelve copiando los colores/positivos del video.
