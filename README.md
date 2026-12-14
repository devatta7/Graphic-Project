# 🇪🇬 Egyptian Scene | مشهد مصري متحرك

> An animated 2D Egyptian landscape built with **Python**, **OpenGL**, and **GLUT**. Watch a camel caravan cross the desert while a sailboat moves along the Nile, beneath a changing Egyptian sky.
>
> مشهد ثنائي الأبعاد متحرك لمعالم مصرية: قافلة جمال تعبر الصحراء، ومركب شراعي يتحرك في النيل، مع تعاقب أوقات اليوم والليل.

<p align="center">
  <img alt="Python" src="https://img.shields.io/badge/Python-3.x-3776AB?logo=python&logoColor=white">
  <img alt="OpenGL" src="https://img.shields.io/badge/Graphics-OpenGL-5586A4?logo=opengl&logoColor=white">
  <img alt=" GLUT" src="https://img.shields.io/badge/Windowing-GLUT-6C5CE7">
  <img alt="Project" src="https://img.shields.io/badge/Project-Computer%20Graphics-E67E22">
</p>

---

## ✨ About the project

**Egyptian Scene** is a small interactive graphics project that draws a stylized Egyptian landscape in a 1000 × 600 window. The scene is composed from 2D OpenGL primitives and animated with a GLUT timer.

### 🏜️ What you’ll see

| Element | What it does |
| --- | --- |
| 🌅 Sky, sun & moon | The sky colors and lighting shift through day, sunset, night, and sunrise. The sun and moon travel across the horizon. |
| ✨ Stars & clouds | Stars appear at night and twinkle; clouds drift across the sky. |
| 🔺 Pyramids & dunes | Layered pyramid faces and a gently curved desert form the background. |
| 🌴 Palm trees | Palm leaves sway subtly as the animation runs. |
| 🐪 Camel caravan | Two animated camels walk across the desert and turn with the selected direction. |
| ⛵ Nile boat | A sailboat moves along the river, bobbing and rocking on the water. |
| 🇪🇬 Egyptian flag | A red, white, and black flag with a small golden eagle completes the landscape. |
| 🎛️ On-screen HUD | Displays animation speed, play state, current phase, and control reminders. |

## 🧰 Requirements

- Python 3
- PyOpenGL
- A working GLUT implementation (for example, FreeGLUT)
- A desktop environment with an OpenGL-capable graphics driver

## 🚀 Getting started

### 1. Get the project

```bash
git clone https://github.com/devatta7/Graphic-Project.git
cd Graphic-Project
```

### 2. Install Python packages

```bash
python -m pip install PyOpenGL PyOpenGL_accelerate
```

> **GLUT note:** `PyOpenGL` provides the Python bindings, but the GLUT runtime must also be available on your system. Install a FreeGLUT runtime for your operating system if one is not already installed. On Windows, make sure its DLL can be found by the application.

### 3. Run the scene

```bash
python egyptian_scene.py
```

The application opens in a **1000 × 600** window. Use the keyboard and mouse controls below while the window is focused.

## 🎮 Controls

| Input | Action |
| --- | --- |
| `Space` | Pause or resume the animation |
| `+` / `=` or `↑` | Increase animation speed |
| `-` or `↓` | Decrease animation speed |
| `A` | Turn automatic day/night progression on or off |
| `D` or **left-click** | Advance to the next time-of-day phase |
| `←` / `→` | Set the camel caravan’s direction |
| `B` or **right-click** | Reverse the boat’s direction |
| `R` | Reset the scene and animation settings |
| `Esc` | Exit the application |

The speed can be adjusted from **0.25× to 3.00×**. The automatic day/night cycle takes about **28 seconds** at the default speed.

## 🧩 How it works

The program draws a 2D orthographic scene with OpenGL. Shapes such as circles, triangles, lines, and quads are combined into the landscape and characters. A timer updates movement and animation state, then requests a redraw.

```mermaid
flowchart LR
    A[GLUT timer] --> B[Update animation state]
    B --> C[Day/night lighting]
    B --> D[Move clouds, camels & boat]
    C --> E[Draw scene]
    D --> E
    E --> F[Swap display buffers]
    F --> A
```

The day/night phase is driven by a continuous cycle angle. That value controls the sky gradient, the sun and moon positions, star visibility, and a color tint applied to scene elements. Keyboard and mouse callbacks update the animation settings and directions.

## 📁 Project structure

```text
Graphic-Project/
├── README.md           # Project overview, setup, and controls
└── egyptian_scene.py   # Drawing, animation, and input handling
```

The scene code is organized into drawing functions for the sky, desert, river, boat, palms, flag, and camel caravan, followed by the display, timer, and input callbacks.

## 👥 Team contribution areas

The source file groups the project work into these areas:

1. 🐪 Camel, legs, and caravan
2. ⛵ River and boat
3. 🔺 Pyramids, desert, and palm trees
4. 🌌 Sky, stars, sun, moon, and clouds
5. 🎛️ Main loop, timer, controls, text, and display

## 🛠️ Troubleshooting

- **`No module named OpenGL`:** install the Python packages with the `pip` command above.
- **GLUT/DLL or shared-library error:** install FreeGLUT for your operating system and ensure its runtime library is available to Python.
- **Window does not open or rendering fails:** check that you are running in a desktop session and that your graphics driver supports OpenGL.

## 📜 License

No license file is currently included. Contact the repository owner before reusing or redistributing this project.

---

<p align="center">
  Made with 🐫, 🌊, and a little bit of OpenGL
</p>
