# Content Master — locked original text

Extracted verbatim from `Smart_Solar_EV_Final_Review_Full_Text.pptx` (31 slides, original order). This is the reference for every v6 slide: headings, body text, values, names, IDs and references are reproduced from here and not rewritten. `⏎` marks a line break in the original. The repeated footer line (“UTAS – NIZWA | ELECTRICAL ENGINEERING | FINAL REVIEW”) and slide numbers are left out after slide 1.


## Slide 1

- BACHELOR PROJECT – FINAL REVIEW
- SMART SOLAR-POWERED ⏎ EV CHARGING STATION
- Using a 12V DC Bus with Dynamic Power Management
- SALIM ALI SALIM AL KINDI
- 22S21242
- HOUD HAMED MABROOK ALKHARUSI
- 22S21231
- DAOUD SULAIMAN KHALIFA AL MANI
- 22S22556
- AL-QASIM HAMED KHALFAN ALSULEIMANI
- 22S21346
- SAID SAIF SAID AL-SULAIMI
- PT22S2644554
- SUPERVISOR  Dr. Vimalakeerthy Devadoss     |     FALL 2026–2027
- UTAS – NIZWA  |  ELECTRICAL ENGINEERING  |  FINAL REVIEW
- 01

## Slide 2

- CONTENTS
- PRESENTATION ROADMAP
- 01
- Abstract & Introduction
- 02
- Goals, Objectives & Scope
- 03
- Block & Circuit Diagrams
- 04
- Components Used
- 05
- Results & Discussion
- 06
- Applications & Advantages
- 07
- Conclusion & Future Scope
- 08
- References & Project Stages

## Slide 3

- ABSTRACT
- PROJECT OVERVIEW
- The increasing demand for electric vehicles and sustainable transport has encouraged interest in charging systems supported by renewable energy. This project presents a Smart Solar-Powered EV Charging Station using a nominal 12 V DC bus and an Arduino Mega 2560 for a low-voltage educational prototype. A photovoltaic panel supplies a charge controller that manages a rechargeable storage battery. Power conversion stages provide suitable DC paths for three model charging positions, while an external AC/DC supply represents an alternative grid-fed source. ⏎  ⏎ Three INA219 modules are included to monitor individual branch voltage, current, and electrical power. The prototype also incorporates infrared vehicle-detection sensors, status LEDs, an I2C LCD, user-selection pushbuttons, and a servo-operated parking barrier. Charging positions are identified as Slow, Medium, and Fast to compare different laboratory load levels, not commercial EV charging speeds. ⏎  ⏎ The design demonstrates how electrical monitoring, renewable generation, energy storage, and parking access can be combined. Its development also identifies requirements for accurate sensor calibration, battery-specific charging protection, and further validation of dynamic source and load management before claiming fully automated charging performance.
- Scope: a supervised 12V educational demonstrator, not a commercial high-voltage EV charger.

## Slide 4

- INTRODUCTION
- WHY THE PROJECT MATTERS
- Solar energy
- Electric vehicles need electricity, but relying only on grid power increases charging demand. A photovoltaic panel can provide renewable DC energy, although its output depends on sunlight, orientation and environmental conditions.
- Energy storage
- A compatible solar charge controller transfers energy to a rechargeable 12V battery. Stored energy supports the DC distribution system when solar production decreases and allows the prototype to demonstrate changing source availability.
- Smart monitoring
- The Arduino Mega 2560 receives voltage and current information, handles three parking positions and controls the display and entrance barrier. Branch measurements allow students to compare charging conditions and study basic power allocation.
- The project investigates renewable supply, low-voltage monitoring and safe laboratory-scale charging.

## Slide 5

- PROJECT OBJECTIVES
- WHAT WE AIM TO ACHIEVE
- 1
- Component selection
- Identify suitable PV, solar controller, storage battery, Arduino, converters, sensors and model charging loads.
- 2
- System design
- Construct an understandable 12V DC supply arrangement with three separate low-voltage demonstration branches.
- 3
- Arduino programming
- Configure the Mega 2560 to acquire branch measurements, interpret IR occupancy and operate the entrance barrier.
- 4
- Monitoring and display
- Present voltage, current, power and parking-space status through I2C communication and an LCD interface.
- 5
- Testing and evaluation
- Compare reported measurements with reference instruments and examine supply stability, load behavior and safety limitations.

## Slide 6

- GOALS AND SCOPE
- TARGET OPERATING CONCEPT
- RENEWABLE ENERGY
- Develop a solar-assisted low-voltage station in which a PV panel and compatible charge controller support rechargeable 12V battery storage.
- THREE CHARGING MODES
- Provide three identifiable model-car outlets with independent regulated charging paths labeled Slow, Medium and Fast for comparison.
- MONITORING & PARKING
- Use Arduino Mega, INA219 sensors, LCD, IR detectors, pushbuttons and a servo barrier to supervise electrical and parking information.
- LIMITATION & SAFETY
- Operate only at the defined laboratory voltage and component ratings. Batteries require dedicated chemistry-compatible chargers and protection.
- Target: demonstrate monitored supply and relative charging modes—not road-vehicle fast charging

## Slide 7

- BLOCK DIAGRAM
- POWER AND MONITORING ARCHITECTURE
- PV PANEL
- CHARGE ⏎ CONTROLLER
- 12V STORAGE ⏎ BATTERY
- 12V DC BUS
- DC–DC CHARGER
- EV-1 SLOW ⏎ EV-2 MEDIUM
- GRID AC
- ISOLATED ⏎ AC/DC SUPPLY
- EV-3 FAST
- INA219 × 3
- ARDUINO MEGA ⏎ 2560
- LCD · IR · SERVO
- CURRENT / VOLTAGE
- CONTROL & SUPERVISION
- PARKING INTERFACE

## Slide 8

- BLOCK DIAGRAM EXPLANATION
- FUNCTIONAL OVERVIEW
- The block diagram presents the proposed solar-assisted charging architecture. The photovoltaic panel delivers DC energy to a compatible solar charge controller, which regulates charging of the 12 V storage battery. Battery energy supplies a common low-voltage distribution path and separate conversion stages for the Slow and Medium model outlets. A grid-connected AC/DC switching supply represents an additional source for the Fast model outlet. ⏎  ⏎ Each charging branch is monitored independently by an INA219 device connected to the Arduino Mega through the I2C interface. The Arduino receives electrical readings and coordinates an LCD, three infrared occupancy detectors, indicator LEDs, mode-selection buttons and a servo barrier. The modular arrangement allows the branches and control functions to be tested separately. Source selection and automatic current-priority control remain design objectives requiring hardware validation.
- Solar PV + controller
- 12 V battery + DC paths
- 3 monitored branches

## Slide 9

- CIRCUIT DIAGRAM
- ACTUAL PROJECT WIRING LAYOUT
- Figure 4.1 from the submitted report — wiring layout, not an independently safety-certified schematic.

## Slide 10

- CIRCUIT DIAGRAM EXPLANATION
- CONTROL AND POWER CONNECTIONS
- The integrated circuit includes the solar panel, charge controller, 12V storage battery, DC/DC converters, AC/DC switching supply, Arduino Mega 2560, three INA219 monitors, LCD and parking-control components. The panel and charge controller form the renewable energy section; the storage battery and power converters provide the low-voltage supply paths for the model outlets. ⏎  ⏎ The INA219 devices communicate over the Mega I2C bus: SDA pin 20 and SCL pin 21. Their configured addresses are 0x40, 0x41 and 0x44. The I2C LCD shares the bus at a different address. IR sensors connect to pins 7, 9 and 11, while LEDs use pins 8, 10 and 12. Buttons on pins 2, 3 and 4 request Fast, Medium and Slow positions; the servo signal is connected to pin 6. Safe battery charging must still be ensured by suitable independent charger circuitry.
- I2C: 20 / 21
- IR: 7 / 9 / 11
- LED: 8 / 10 / 12
- Servo: 6

## Slide 11

- COMPONENTS USED & THEIR SIGNIFICANCE
- PROJECT BILL OF MATERIALS OVERVIEW
- COMPONENT
- QTY
- FUNCTION
- Solar panel
- 1
- Renewable DC input
- Solar charge controller
- 1
- 12V battery charging
- Storage battery
- 1+
- Supply buffer
- Arduino Mega 2560
- 1
- Monitoring & interface
- INA219 modules
- 3
- Branch voltage/current
- DC/DC converters
- Multiple
- Regulated branch voltages
- I2C LCD
- 1
- Display status
- IR sensors / LEDs
- 3 / 3
- Occupancy indicators
- Servo / Buttons
- 1 / 3
- Gate and mode selection
- Isolated AC/DC supply
- 1
- Grid-supported branch
- Quantities marked “1+” or “Multiple” depend on the final physical assembly and individual modules.

## Slide 12

- COMPONENTS SURVEY
- SOLAR-ENERGY SECTION
- Photovoltaic solar panel
- The solar panel converts incident sunlight into DC electrical power. Output voltage and available current change with solar irradiance, cell temperature and shading. Within this prototype, the panel forms the renewable source feeding a compatible battery charge controller; the actual module rating must be checked before connection.
- Solar charge controller
- The controller is installed between the PV panel and the rechargeable storage battery. It regulates charging to match the battery type and protects against inappropriate charging conditions according to its specification. It also makes the laboratory supply less dependent on instantaneous sunlight by supporting battery energy storage.

## Slide 13

- COMPONENTS SURVEY
- ENERGY STORAGE AND GRID SUPPLY
- 12V storage battery
- The rechargeable battery stores energy from the solar system and supplies the low-voltage bus when solar production falls. It provides a practical buffer for separate model charging branches. Capacity, allowable current, charging profile, polarity and protective devices must match the exact battery used.
- AC/DC switching supply
- A switching power supply converts grid AC into a regulated low-voltage DC output. The project assigns this alternative supply to the third model outlet, described as Fast. Grid isolation, output ratings and appropriate charging regulation are essential; an AC/DC supply alone is not a battery charger.

## Slide 14

- COMPONENTS SURVEY
- POWER CONVERSION AND CONTROLLER
- DC–DC buck converter
- Buck converter modules reduce a higher DC supply voltage to a suitable regulated lower voltage. One converter can provide a verified 5V rail for the Arduino and monitoring electronics, while branch-specific converters condition supply to model loads. Each output must be adjusted and measured before connections are made.
- Arduino Mega 2560
- The Mega 2560 is the main embedded controller. Its digital inputs receive three IR sensors and three pushbuttons, while outputs drive status LEDs and a servo barrier. The hardware I2C interface communicates with the INA219 measuring modules and LCD to support individual outlet observation and user interaction.

## Slide 15

- COMPONENTS SURVEY
- MEASURING AND DISPLAY MODULES
- INA219 current sensor
- The INA219 measures DC bus voltage and current through a shunt resistor and reports the results digitally over I2C. Three modules are intended to observe separate charging branches. Correct shunt wiring, unique device addresses, electrical grounding and comparison with a reference meter are vital for reliable milliampere measurements.
- I2C character LCD
- The display provides local messages such as parking availability, voltage, branch current and calculated electrical power. The tested program uses a 16-column, four-row configuration and communicates on the same I2C bus as the sensors using another address. Correct contrast and library initialization determine visibility.

## Slide 16

- COMPONENTS SURVEY
- VEHICLE DETECTION AND INDICATORS
- Infrared IR sensor
- An IR obstacle detector emits infrared light and observes the reflected signal from a nearby object. Three detectors are assigned to the charging parking positions. In the demonstration program, a LOW digital output identifies an occupied position; sensitivity depends on the adjustment, target surface and alignment.
- LED indicators
- The project includes a visual LED indicator for each model parking position. Each LED is controlled by a Mega digital output and indicates the corresponding detector state, helping users observe which position is occupied. Correct current-limiting resistors and 5V-compatible connections are necessary for safe operation.

## Slide 17

- COMPONENTS SURVEY
- PARKING BARRIER AND MODEL BATTERIES
- Servo motor barrier
- The servo motor rotates its shaft to a programmed angle using pulses from the Mega. The barrier-control program uses pin 6 and sweeps between the 90-degree and 0-degree positions in response to a valid parking request. A separate regulated 5V servo supply is preferred.
- Rechargeable model batteries
- The small rechargeable battery packs represent the three vehicle charging loads in the laboratory model. Their voltage and charging limits depend on the battery chemistry and cell arrangement; they must not be connected directly to a 12V source. Each branch requires a compatible charging circuit and appropriate protection.

## Slide 18

- CHARGING MODES & PRIORITY
- THREE-BRANCH DEMONSTRATION
- EV–1  ·  SLOW
- 3 mA
- Reported preliminary current
- EV–2  ·  MEDIUM
- 13 mA
- Reported preliminary current
- EV–3  ·  FAST
- 30 mA
- Reported preliminary current
- Planned future function: allocate available energy and reduce lower-priority loads when supply is limited.
- “Slow / Medium / Fast” are relative names at laboratory scale, not certified EV charging classes.

## Slide 19

- RESULTS AND DISCUSSION
- INITIAL INA219 MONITORING TEST
- Recorded Serial Monitor transcription
- Bus Voltage
- 12.488 V
- Shunt Voltage
- 0.4000 mV
- Current
- 3.800 mA
- Power
- ≈ 0.047 W
- This recorded result demonstrates one working monitor; it does not independently verify all three charging paths.

## Slide 20

- RESULTS AND DISCUSSION
- INITIAL ELECTRICAL MEASUREMENT
- The initial INA219 monitoring test was carried out with the measuring module connected to Arduino Mega 2560. When the device responded to its I2C address, the Serial Monitor displayed bus voltage, shunt voltage, current and calculated electrical power. One recorded output showed a bus voltage of 12.488 V, a shunt-voltage drop of 0.4000 mV and current of 3.800 mA. The corresponding electrical power is approximately 0.047 W, consistent with multiplying voltage by current in amperes. ⏎  ⏎ These results demonstrate that the communication and numerical measurement routine operated under at least one tested condition. They do not yet establish the measurement accuracy of all three branches or prove that model batteries underwent controlled charging. Current values of approximately 3 mA, 13 mA and 30 mA were also reported separately during development. Further comparison against a calibrated meter and verification of each charging path are required before drawing performance conclusions.
- P = V × I  =  12.488 × 0.0038  ≈  0.047 W  (47 mW)

## Slide 21

- RESULTS AND DISCUSSION
- CAR DETECTION BEFORE / AFTER
- BEFORE A VEHICLE ARRIVES
- IR output = HIGH ⏎ Parking position = FREE ⏎ Indicator LED = OFF
- AFTER A VEHICLE ARRIVES
- IR output = LOW ⏎ Parking position = OCCUPIED ⏎ Indicator LED = ON
- IR sensor
- Arduino Mega
- LCD + LED
- Program-defined response from the submitted code; complete integrated test documentation remains pending.

## Slide 22

- RESULTS AND DISCUSSION
- PARKING AND BARRIER OPERATIONAL SEQUENCE
- The parking-control subsystem was developed to provide a simple user interface for three model charging positions. At startup, the Arduino initializes the LCD and connected sensors. Each IR detector reports whether an object is present in its assigned parking area. In the supplied program, a LOW signal means the position is occupied and the associated LED turns on; a HIGH signal represents an unoccupied position. The LCD is programmed to show the status of the Fast, Medium and Slow areas. ⏎  ⏎ Three pushbuttons let a user request a charging position. The program checks the selected IR detector before opening the entry barrier. If the position is free, the controller displays a FREE message and commands the servo on pin 6 to move between its programmed positions, from 90 degrees to 0 degrees and back. If the requested position is already occupied, the LCD shows FULL and no opening movement is requested. This describes the submitted control logic; complete integrated hardware trials and vehicle-safe obstruction detection still need verification.
- REQUEST
- CHECK IR
- FREE → OPEN / FULL → STOP

## Slide 23

- RESULTS AND DISCUSSION
- OPERATING RANGES AND MONITORING OBSERVATIONS
- COMPONENT
- OPERATING REFERENCE
- FUNCTION / OBSERVATION
- Solar panel
- Output varies with sunlight
- Supplies renewable DC input through the solar charge controller.
- Solar controller
- Compatible 12V battery system
- Conditions energy flow to the rechargeable storage battery.
- Battery and DC bus
- Nominal 12V
- Buffers available energy and feeds the low-voltage distribution paths.
- Arduino Mega
- Regulated 5V logic
- Reads sensors and supervises display, IR inputs, buttons and servo.
- INA219 modules
- Addresses 0x40 / 0x41 / 0x44
- Measures separate branch voltage and milliampere current.
- Slow / Medium / Fast
- Reported 3 / 13 / 30 mA
- Preliminary separate readings; simultaneous validation is pending.
- LCD display
- 16 × 4; I2C interface
- Shows branch measurements and parking availability messages.
- IR detection
- 3 digital sensor channels
- Identifies free or occupied model parking positions.
- Servo barrier
- Programmed 0–90 degrees
- Opens for an available selected space and then closes.
- Published ratings must be checked on the actual parts; this table is a project description, not a final test certificate.

## Slide 24

- APPLICATIONS
- POTENTIAL EDUCATIONAL AND ENGINEERING USES
- 01
- Engineering laboratories
- Students can study DC conversion, electrical instrumentation and embedded control using a visible low-voltage example.
- 02
- Renewable-energy education
- The PV, charge-controller and storage arrangement illustrates the effect of variable solar input.
- 03
- Smart parking demonstrations
- IR occupancy sensors, local display messages and a servo-operated barrier model an automated entrance.
- 04
- Load-management research
- The three branch labels provide a platform for testing current limits and safe priority algorithms.
- 05
- Embedded programming projects
- Arduino integration combines I2C communication, serial readings, digital inputs and servo control.
- 06
- Future charging-station prototypes
- The modular design can inform more advanced regulated battery charging and monitoring systems.

## Slide 25

- ADVANTAGES
- BENEFITS OF THE PROPOSED DEMONSTRATOR
- Renewable-energy integration
- The photovoltaic source can contribute DC energy and reduce dependence on a continuously active grid demonstration supply.
- Visible electrical measurements
- Three named branches make current, bus voltage and calculated power easy to compare during laboratory tests.
- Modular and adaptable design
- The solar path, conversion stages and monitoring modules can be investigated separately and improved without redesigning everything.
- Interactive parking interface
- IR detectors, LEDs, selection buttons and a servo barrier provide immediate feedback on parking occupancy.
- Accessible embedded hardware
- The Arduino Mega and I2C modules support inexpensive educational programming and component replacement.
- Foundation for power priority
- The architecture can later support verified demand allocation, safe branch cutoff and advanced energy management.

## Slide 26

- CONCLUSION
- PROJECT OUTCOME AND LIMITATIONS
- In conclusion, the Smart Solar-Powered EV Charging Station illustrates how renewable electricity, battery-supported DC distribution and embedded monitoring can be assembled into a useful low-voltage learning prototype. The proposed arrangement combines a photovoltaic source, compatible charge controller, 12 V storage battery, regulated conversion stages and an alternative AC/DC supply with three model charging branches. Arduino Mega 2560 provides the interface for electrical measurements, vehicle-presence detection, display messages and an entrance-barrier servo. ⏎  ⏎ A preliminary INA219 test produced a recorded bus voltage of 12.488 V, current of 3.800 mA and approximate electrical power of 0.047 W. These observations support the feasibility of the basic monitoring routine, but they do not yet verify complete charging cycles, simultaneous three-channel measurement accuracy or automatic energy-priority control. Future work must address reliable sensors, dedicated battery-compatible charging circuits, electrical protection and repeated system testing. The project therefore offers a practical educational foundation for further smart renewable-energy charging research.
- Demonstration scale only: this work is not certified electric-vehicle supply equipment.

## Slide 27

- FUTURE SCOPE
- RECOMMENDATIONS AND DEVELOPMENT
- 01
- Improve low-current monitoring: replace overheated modules and calibrate all channels against a reference meter.
- 02
- Add suitable battery chargers and protection systems for each actual rechargeable cell chemistry and capacity.
- 03
- Implement measured, fail-safe source priority and automatic load shedding based on real bus conditions.
- 04
- Improve servo-barrier safety and display responsiveness using non-blocking control and passage-clear sensing.
- 05
- Record repeated tests under changing solar irradiation, load demand and battery state; evaluate losses and stability.

## Slide 28

- REFERENCES
- RESEARCH REVIEWED IN THE TEAM REPORT
- [9] Atawi, Hendawi & Zaid (2021)
- Standalone photovoltaic charging-station sizing and experimental validation.
- [10] Dan et al. (2022)
- Forecast-based tertiary energy management of PV, battery and grid EV charging.
- [11] Yap, Chin & Klemeš (2022)
- Review of solar-energy-powered battery electric vehicle stations.
- [12] Cabrera-Tobar et al. (2022)
- Real-time explicit model-predictive energy management for PV–battery charging.
- [13] Vermeer et al. (2022)
- PV, storage and bidirectional charging capacity optimization.
- [14] Bartolucci et al. (2023)
- Sustainable PV-assisted EV charging using first- and second-life batteries.
- [15] Jaman et al. (2023)
- Smart power management and charging schedules for multiple EV outlets.
- [16] Ahmed et al. (2023)
- Isolated PV and battery charging with multiple regulated energy-flow modes.
- [17] Dukpa et al. (2023)
- Comparison of grid-connected and standalone PV charging operations.
- [18] Oruganti et al. (2025)
- Review of standalone solar EV-charging architecture and standards.
- Reference numbers and author/year identifiers follow the project report, Chapter 2; use the final reference list for citations.

## Slide 29

- ACTION PLAN
- PROJECT DEVELOPMENT STAGES
- 1
- Research and concept
- Define 12V solar-assisted three-branch approach
- 2
- Design
- Select components and create architecture
- 3
- Circuit integration
- Wire supply, sensors and user interface
- 4
- Programming
- Read INA219, LCD, IR and servo
- 5
- Testing
- Record early readings; troubleshoot I2C
- 6
- Reporting
- Chapters, final report and review
- Stage summary based on project chapters; outdated dates and unrelated appendix cost items were not reused.

## Slide 30

- PROJECT IMAGES
- CIRCUIT AND COMPONENT DOCUMENTATION
- Team-provided integrated circuit layout
- INA219 module illustration
- Solar controller illustration

## Slide 31

- THANK YOU
- Questions & Discussion
- Smart Solar-Powered EV Charging Station  |  Final Review 2026–2027
