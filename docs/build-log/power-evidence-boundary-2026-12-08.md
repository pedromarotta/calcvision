# Power evidence boundary — 2026-12-08

## Corrected decision

**A vendor reply or readable regulator ID is NOT a prerequisite for using either selected board from its documented nominal regulated5 V input.** The listings already specify that interface. Approve that supply-interface choice, subject to ordinary source/load/temperature tests. Regulator identification matters when trying to exceed the listed input, bypass the LDO or promise direct-four-NiMH operation over a charged/discharged range—not for every ordinary5 V use.

A documented regulated5 V source can be USB for bench validation or a suitably specified battery-to5 V source for autonomy. It need not be Pololu, nor one particular buck-boost. Its input range/topology must match the selected battery range, and its output current, startup/overshoot, ripple/load response, protections and physical size must be suitable. Calling something“regulated5 V” does not qualify an anonymous module or prove internal fit. No new source SKU/price/delivery or complete power BOM is approved by this report.

**Bounded blocker:** not “the vendor has not told us the chip.” It is **no exact autonomous source + battery + isolation/protection/wire package has yet been qualified to provide the documented5 V interface within the desired physical space and delivery window**. A direct-cell branch is an alternative whose actual voltage envelope is still not established. Either can close the problem; do not force the vendor-question route.

## Distinct additional sources actually inspected

### 1. Same seller's own store: exact identifiable SKU1053

Seller search:
https://hobbytronica.com.ar/search/?q=c3+supermini

Seller product:
https://hobbytronica.com.ar/productos/nodemcu-wifi-bluetooth-esp32-c3-supermini-16-pines-ch340-usb-c/

This is new primary **seller-owned** evidence, independent of MercadoLibre's catalog text. It identifies **SKU1053**, product“NodeMcu ESP32 C3 SuperMini16 Pines CH340 USB-C,” and publishes nine full-size product images. It is a strong match to selected seller HobbyTronica/itemMLA2529309136, but no manufacturer lot/PCB revision link is supplied. No downloadable regulator datasheet or exact power schematic was found in the fetched product page. Product structured metadata repeats its identity, not a regulator-part specification.

Consequences:
- SKU and seller identity are now known; “we have only an anonymous generic board” was too strong.
- This page does **not** prove the current stock's LDO manufacturer or recommended input above5 V.
- The sameCH340 claim appears; it is not independent hardware verification merely because two storefronts repeat it.
- Page includes contradictory template stock snippets. None of its stock/prices was used as a delivery or purchase claim here.

### 2. All nine seller-owned published full-size images visually inspected

Base: https://acdn-us.mitiendanube.com/stores/001/465/315/products/
Full image suffixes:
-2-5a964146377e40713017875748208515-1024-1024.webp
-8-b79b1a5133663216df17875748203214-1024-1024.webp
-10-d1b2a3ffdbe1d65dbb17875748199618-1024-1024.webp
-6-a99f1d77fd953b03ae17875748206437-1024-1024.webp
-4-af891bd57ba2a6da9917875748211523-1024-1024.webp
-9-81455ca86b7ec1b8f617875748204155-1024-1024.webp
-7-30f90c1d931a76a70817875748208162-1024-1024.webp
-5-7ca834b8b81d0127a317875748209144-1024-1024.webp
-1-e82147b2abc0ed81ee17875748206143-1024-1024.webp

These are the page's published full-size targets, not its480px thumbnails. Prior audit had already viewed MercadoLibre2X images, up to1200px; this inspection adds every seller-owned alternative view rather than simply re-fetching one blurry image. No claim that arbitrary URL upscaling manufactures higher-resolution markings.

**Inferable:** five-pin onboard regulator package/position, power labels, USB-C connector, ESP32-C3-class board layout, headers pictured loose in some views and soldered in others, front/back orientation. **Not inferable:** readable full regulator topcode/manufacturer; exact stock lot; USB reverse-blocking circuit; current/thermal rating of the unmarked regulator.

**New actionable media defect:** seller-owned back-view pinout image6-a99... labels the final UART pins **GPIO11/GPIO12**, while its other back-view photograph5-7ca... visibly silkscreens **20/21** at those positions. This reinforces that diagrams are not authoritative for wiring or chip identification. The prior ML front-view annotation power-label mismatch remains a separate previously reported error; no need to reopen its research. Use actual board labels and continuity at assembly.

### 3. Already-public questions: inspected access, not invented answers

Exact read-only endpoints attempted:
- https://api.mercadolibre.com/questions/search?item=MLA2529309136&api_version=4
- https://api.mercadolibre.com/questions/search?item=MLA1374133309&api_version=4

Both returned **403** in this child. The earlier exact listing captures /tmp/board08-c3.json and /tmp/board08-cam.json expose theQuestions section but do not include public voltage/revision answers. Therefore **no public Q&A answer was obtained**, not “none exists.” Browser access was unavailable in this child; a parent with logged-in read access may inspect thepublicQuestions UI without posting. Do not turn this access limitation into a requirement to contact a vendor.

### 4. Manufacturer/catalog identity cross-check attempts

The catalog's“UNIT Electronics” brand does not by itself identify an exact manufacturer PCB revision. Corrected likely storefront https://uelectronics.com/?s=esp32+c3+supermini&post_type=product returned403; guessedunit-electronics.com didnotresolve. Neither provides a usable exact-SKU schematic. No attempt was made to bypass403/authentication controls.

A separate fedjav-owned technical page could not be established from the selected CAM capture. Guessedfedjav domains failedDNS; no claim of searching every possible seller site. Exact CAM listing and original full-size photographs were already inspected in selected-board-power-2026-12-08.md; they remain valid5 V-interface evidence but not a revised high-input specification. No repeatedTI-32 history research performed.

## What can now be concluded, by operating case

### A. Nominal regulated5 V, board used as sold

**YES as the documented input interface for both selected boards.** No regulator-removal operation and no actual-chip-ID question are inherently required. For C3, the exact listing specifies5 V recommended USB-C and5.5 V maximum; for CAM it specifies5 VDC and the includedMB is5 VUSB. Use those normal input paths.

A conservative engineering source target is5.0 V nominal with controlled tolerance/ripple/overshoot, not an assertion that either seller specified an exact±3% range. Qualify actual voltage during startup and repeatedWi-Fi/camera/HTTPS load. A source capable of1 A can provide margin without forcing1 A into the load; its supply rating is not proof of the board's peak demand or safe continuousboard dissipation. Measure/observe brownouts and temperature; do not disable the detector.

Connect one source at a time; physically separate battery branch before USB/CAM-MB. Same5 V-rail source collision is a real issue even if the regulator were identified. That can be handled by a keyed disconnect/service procedure rather than requiring a complicated automaticpowerpath. Keep each branch protected/insulated appropriately; choose protection from actual current/wire/source, not an arbitrary fuse rating.

### B. Direct four-NiMH over the full charged/discharged envelope

**NOT established.** This is a narrower issue than nominal5 V supply compatibility. The knownC3 ceiling5.5 V can already be exceeded by four cells at1.4 V each. The actualcell/charger maximum and boardpath are required if pursuing this case. CAM referenceAMS1117 demonstrates onboardregulation but does not certify every clone5 V-connected component above the seller's stated5 V. Neither a generic maximum nor a picture proves wholepackrange.

Do not pretend every direct-cell possibility is ruled out forever. Do not assume a fixedSchottky drop resolves all load/temperature states. Do not reinterpret the lack of a full-range proof as evidence that every build needs buck-boost regulation.

### C. External3.3 V bypass or regulator modification

**Outside this recommendation.** Actualregulator part, reverse characteristics, otherrailconnections and powersource interactions would become relevant. There is no reason to impose this extra board modification when a qualified normal5 V source is available. Previousblanket“removeeveryLDO” language was overly broad; follow actual circuitneeds, not generalized caution converted into mandatory shopping/work.

## ONE minimal optional vendor question, only if direct cells remain the chosen route

No message sent. **Not needed to proceed with documented regulated5 V.** If the goal specifically remains unregulatedfourNiMH into theC3pad, the concise question toHobbyTronica would be:

> Para elSKU1053/publicaciónMLA2529309136 del lote actual, ¿cuál es el regulador3.3V exacto (foto legible o ficha) y qué rango de tensión admite la entrada5V de la placa?

That is one bounded identification/range question. USB isolation can be handled by physicaldisconnection; do not append an expanding list of speculative vendorrequirements. CAM remains qualified at its stated5 V interface without waiting for its chipidentity. No vendor question can replace installed-fit/load tests.

## Completion boundary

Newproof obtained: same-seller **SKU1053**, nine published seller image targets (several reuse the same stock photographs as MercadoLibre), and an additional factual UARTdiagram mismatch. No readable regulator ID or public voltageQ&A obtained. Those missing facts block an out-of-spec/direct-cell claim, **not ordinary regulated5 V use**. The remaining autonomous procurement question is selection/qualification of a source fitting the actual battery and space constraints, with theuser's delivery gate—not a mandatory vendorreply or a mandatoryPololu part. No cart edits, purchases or contacts; only this requestedreport written.
