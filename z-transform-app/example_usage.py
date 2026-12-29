"""
Example usage of the Z-transform tool via command line
This script demonstrates how to use the Z-transform tool's core functionality
without the GUI interface.
"""

import sys
from sympy import symbols, sympify
from z_transform_tool import run_inverse_z, plot_time_domain

z = symbols('z')

def main():
    """Process command line arguments or run in interactive mode."""
    if len(sys.argv) > 1:
        # Get expression from command line
        expr_str = sys.argv[1]
        process_expression(expr_str)
    else:
        # Interactive mode
        print("Z-Transform Inverter - Command Line Interface")
        print("-------------------------------------------")
        print("Type 'exit' or 'quit' to exit the program.")
        print("Enter Z-transform expressions to compute their inverse.")
        print("Examples:")
        print("  1/(z-0.5)")
        print("  z/(z-0.5)")
        print("  1/((z-0.5)*(z-0.8))")
        print("  z**(-2)/(1-0.7*z**(-1))")
        
        while True:
            try:
                user_input = input("\nEnter Z-transform expression: ")
                if user_input.lower() in ['exit', 'quit']:
                    break
                    
                if user_input.strip():
                    process_expression(user_input)
                    
            except KeyboardInterrupt:
                print("\nExiting...")
                break
            except Exception as e:
                print(f"Error: {e}")

def process_expression(expr_str):
    """Process a Z-transform expression and display results."""
    try:
        print(f"\nComputing inverse Z-transform of: {expr_str}")
        
        # Parse the expression
        expr = sympify(expr_str)
        
        # Compute inverse Z-transform
        terms = run_inverse_z(expr)
        
        # Display symbolic results
        print("\nInverse Z-Transform:")
        for A, a in terms:
            if a == 'impulse':
                print(f"  {A} * δ[n]")
            elif a == 'unknown':
                print(f"  Cannot map term: {A}")
            elif isinstance(a, str) and a.startswith('impulse_at_'):
                delay = a.split('_')[-1]
                print(f"  {A} * δ[n-{delay}]")
            else:
                print(f"  {A} * ({a})^n * u[n]")
        
        # Add summary representation
        print("\nComplete expression:")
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
        
        print(expr_str)
        
        # Plot result
        print("\nGenerating plot...")
        plot_time_domain(terms, N=20)
        
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    main()
