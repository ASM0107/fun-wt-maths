"""
Z-Transform Streamlit Web Application
A web-based interface for computing inverse Z-transforms and visualizing results.
"""

import streamlit as st
import numpy as np
import matplotlib.pyplot as plt
from sympy import symbols, sympify
import io
import sys
import base64

# Add the current directory to the path so we can import the z_transform_tool module
sys.path.append('.')
from z_transform_tool import run_inverse_z, plot_time_domain

# Define z symbol
z = symbols('z')

def get_plot_as_base64(terms, N=20):
    """Generate a plot and return it as a base64 encoded string."""
    # Create a BytesIO buffer to store the plot
    buffer = io.BytesIO()
    
    # Calculate the time-domain signal
    n = np.arange(N)
    y = np.zeros(N)
    
    for A, a in terms:
        A = float(A) if hasattr(A, 'evalf') else A
        
        if a == 'impulse':
            y[0] += A
        elif a == 'unknown':
            continue  # Skip unknown terms in the plot
        elif isinstance(a, str) and a.startswith('impulse_at_'):
            delay = int(a.split('_')[-1])
            if delay < N:
                y[delay] += A
        else:
            # Convert to float for numpy operations
            try:
                a_val = float(a) if hasattr(a, 'evalf') else a
                y += A * (a_val ** n)
            except (TypeError, ValueError) as e:
                print(f"Error plotting term {A}*{a}^n: {e}")
    
    # Create the plot
    plt.figure(figsize=(10, 6))
    plt.stem(n, y, use_line_collection=True)
    plt.grid(True)
    plt.xlabel('n')
    plt.ylabel('x[n]')
    plt.title('Inverse Z-Transform')
    
    # Add sequence formula as text
    formula_text = "x[n] = "
    for i, (A, a) in enumerate(terms):
        if a == 'impulse':
            formula_text += f"{A}δ[n]"
        elif a == 'unknown':
            formula_text += f"(Unknown term: {A})"
        elif isinstance(a, str) and a.startswith('impulse_at_'):
            delay = a.split('_')[-1]
            formula_text += f"{A}δ[n-{delay}]"
        else:
            formula_text += f"{A}({a})^n u[n]"
        
        if i < len(terms) - 1:
            formula_text += " + "
    
    plt.figtext(0.5, 0.01, formula_text, ha='center', fontsize=12)
    plt.tight_layout(rect=[0, 0.05, 1, 1])
    
    # Save the plot to the buffer
    plt.savefig(buffer, format='png')
    plt.close()
    
    # Encode the buffer's contents as a base64 string
    buffer.seek(0)
    img_str = base64.b64encode(buffer.read()).decode()
    
    return img_str

def create_ztransform_guide():
    """Create a guide about Z-transforms."""
    st.header("Z-Transform Guide")
    
    st.subheader("What is the Z-Transform?")
    st.write("""
    The Z-transform converts a discrete-time signal into a complex frequency domain representation. 
    It is similar to the Laplace transform for continuous-time signals.
    """)
    
    st.subheader("Basic Z-Transform Pairs")
    st.write("""
    - Unit impulse δ[n]: Z{δ[n]} = 1
    - Unit step u[n]: Z{u[n]} = z/(z-1)
    - Exponential a^n u[n]: Z{a^n u[n]} = z/(z-a)
    - Delayed impulse δ[n-k]: Z{δ[n-k]} = z^(-k)
    """)
    
    st.subheader("Input Syntax")
    st.write("""
    - Use z as the variable
    - Use * for multiplication: 3*z
    - Use ** for powers: z**2 or z**(-1)
    - Fractions: (z+1)/(z-0.5)
    - Complex numbers: 1/(z-(0.7+0.3j))
    """)
    
    st.write("""
    This application computes the inverse Z-transform using partial fraction expansion 
    and plots the resulting discrete-time signal.
    """)

def show_examples():
    """Display example Z-transforms."""
    examples = {
        "Basic: 1/(z-0.5)": "1/(z-0.5)",
        "Basic: z/(z-0.5)": "z/(z-0.5)",
        "Two Poles: 1/((z-0.5)*(z-0.8))": "1/((z-0.5)*(z-0.8))",
        "Cosine: z**2/(z**2 - 2*0.8*z + 1)": "z**2/(z**2 - 2*0.8*z + 1)",
        "Delay: z**(-2)/(1-0.7*z**(-1))": "z**(-2)/(1-0.7*z**(-1))"
    }
    
    selected_example = st.selectbox("Select an example", list(examples.keys()))
    
    if st.button("Use this example"):
        return examples[selected_example]
    return None

def main():
    """Main function to run the Streamlit app."""
    # Set page config
    st.set_page_config(
        page_title="Z-Transform Inverter",
        page_icon="📊",
        layout="wide",
    )
    
    # App title and description
    st.title("Z-Transform Inverter")
    st.write("A web tool for computing inverse Z-transforms and visualizing the results")
    
    # Add tabs for main functionality and guide
    tab_main, tab_examples, tab_guide = st.tabs(["Z-Transform Calculator", "Examples", "Z-Transform Guide"])
    
    with tab_main:
        st.header("Input Z-Transform Expression")
        
        # Input for Z-transform expression
        expr_str = st.text_input(
            "Enter Z-transform expression",
            placeholder="e.g., (z**2 + 2*z + 3)/((z - 1)*(z - 2)) or 1/(1 - 0.5*z**-1)"
        )
        
        # Parameters
        col1, col2 = st.columns(2)
        with col1:
            N = st.slider("Number of points to plot", min_value=5, max_value=50, value=20)
        
        # Compute button
        if st.button("Compute Inverse Z-Transform", type="primary"):
            if not expr_str:
                st.error("Please enter a Z-transform expression")
            else:
                try:
                    with st.spinner("Computing inverse Z-transform..."):
                        # Parse the expression
                        expr = sympify(expr_str)
                        
                        # Compute inverse Z-transform
                        terms = run_inverse_z(expr)
                        
                        # Display results
                        st.subheader("Inverse Z-Transform Result:")
                        
                        # Display individual terms
                        st.write("##### Terms:")
                        for A, a in terms:
                            if a == 'impulse':
                                st.write(f"- {A} × δ[n]")
                            elif a == 'unknown':
                                st.write(f"- Cannot map term: {A}")
                            elif isinstance(a, str) and a.startswith('impulse_at_'):
                                delay = a.split('_')[-1]
                                st.write(f"- {A} × δ[n-{delay}]")
                            else:
                                st.write(f"- {A} × ({a})^n × u[n]")
                        
                        # Display complete expression
                        st.write("##### Complete expression:")
                        expr_str = "x[n] = "
                        for i, (A, a) in enumerate(terms):
                            if a == 'impulse':
                                expr_str += f"{A}δ[n]"
                            elif a == 'unknown':
                                expr_str += f"(Unknown term: {A})"
                            elif isinstance(a, str) and a.startswith('impulse_at_'):
                                delay = a.split('_')[-1]
                                expr_str += f"{A}δ[n-{delay}]"
                            else:
                                expr_str += f"{A}({a})^n u[n]"
                            
                            if i < len(terms) - 1:
                                expr_str += " + "
                        
                        st.latex(expr_str.replace("δ", "\\delta").replace("u[n]", "u[n]"))
                        
                        # Generate and display plot
                        st.subheader("Time Domain Representation:")
                        img_str = get_plot_as_base64(terms, N)
                        st.image(f"data:image/png;base64,{img_str}", use_column_width=True)
                        
                except Exception as e:
                    st.error(f"Error: {str(e)}")
    
    with tab_examples:
        st.header("Example Z-Transforms")
        example_expr = show_examples()
        if example_expr:
            st.session_state.example_selected = example_expr
            st.success(f"Example '{example_expr}' selected! Go to the Z-Transform Calculator tab and click Compute.")
            # Set the value in the main tab
            st.session_state.expr_input = example_expr
    
    with tab_guide:
        create_ztransform_guide()
    
    # Footer
    st.sidebar.header("About")
    st.sidebar.info(
        """
        Z-Transform Inverter Web App
        
        This application computes the inverse Z-transform of expressions and visualizes the results.
        
        For more information, visit the "Z-Transform Guide" tab.
        """
    )

if __name__ == "__main__":
    main()
