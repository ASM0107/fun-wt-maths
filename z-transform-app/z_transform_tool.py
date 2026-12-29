"""
Z-Transform Tool - Core Logic
This module contains the core functionality for computing inverse Z-transforms
and plotting the results.
"""

import numpy as np
import matplotlib.pyplot as plt
from sympy import symbols, apart, Symbol, sympify, simplify, expand, collect
from sympy.polys.polytools import factor

z = symbols('z')

def partial_fraction_expansion(expr):
    """Perform partial fraction decomposition on the input expression."""
    return apart(expr, z)

def identify_terms(expr):
    """
    Identify and extract terms from the partial fraction expansion.
    Returns a list of tuples (coefficient, base).
    """
    expanded = expand(expr)
    terms = []
    
    # Check for constant term (impulse)
    if expanded.is_constant():
        return [(expanded, 'impulse')]
    
    # Handle polynomials in z (impulses at different time points)
    if expanded.is_polynomial(z):
        poly_terms = []
        poly_expanded = expand(expanded)
        for i in range(20):  # Limit to reasonable powers
            coef = poly_expanded.coeff(z, i)
            if coef != 0:
                poly_terms.append((coef, f"impulse_at_{i}"))
        if poly_terms:
            return poly_terms
    
    # Try partial fraction decomposition
    try:
        pf_expr = partial_fraction_expansion(expr)
        
        # If it's a sum, break it into terms
        if pf_expr.is_Add:
            summands = pf_expr.as_ordered_terms()
        else:
            summands = [pf_expr]
        
        for term in summands:
            coef_base_pair = extract_coefficient_and_base(term)
            if coef_base_pair:
                terms.append(coef_base_pair)
            else:
                terms.append((term, 'unknown'))
                
    except Exception as e:
        # If partial fraction fails, try to extract terms directly
        print(f"Partial fraction expansion failed: {e}")
        terms.append((expr, 'unknown'))
    
    return terms

def extract_coefficient_and_base(term):
    """Extract coefficient and base from a term like A/(1 - a*z^-1)."""
    # Try to convert to the form A/(1 - a*z^-1)
    try:
        # Handle terms with z in numerator by normalizing
        if term.is_Pow and term.args[0] == z:
            delay = term.args[1]
            return (1, f"impulse_at_{-delay}")
            
        # Standard case: A/(z - a)
        if term.is_Mul:
            factors = term.as_ordered_factors()
            coef = 1
            base_terms = []
            
            for factor in factors:
                if factor.is_Pow and z in factor.args[0].free_symbols:
                    if factor.args[1] < 0:  # z^-n term
                        delay = -factor.args[1]
                        return (coef, f"impulse_at_{delay}")
                elif z in factor.free_symbols:
                    base_terms.append(factor)
                else:
                    coef *= factor
                    
            if base_terms:
                base_expr = 1
                for base_term in base_terms:
                    base_expr *= base_term
                    
                # Try to extract a/(z - b) form
                num, den = base_expr.as_numer_denom()
                
                if z in den.free_symbols:
                    # Handle 1/(z - a) which gives a^n
                    if den.is_Add:
                        terms = den.as_ordered_terms()
                        z_coef = 0
                        const = 0
                        
                        for t in terms:
                            if z in t.free_symbols:
                                z_coef = t/z
                            else:
                                const = t
                                
                        if z_coef and const:
                            base = -const/z_coef
                            # For 1/(z - a), the coefficient needs to be adjusted
                            if num == 1:
                                return (coef, base)
                            else:
                                return (coef * num, base)
                    
                    # Direct division to find pole
                    elif den.has(z):
                        den_expanded = expand(den)
                        if den_expanded.is_polynomial(z) and den_expanded.degree(z) == 1:
                            # For az + b form, find the value where it equals zero: -b/a
                            a = den_expanded.coeff(z, 1)
                            b = den_expanded.coeff(z, 0)
                            base = -b/a
                            
                            # Adjust the coefficient
                            if num == 1:
                                return (coef, base)
                            else:
                                return (coef * num, base)
        
        # Direct fraction form
        elif term.is_Pow and term.args[1] == -1:  # 1/denominator
            den = term.args[0]
            if den.is_Add and z in den.free_symbols:
                z_term = None
                const_term = 0
                
                for t in den.args:
                    if z in t.free_symbols:
                        z_term = t
                    else:
                        const_term += t
                        
                if z_term and z_term.has(z) and const_term:
                    if z_term.is_Mul:
                        for factor in z_term.args:
                            if factor == z:
                                z_coef = z_term / z
                                base = -const_term / z_coef
                                return (1, base)
                    elif z_term == z:
                        base = -const_term
                        return (1, base)
    
    except Exception as e:
        print(f"Error extracting coefficient and base: {e}")
    
    return None

def run_inverse_z(expr):
    """
    Compute the inverse Z-transform of the given expression.
    Returns a list of tuples (coefficient, base).
    """
    # Convert to proper Z-domain form if needed
    if not isinstance(expr, Symbol) and z in expr.free_symbols:
        return identify_terms(expr)
    else:
        return [(expr, 'impulse')]

def plot_time_domain(terms, N=20):
    """
    Plot the time-domain representation of the identified terms.
    
    Args:
        terms: List of (coefficient, base) tuples
        N: Number of points to plot
    """
    n = np.arange(N)
    y = np.zeros(N)
    
    # Calculate the time-domain signal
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
    plt.show()

if __name__ == "__main__":
    # Test with simple examples
    test_expr = 1 / (1 - 0.5 * z**-1)
    result = run_inverse_z(test_expr)
    print(f"Test expression: {test_expr}")
    print(f"Inverse Z-transform: {result}")
    plot_time_domain(result)
