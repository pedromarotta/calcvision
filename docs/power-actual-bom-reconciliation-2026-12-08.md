# Actual sourced LM2940 BOM — final bounded reconciliation, 2026-12-08

## Final decision

**Keep the actual DICOMSE LM2940CT5.0 as upper-alkaline-window development backup. Change the output capacitor from ELE22x25M to the actually stocked ELE47x25-105 (47uF25V, ARS67). The resulting list is valid development stock for current-limited commissioning, NOT a guaranteed-stable assembled supply.** Do not claim a generic22uF qualified, do not upgrade to expensive tantalum merely because it costs more, and do not claim a series resistor fixes unknown maximum ESR.

**Exact remaining blocker to paper qualification:** none of the actual EC capacitor documents inspected specifies a guaranteed ESR/impedance bound over the relevant regulator-loop frequencies/expected temperatures sufficient to establish LM2940's0.1–1ohm window. To call the actual assembly stable requires actual capacitance/ESR characterization and waveform/load tests, or a sourceable exact part with those bounds. These retrieved documents do not supply that proof. This is a concrete component property still unverified—not “we cannot find a regulator,” not an actual hardware failure, and not a reason to block the already-useful kit purchase.

The first controlled experiment remains matchedfourNiMH aroundnominal5 V to the normalboardinput, with wholepackTIfeedpreserved, actual3V3measuredandphysicalUSBdisconnect. The LDObackup is optional developmentparts, not a universalautonomyrequirement. No lithium route is being kept open as an ongoing parallel search or implied settledbackup.

## New actual supplier/manufacturer evidence

Read docs/power-common-ldo-procurement-2026-12-08.md. DICOMSE exactofferMLA758861641/MLAU276458164: LM2940CT5.0, ARS5400+4990deliveryWed9 reported by procurement. Those delivery facts were not re-quoted independently in this electrical pass. No purchased-state claim.

### Original22uF: manufacturer document now actually found/read

EC page:
https://www.electrocomponentes.com/tienda/componentes-electronicos/pasivos/capacitores/electroliticos-de-aluminio/insercion/capacitor-electrolitico-22uf-25v-mini

Its Documentación link:
https://www.electrocomponentes.com/Item/File/10444?filename=ELE22x25M.pdf

This is **Sancon KS series**, not merely an unidentified page thumbnail. ±20% capacitance at20°C/120Hz; table gives dissipation factor and120Hz cold-impedance ratios, but no relevant guaranteed LM2940-loop-frequency ESR envelope. A22uF−20% unit can be17.6uF, below TI's22uF minimum. Therefore this is **not the chosen output capacitor**, independent of its cheap price.

### Concrete47uF replacement, stocked and cheaper

https://www.electrocomponentes.com/tienda/componentes-electronicos/pasivos/capacitores/electroliticos-de-aluminio/insercion/capacitor-electrolitico-47uf-25v

**ELE47x25-105, En Stock, ARS67 IVAincluded**, directly retrieved this pass. SameECpickup source as the other parts; branchstock/reservation not independently guaranteed.

Actual linked manufacturer document:
https://www.electrocomponentes.com/Item/File/10452?filename=ELE47x25-105.pdf

**Sancon KM series**. ±20% at20°C/120Hz gives37.6uF minimum for a new47uF part, solving the first capacitance-tolerance shortfall at that test condition. **Not proof of effective capacitance after full aging/temperature exposure or ESR qualification.** At25V the sheet gives tan-delta0.14 maximum at120Hz, impedance ratios at120Hz, and ripple-current frequency multipliers. Those are not a guaranteed maximum ESR at the regulator's loop frequencies.

At120Hz only, using minimum37.6uF, DF/(2*pi*f*C) gives about4.94ohm. This calculation does **not** mean the actual high-frequency ESR is4.94ohm or the cap necessarily fails. It demonstrates why that low-frequency datasheet bound cannot prove<=1ohm. Do not transform ripple multipliers into an invented ESR guarantee.

Also inspected stock **ELE47x35-105**, ARS108, sameSanconKMfamily document:
https://www.electrocomponentes.com/Item/File/10453?filename=ELE47x35-105.pdf

Changing voltage rating to35V does not establish the missing guarantee.

### Expensive tantalum is not an automatic fix

ExactEC TAN47x16 page, EnStock/ARS2382:
https://www.electrocomponentes.com/tienda/componentes-electronicos/pasivos/capacitores/tantalio/insercion/capacitor-tantalio-47uf-16v

Actual Documentación link:
https://www.electrocomponentes.com/Item/File/10853?filename=TAN.pdf

This is **Suntan TS19 dipped tantalum**. Provides tolerances, dissipation-factor/temperature tables and dimensions; does not establish the exact assemblednetwork0.1–1ohm guaranteed envelope from the facts retrieved. No basis to spend ARS2382 solely to claim this solved ESR. No speculative parallel-capacitor array proposed to obscure the unresolved frequency/temperature specification or increase cost/volume.

### Series-resistor option: what is and is not guaranteed

A0.22ohm5% resistor in series with the **output-capacitor branch**, NOT the main ESP feed, has0.209–0.231ohm resistance. It can guarantee a lower damping floor for that branch with a suitably low-ESR known capacitor. To guarantee total<=1ohm, the capacitor's maximumESR must be<=**0.769ohm**, before other effects. The actualSancon/Suntan sheets above do not establish that relevant bound. Boardinput capacitors also parallel the network and alter effective frequency response.

Therefore **do not label “unknown47uF +0.22ohm” guaranteed compliant**. A resistor can be a developmentspare for measured tuning, not a paper certification. Standard47uF is still reasonable to buy for the inexpensive engineering test; commissioning on a current-limitedsource must precede attaching the actualESP. If a scope/ESRmeter is unavailable, disclose reducedconfidence rather than report a stabilitypass from a DMM.

## Actual POLYMFR075 instead of imagined MF-R110

ActualEC sourcedpart **Bourns MF-R075**, ARS711,10.4x16mm,0.75Ahold/1.5Atrip at23°C. It is not interchangeable with MF-R110 at every temperature/load, but **can be used for a bounded low-current developmentbranch**; don't create another unavailable-SKU blocker.

Primary exactfamilydatasheet, alreadyread:
https://www.bourns.com/docs/product-datasheets/mf-r.pdf

-23°C hold0.75A/trip1.50A;40°C0.61/1.22A;50°C0.54/1.08A;60°C0.47/0.94A.
-InitialR0.18–0.40ohm;onehourpost-tripRmax0.60ohm.
-At0.4A: initialdrop0.072–0.16V;post-tripmax calculation0.24V. Initialheat0.029–0.064W. At0.5A initialdrop0.09–0.20V and post-tripmax0.30V.
-Maxtriptime6.3s is specified at**3.75A**, NOT at1.5A. It is not an instant1.5Alimiter or a guarantee of rapidtrip on a current-limitedAAA short. No deliberate batteryshorttest recommended.

**Development acceptance boundary:** ambient at thePPTC<=40°C, measured **total continuous ESPbranchinputcurrent<=0.40A includingLDOgroundcurrent**, short appropriate22AWGwire and suitablecontacts; verify startup/bursts and after-PPTCvoltage. This is a deliberately marginated engineeringlimit, not a newBournsrating. For C3 it may be sufficient; CAMpeak/averagecurrent must actually be measured. If current persistently reaches0.5A+groundcurrent in a hotcase, **this075 is not preapproved**. Use a knownhigher-hold/lower-resistancePPTC or properly coordinatedsingleDCfuse only if the actualtest needs it; no mandatory10pack and no speculative purchase of anothermodule.

PlacePPTCnearbranchstart, protectunfusedstub, keep itawayfrom regulatorheat/plastic; trippedPTCitselfheats. A0.75Ahold part does not protect theESPsemiconductor from everyfault. Realwire/contact/faultcurve coordination remains part of finalassembly. For directNiMHnominal5V test, thePTCvoltdrop directly consumes the smallinputmargin: measureboardvoltageafterthePPTC; don't reportpackidle5.0Vasboardloaded5.0V.

## Corrected actual development BOM and budget

OneLM2940CT5.0;oneMULZ5UM0,47inputcap;one**ELE47x25-105outputcap**;onePOLYMFR075 under the boundedtestlimit;onecut-to-sizeexisting/ECperfboard;existingappropriatekeyeddisconnect/wirepack;insulation/strainrelief. No extra switchneeded if the physicaldisconnect is clear andaccessible. No tantalum premium or costlybulkfuseholderpackage justified by this evidence.

EC subtotal becomes **711+140+67+464=ARS1382**, replacing1388 withgeneric22uF. Procurementreport'scombined arithmetic becomes **ARS18177 or23167 plus travel**, depending on its previouslyquotedconnectorconsolidation/standalone condition. These are arithmetic adjustments to that report, not refreshedcheckout/delivery promises. The totals label **development-stock purchase**, not an ESR-qualified completeautonomouskit.

## Final status to relay

1. **First:** matchedNiMHnominal5V controlleddirecttest; no universally mandatoryconverter.
2. **Backup development list:** actualLM2940+stocked47uFreplacement+inputcap+actual075PPTCboundedcurrent+perfboard/disconnect. Canbuyastestparts under userauthorization; no needforunavailableL4940 or1.1Aholdpartbefore anytest.
3. **Do not call the assembled LDO supply qualified yet:** actualoutputcapacitor ESR/stability, load/thermalbehavior and completephysicalfit remain unmeasured. Exactmanufacturer PDFs were located and read; they close manufactureridentity but **do not close relevant ESR guarantee**. That is the precise remaining block to a paper-qualified stability claim. No new infinitecandidatehunt or activeLiPosearchpromised.

No externalmessages, cartwrites, purchase or hardwaretest performed. Reportreadback/calculationverified.
