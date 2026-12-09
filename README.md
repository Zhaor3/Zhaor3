<div align="center">

# Ruoxiang (Simon) Zhao

**I build mechanisms, write the firmware, and connect the software that makes them useful.**

Robotics &bull; Embedded Systems &bull; Mechanical Design

[![Portfolio](https://img.shields.io/badge/Portfolio-website-1F6FEB)](https://zhaor3.github.io/portfolio/)
[![Résumé](https://img.shields.io/badge/R%C3%A9sum%C3%A9-PDF-B31B1B)](https://zhaor3.github.io/portfolio/resume.pdf)
[![LinkedIn](https://img.shields.io/badge/LinkedIn-profile-0A66C2)](https://www.linkedin.com/in/ruoxiang-zhao-012108272)
[![Email](https://img.shields.io/badge/Email-contact-555555)](mailto:ruoxiangzhao@gmail.com)

M.S. Robotics, University of Michigan, 2026 to 2028 (expected)<br>
B.S. Mechanical Engineering, RPI, 2026, Magna Cum Laude

<p>
  <a href="https://github.com/Zhaor3/wheel-legged-sil-simulation"><img src="assets/card-wheel-legged.png" alt="Wheel-legged biped simulation: the firmware controller, run in a MuJoCo model" width="49%"></a>
  <a href="https://github.com/Zhaor3/tokenjar"><img src="assets/card-tokenjar.png" alt="TokenJar: an ESP32-S3 desk gadget that tracks AI API spending" width="49%"></a>
</p>
<p>
  <a href="https://github.com/Zhaor3/detr-driving-zero-shot"><img src="assets/card-detr.png" alt="DETR on driving data: zero-shot detection on KITTI and BDD100K" width="49%"></a>
  <a href="https://zhaor3.github.io/portfolio/"><img src="assets/card-portfolio.png" alt="Portfolio site: robotics and mechanical design projects" width="49%"></a>
</p>

[Projects](#projects) &bull; [Languages](#languages) &bull; [Experience](#experience) &bull; [Contact](#contact)

</div>

---

My background spans **robotic mechanisms, vehicle controls, embedded devices, and Python systems**. I enjoy taking a project from CAD and wiring through integration, tuning, and a usable interface.

The four projects below are my public repositories. The mechanical work that does not live in code is on my [portfolio](https://zhaor3.github.io/portfolio/).

---

## Projects

### [Wheel-legged biped: simulation and LQR control](https://github.com/Zhaor3/wheel-legged-sil-simulation)

**The balance controller of a small wheel-legged robot, compiled unchanged from its firmware and run against a 3-D MuJoCo model.**

<p align="center">
  <img src="assets/wheel-legged-demo.gif" alt="Animation: the simulated robot stands up, drives forward, turns, and recovers from a push" width="560">
</p>

<p align="center"><sub>Fifteen simulated seconds under the firmware controller: stand-up, forward drive, a left turn, and recovery from a push.</sub></p>

A model-based balance controller for the NavBot EN01, a small open-hardware wheel-legged robot, with the tools to test it before it is flashed.

- **One controller, two targets:** the controller core is header-only C++ with no hardware dependency. The code that is built for the ESP32 is also compiled into a library that drives the simulated robot at the firmware's 2 ms tick.
- **Model-based design:** a height-scheduled LQR at 500 Hz. It is stable in all 128 parameter corners and all 500 Monte Carlo draws that were tested, with up to two extra samples of delay.
- **Two findings on turning:** a turn biases the pitch estimate of a common low-cost filter, and leaning into the turn early keeps both wheels loaded.

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/chart-wheel-legged-dark.svg">
    <img src="assets/chart-wheel-legged-light.svg" alt="Bar chart. Largest pitch-estimate error in a turn: 6.4 degrees with the uncorrected filter, 0.18 degrees with the turn correction. Peak load transfer between the wheels: 0.426 with the default firmware, 0.093 with the anticipatory lean." width="100%">
  </picture>
</p>

> **Status.** These are simulation and host-test results with nominal parameters, and the simulator is not yet validated against the robot. The hardware is a third-party open design, and the code was written with AI coding agents under my direction, with the review rounds recorded in the repository.

`C++14` · `Python` · `MuJoCo` · `LQR` · `ESP32`

[Explore the simulator and the results →](https://github.com/Zhaor3/wheel-legged-sil-simulation)

---

### [TokenJar](https://github.com/Zhaor3/tokenjar)

**A physical product, from enclosure to firmware.**

A compact ESP32-S3 desk device that displays AI API spending and subscription usage. I developed the hardware integration, firmware, and interface around a 2-inch display, rotary encoder, and 3D-printable enclosure.

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/diagram-tokenjar-dark.svg">
    <img src="assets/diagram-tokenjar-light.svg" alt="Diagram of the TokenJar firmware. The API task on core 0 fetches usage from the provider APIs every 60 seconds or on input and writes the usage snapshots. The UI loop on core 1 reads the snapshots without blocking, handles the rotary encoder, and drives the 2-inch LCD." width="100%">
  </picture>
</p>

- **Responsive embedded UI:** LVGL rendering and encoder input run separately from background API requests using FreeRTOS tasks.
- **Hardware-to-service integration:** SPI display, WiFi setup, provider APIs, and persistent device settings work together in one device.
- **Everyday usability:** browser-based setup, cached usage snapshots, automatic dimming, and firmware updates over WiFi.

`C++` · `ESP32-S3` · `FreeRTOS` · `LVGL` · `PlatformIO` · `3D Printing`

[Explore the code and build guide →](https://github.com/Zhaor3/tokenjar) &nbsp; · &nbsp; [3D-printable case on Printables](https://www.printables.com/model/1691783-tokenjar-real-time-claude-openai-spend-monitor)

---

### [DETR on driving data: a zero-shot evaluation](https://github.com/Zhaor3/detr-driving-zero-shot)

**How well does the original, COCO-trained DETR detect road users in driving scenes it has never seen?**

Final project for ROB 535 (Self-Driving Cars: Perception and Control) at the University of Michigan, Fall 2026, with Chichung (Kim) Yiu and Zhaorui (Char) Zhang. We ran DETR and a Faster R-CNN baseline on KITTI and BDD100K with their public COCO weights and no training on driving data.

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/chart-detr-dark.svg">
    <img src="assets/chart-detr-light.svg" alt="Bar chart. AP on KITTI: DETR 24.7, Faster R-CNN 27.8. AP on BDD100K: DETR 22.6, Faster R-CNN 34.7. Time per image on KITTI: DETR 40 ms, Faster R-CNN 93 ms. On BDD100K: DETR 48 ms, Faster R-CNN 100 ms." width="100%">
  </picture>
</p>

- **My part:** the BDD100K runs, the failure analysis, the check of all team results, and the scripts that build the poster and the report.
- **The gap is in small objects and at night:** on small BDD100K objects DETR reaches 4.5 AP against 13.4 for the baseline, and from day to night it loses 42% of its AP.
- **Three recurring failure modes** of DETR on BDD100K: missed distant objects, a second "truck" box on cars, and boxes on the hood of the recording car.

`Python` · `PyTorch` · `DETR` · `Faster R-CNN` · `COCO metrics`

[Explore the results and the code →](https://github.com/Zhaor3/detr-driving-zero-shot) &nbsp; · &nbsp; [Report (PDF)](https://github.com/Zhaor3/detr-driving-zero-shot/blob/main/paper/ROB535_DETR_report.pdf) &nbsp; · &nbsp; [Poster (PDF)](https://github.com/Zhaor3/detr-driving-zero-shot/blob/main/poster/ROB535_DETR_poster.pdf)

---

### [Robotics and mechatronics portfolio](https://zhaor3.github.io/portfolio/)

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

---

## Languages

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/chart-languages-dark.svg">
    <img src="assets/chart-languages-light.svg" alt="Language share of each public repository. wheel-legged-sil-simulation: Python 63%, C++ 34%. tokenjar: C++ 97%. detr-driving-zero-shot: Python 82%. portfolio: TypeScript 94%." width="100%">
  </picture>
</p>

Python for simulation, analysis, and tooling. C++ for firmware and controller code. TypeScript for the portfolio site.

---

## Experience

- **Stella Robotics:** designed a tendon-routed robotic wrist for a dexterous hand.
- **RPI XAL Research Lab:** developed autonomous-vehicle actuation and wheel-speed sensing.
- **Tesla:** worked on thermal-system CAD redesign and sensor mounting.

Details, photos, and outcomes are on my [portfolio](https://zhaor3.github.io/portfolio/).

---

## Contact

**Open to Summer 2027 internships** in robotics, mechanical design, controls, and embedded systems.

[Email](mailto:ruoxiangzhao@gmail.com) &nbsp; · &nbsp; [LinkedIn](https://www.linkedin.com/in/ruoxiang-zhao-012108272) &nbsp; · &nbsp; [Portfolio](https://zhaor3.github.io/portfolio/) &nbsp; · &nbsp; [Résumé](https://zhaor3.github.io/portfolio/resume.pdf)
