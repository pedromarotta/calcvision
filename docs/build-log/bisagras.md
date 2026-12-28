# Bisagras de la hackathon (domingo 13/12)

Decisiones y limitaciones, de mayor a menor. Se tachan (~~así~~) cuando quedan resueltas, con la evidencia.
Detalle y fuentes: `fit-and-text-ux-research-2026-12-07.json`.

## 1. Comunicación TI ↔ ESP32 (todo depende de esto)
- Ya resuelto por TI-32 y ti84-ai en TI-84 Plus: puerto de link 2,5 mm (punta, anillo, masa), librería ArTICL.
- Abierto: voltaje en reposo del puerto. Fuentes dicen 3,28 V (medido por un usuario) o 5 V (Kerm Martian).
  ti84-ai conecta directo; TI-32 usa conversor; a un usuario se le quemaron 2 pines.
- Cierre: multímetro el jueves, punta-masa y anillo-masa con la calcu prendida.
  No aprobar conexión directa por estar debajo del máximo absoluto 3,6 V. Validar límites recomendados, referencias, pull-ups y secuencia de alimentación; usar interfaz open-drain compatible con las tensiones reales.

## 2. Placa: ¿con cámara o sin cámara?
- ~~XIAO ESP32S3 Sense~~: descartada para el 13. JJ Robótica no llega por feriados; InnoMakeBright sin stock Seeed hasta enero; Electrocomponentes 6–8 semanas. (Semak: pendiente por WhatsApp de Pedro.)
- ~~Waveshare S3-ETH (InnoMakeBright)~~: trae Ethernet, no entra.
- Sin cámara (plan B): ESP32-C3 SuperMini, ~22,5 × 18 mm. Encaje probable por comparación, no medido; TI-32 usa XIAO C3 distinta. ti84-ai actual es S3, no prueba de firmware C3.
- Con cámara (plan A): ESP32-CAM Ai-Thinker, 27 × 40,5 × 4,5–6 mm sin la cámara.
- ~~¿Comprar la C3?~~ Decidido 7/12: se compran 2 C3 SuperMini (ML, ~$6.900 c/u). La ESP32-CAM (+MB, $26.000) se decide después de medir la TI abierta.

## 3. ¿Dónde entra la placa? (decide si hay cámara adentro)
- Arriba de las pilas: franja estimada ~72 × 22–25 mm, alto ~5–6 mm. Entra la C3. La ESP32-CAM (27 mm) no, salvo que la franja real mida ≥28 mm.
- Detrás de la pantalla: estimado 6–8 mm de alto, con nervaduras en la tapa a limar. Candidata para la ESP32-CAM.
- ~~Compartimento de pilas con LiPo~~: no hay LiPo chica en stock antes del 13.
- XIAO Sense armada mide 21 × 17,8 × 15 mm; no hay prueba pública de que cierre sin modificar la tapa.
- Cierre: foto de la TI abierta desde arriba con regla + plastilina para el alto libre.

## 3b. Herramienta para abrir la TI
- Tornillos de la tapa trasera: 6 × Torx T6 hundidos ~7,5 mm (guía iFixit TI-83 Plus, mismo chasis). Hace falta T6 de vástago largo y fino; las puntas de kit en portapuntas grueso no llegan. Tapita de la pila de respaldo: Phillips #00.
- 7/12: Pedro no pudo abrir con sus destornilladores. Comprar T6 largo (ML ~$4.300, llega mié).
- "Arriba de las pilas" = entre la pared del compartimento y la tapa, con las AAA puestas (sigue vigente). "Adentro del compartimento" = reemplazar AAA por LiPo (descartado).

## 4. Cámara: lente y agujero
- Agujero chico en la tapa trasera; cámara en cable plano largo si no entra apilada.
- Ojo con la tapa deslizante guardada atrás: no tapar el lente.

## 5. Alimentación
- Alcalinas nuevas pueden pasar 6 V (límite del regulador de la SuperMini).
- Demo en mesa: USB regulado con corriente suficiente, a verificar bajo carga. Adentro: PENDIENTE; 4 × NiMH + Schottky + capacitor no constituye una alimentación validada. Seleccionar regulación, protección y desconexión según placa, rango de pilas, picos Wi-Fi/cámara y espacio medido; no conectar a pilas sin verificar.

## 6. Experiencia de uso (plan B)
- Programa en la TI con menú de una tecla; pregunta en mayúsculas con atajos (RESOLVER, DERIVAR, INTEGRAR); respuesta paginada con flechas.
- Símbolos (SIN, √, π) hay que decodificarlos en la ESP.

## 7. Wi-Fi e IA
- Probar Wi-Fi de la SuperMini con carcasa cerrada y hotspot 2,4 GHz cercano. No soldar una antena improvisada sin diseño/adaptación RF verificados.
- Pendiente: qué IA y qué clave.

## Calendario
- Lun 7: pedir piezas, medir la calcu abierta.
- Recepción máxima autorizada: miércoles 9. Firmware para C3 texto y classic ESP32-CAM pendiente de adaptación y pruebas: no hay plazo garantizado.
- Jue: banco (voltaje, link, Wi-Fi, IA). Vie: UX y cámara si la medición dio. Sáb: montaje adentro. Dom: demo.
