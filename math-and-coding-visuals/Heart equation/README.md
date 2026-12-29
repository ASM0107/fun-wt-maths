# Heart Curve

Plots and animates the implicit heart equation:

$$(x^2 + y^2 - 1)^3 = x^2 y^3$$

Part of the [fun-wt-maths](https://github.com/ASM0107/fun-wt-maths) collection ([live web version](https://asm0107.github.io/fun-wt-maths/)).

## Preview

![Heart Curve Animation](heart_curve_animation.gif)

## Setup & Run

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python "heart equation.py"     # Static contour plot
python "heart animation.py"    # Generates heart_curve_animation.gif
```
