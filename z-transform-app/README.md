# Z-Transform App

Compute and visualize **inverse Z-transforms** via partial fraction expansion using **SymPy**, **NumPy**, and **Matplotlib** — includes CLI examples, a Tkinter GUI, and a Streamlit app.

Part of the [fun-wt-maths](https://github.com/ASM0107/fun-wt-maths) collection ([live web pole-zero lab](https://asm0107.github.io/fun-wt-maths/)).

## Setup & Run

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt

python example_usage.py                      # Run CLI examples
python z_transform_gui.py                    # Launch Tkinter desktop GUI
streamlit run z_transform_streamlit_app.py   # Launch Streamlit web app
```
