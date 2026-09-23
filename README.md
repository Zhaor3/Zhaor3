<div align="center">

# Ruoxiang (Simon) Zhao

### Robotics · Embedded Systems · Mechanical Design

I build mechanisms, write the firmware, and connect the software that makes them useful.

**University of Michigan · M.S. Robotics, 2026–2028 (expected)**<br>
**RPI · B.S. Mechanical Engineering, 2026 · Magna Cum Laude**

[Portfolio](https://zhaor3.github.io/portfolio/) &nbsp; / &nbsp; [Résumé](https://zhaor3.github.io/portfolio/resume.pdf) &nbsp; / &nbsp; [LinkedIn](https://www.linkedin.com/in/ruoxiang-zhao-012108272) &nbsp; / &nbsp; [Email](mailto:ruoxiangzhao@gmail.com)

</div>

---

My background spans **robotic mechanisms, vehicle controls, embedded devices, and Python systems**. I enjoy taking a project from CAD and wiring through integration, tuning, and a usable interface.

At **Stella Robotics**, I designed a tendon-routed robotic wrist for a dexterous hand. At **RPI's XAL Research Lab**, I developed autonomous-vehicle actuation and wheel-speed sensing. At **Tesla**, I worked on thermal-system CAD redesign and sensor mounting.

## Selected builds

### [TokenJar](https://github.com/Zhaor3/tokenjar)
**A physical product, from enclosure to firmware.**

<a href="https://github.com/Zhaor3/tokenjar">
  <img src="./assets/tokenjar-product.png" alt="TokenJar desktop device with a usage dashboard, LCD, rotary encoder, and custom enclosure" width="640" />
</a>

A compact ESP32-S3 desk device that displays AI API spending and subscription usage. I developed the hardware integration, firmware, and interface around a 2-inch display, rotary encoder, and 3D-printable enclosure.

- **Responsive embedded UI:** LVGL rendering and encoder input run separately from background API requests using FreeRTOS tasks.
- **Hardware-to-service integration:** SPI display, WiFi setup, provider APIs, and persistent device settings work together in one device.
- **Everyday usability:** browser-based setup, cached usage snapshots, automatic dimming, and firmware updates over WiFi.

`C++` · `ESP32-S3` · `FreeRTOS` · `LVGL` · `PlatformIO` · `3D Printing`

[Explore the code & build guide →](https://github.com/Zhaor3/tokenjar)

### [Robotics & mechatronics portfolio](https://zhaor3.github.io/portfolio/)
**Mechanisms, sensing, and control on real hardware.**

My portfolio brings together project photography, my role, and engineering outcomes:

| Project | My contribution |
| :--- | :--- |
| **Can-Am X3 autonomy** | Brake actuation, mechanical integration, and encoder-based wheel-speed sensing at XAL Lab; work presented to Toyota Research Institute. |
| **4-DOF robotic arm** | Mechanical structure and actuator integration on a mobile robot platform. |
| **Vehicle controls** | Feedforward + PI speed control in BeamNG.tech with ROS 2, tuning, and log analysis. |
| **Automated container dispenser** | Mechanical lead and developer of the Python/Tkinter + RFID authentication and inventory software. |

`ROS 2` · `Python` · `MATLAB / Simulink` · `CAD` · `Sensors & Actuators`

[View project details →](https://zhaor3.github.io/portfolio/) &nbsp; · &nbsp; [Portfolio source](https://github.com/Zhaor3/portfolio)

### [SignalForge AI](https://github.com/Zhaor3/signalforge-ai)
**Structured software with explicit boundaries around AI.**

A Python market-research and paper-trading assistant with Telegram and FastAPI interfaces. Python owns the calculations and risk decisions; AI explains the results. The system does not place real orders.

- **Layered architecture:** separate services for market data, indicators, backtesting, portfolio state, and persistence.
- **Deterministic controls:** position sizing and risk rules validate paper trades before they are saved.
- **Testable behavior:** tests cover indicators, risk sizing, backtesting, service workflows, Telegram handling, and model routing.

`Python` · `FastAPI` · `SQLAlchemy` · `Redis` · `pandas` · `pytest`

[Explore the architecture & code →](https://github.com/Zhaor3/signalforge-ai)

---

**Open to Summer 2027 internships** in robotics, mechanical design, controls, and embedded systems.

[Let's connect →](mailto:ruoxiangzhao@gmail.com)
