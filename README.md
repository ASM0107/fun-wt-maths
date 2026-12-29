# Fun wt Maths

An interactive math playground monorepo combining Python math/DSP visualizations with a zero-dependency browser studio in `web/` (configured for GitHub Pages via GitHub Actions).

## Interactive Web Playground (`web/`)

Open `web/index.html` locally (or deploy via GitHub Pages) to explore all **6 labs** in real time:

1. **3D Shape Rotator** — Drag-to-orbit & zoom Cube, Sphere, Torus, Helix, Klein Bottle, Möbius Strip, and 3D Parametric Knot with wireframe, depth-shaded, and point-cloud modes.
2. **Heart Curve Studio** — Live implicit heart contour `(scale · (x² + y² - 1))³ = x²y³` with pulsing animation, glow field, and parametric heart overlay.
3. **Polar Cardioid Tracer** — Animated `r = a + b · sin(kθ + φ)` explorer with presets (Cardioid, Limaçon, Rose curves, Butterfly, Spiral) and live `(θ, r, x, y)` readout.
4. **Graphing Calculator** — Multi-equation plotter with safe expression parser, pan/zoom, hover crosshair, tangent line `f'(x)`, and built-in scientific calculator.
5. **Z-Transform & Pole-Zero Lab** — Draggable pole on the Z-plane unit circle with live coupled **Impulse Response `h[n]`**, **Frequency Response `|H(e^{jω})|`**, stability indicator, and DSP presets.
6. **Maze Race** — Playable browser port of the Python curses maze game against a greedy AI path-seeker with adjustable wall density.

## Standalone Sub-Repositories

Each Python sub-project is also published as its own public repo with its own `README.md`, `.gitignore`, and `requirements.txt`:

| Sub-project | Repository | Key dependencies |
| :--- | :--- | :--- |
| **3D Shape Rotator** | https://github.com/ASM0107/3d-shape-rotator | `matplotlib`, `numpy` *(+ stdlib `tkinter`)* |
| **Heart Curve** | https://github.com/ASM0107/heart-curve | `matplotlib`, `numpy`, `pillow` |
| **Polar Heart** | https://github.com/ASM0107/polar-heart | `matplotlib`, `numpy`, `pillow` |
| **Graphing Calculator** | https://github.com/ASM0107/graphing-calculator | `matplotlib`, `numpy`, `sympy` *(+ stdlib `tkinter`)* |
| **Z-Transform App** | https://github.com/ASM0107/z-transform-app | `numpy`, `matplotlib`, `sympy`, `streamlit` |
| **Maze Race** | https://github.com/ASM0107/maze-race | `windows-curses` *(Windows only; stdlib `curses` elsewhere)* |
| **2.5D Fighter Prototype** | https://github.com/ASM0107/fighter-prototype | `pygame` |

## Python Source Archive

Each folder includes its own `README.md`, `requirements.txt`, and `.gitignore` (or install everything at once from the root `requirements.txt`).

- `math-and-coding-visuals/` *(category index in [`math-and-coding-visuals/README.md`](math-and-coding-visuals/README.md))*
  - `3D rotation/` — Tkinter + Matplotlib 3D shape rotator (`Rotating Cube.py`)
  - `Graphing calc/` — Tkinter + SymPy graphic calculator (`graphic calc.py`)
  - `Heart equation/` — Implicit heart contour & pulse animation GIF generator
  - `Polar Heart/` — Polar cardioid plot & tracing animation
  - `Bipolar Disorder/` — Curses terminal maze race (`game.py`)
- `z-transform-app/` — SymPy inverse Z-transform core logic, Tkinter GUI, and Streamlit app
- `fighter-prototype/` — Pygame 2.5D fighter prototype (`main.py`)

## Deployment

Pushing to `main` triggers [`.github/workflows/pages.yml`](.github/workflows/pages.yml) to deploy `./web` to GitHub Pages.

> Note: GitHub Pages on a **private** repository requires GitHub Pro, Team, or Enterprise. On a free plan, either switch the repository visibility to **public** or serve `web/` locally (`python -m http.server -d web 8080`).
