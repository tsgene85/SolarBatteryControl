import numpy as np
import matplotlib.pyplot as plt
from scipy.optimize import linprog

# Example data (replace with real LA July data)
T = 24
prices = np.array([40,35,30,25,20,20,25,30,35,45,60,80,
                   100,120,110,90,70,50,40,35,30,30,35,40])  # $/MWh
solar = np.array([0,0,0,0,0,10,50,120,200,250,300,320,
                  310,290,200,100,30,0,0,0,0,0,0,0])  # kWh

E_max = 500   # battery capacity (kWh)
P_max = 100   # max charge/discharge rate (kW)
eff = 0.9     # round-trip efficiency

# Convert to linear programming problem
# Variables: [charge_0, charge_1, ..., charge_23, discharge_0, discharge_1, ..., discharge_23, E_0, E_1, ..., E_24]
n_vars = 2*T + T + 1  # charge, discharge, energy levels

# Objective: minimize cost
c = np.zeros(n_vars)
for t in range(T):
    c[t] = prices[t]      # charge cost
    c[T + t] = -prices[t] # discharge benefit

# Constraints matrix A and bounds
A_eq = []
b_eq = []

# Energy balance constraints
for t in range(T):
    row = np.zeros(n_vars)
    if t == 0:
        # E[0] = 0.5*E_max + (charge[0]*eff - discharge[0]/eff)
        row[0] = eff           # charge[0] coefficient
        row[T] = -1/eff        # discharge[0] coefficient
        row[2*T] = -1          # E[0] coefficient
        row[2*T + 1] = 1       # E[1] coefficient
        A_eq.append(row)
        b_eq.append(0.5*E_max)
    else:
        # E[t] = E[t-1] + (charge[t]*eff - discharge[t]/eff)
        row[t] = eff           # charge[t] coefficient
        row[T + t] = -1/eff    # discharge[t] coefficient
        row[2*T + t] = -1      # E[t] coefficient
        row[2*T + t + 1] = 1   # E[t+1] coefficient
        A_eq.append(row)
        b_eq.append(0)

A_eq = np.array(A_eq)
b_eq = np.array(b_eq)

# Bounds
bounds = []
# Charge bounds
for t in range(T):
    bounds.append((0, P_max))
# Discharge bounds
for t in range(T):
    bounds.append((0, P_max))
# Energy bounds
for t in range(T + 1):
    bounds.append((0, E_max))

# Solve
result = linprog(c, A_eq=A_eq, b_eq=b_eq, bounds=bounds, method='highs')

if result.success:
    # Extract results
    charge = result.x[:T]
    discharge = result.x[T:2*T]
    E = result.x[2*T:]
    
    # Plotting
    plt.figure(figsize=(12,6))
    plt.plot(prices, label="Electricity Price ($/MWh)")
    plt.plot(solar/10, label="Solar Generation (scaled)")
    plt.plot(discharge, label="Battery Discharge (kW)")
    plt.plot(E/10, label="Battery SoC (scaled)")
    plt.legend()
    plt.title("Battery Optimization in LA (No Net Metering)")
    plt.xlabel("Hour")
    plt.show()
else:
    print("Optimization failed:", result.message)
