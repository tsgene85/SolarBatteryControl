#%%
from datetime import datetime, timedelta
import pandas as pd
import numpy as np
from meteostat import Point, Hourly
import cvxpy as cp

#%%

# 1. Define Cambridge location
location = Point(42.3736, -71.1097, 10)  # Cambridge, MA coordinates (lat, lon, elevation)

# 2. Download hourly data for a sample date (e.g., 2025-06-15)
start = datetime(2025, 6, 15)
end = start + timedelta(days=1)
data = Hourly(location, start, end)
data = data.fetch()
print(data.head())
print(data.iloc[0])
#%%

# Use 'tsun' (sunshine minutes) to approximate a solar generation estimate
# Normalize: sunshine 0–60 mins → scale to 0.0–1.0 of 5 kW
data['solar_kW'] = (data['tsun'].fillna(0) / 60.0) * 5.0

# 3. Define flat residential price (~$0.28/kWh) or simple profile
price = np.full(len(data), 0.2841)  # flat
#%%
# 4. Battery parameters
E_max, P_max, eta = 10.0, 5.0, 0.95
dt = 1.0
T = len(data)

# Decision variables
ch = cp.Variable(T, nonneg=True)
dis = cp.Variable(T, nonneg=True)
E = cp.Variable(T+1)

# Constraints
constraints = [E[0] == 5.0]  # initial SoC
for t in range(T):
    constraints += [E[t+1] == E[t] + (eta*ch[t] - dis[t]/eta)*dt]
constraints += [E >= 0, E <= E_max, ch <= P_max, dis <= P_max, E[T] == 5.0]

# Objective: minimize cost = sum(price * (dis*dt - ch*dt))
obj = cp.Minimize(cp.sum(cp.multiply(price, dis - ch) * dt))

# Solve
prob = cp.Problem(obj, constraints)
prob.solve()

# Output schedule
df = data.copy()
df['charge_kW'] = ch.value
df['discharge_kW'] = dis.value
df['SoC_kWh'] = E.value[:-1]
print(df[['solar_kW','charge_kW','discharge_kW','SoC_kWh']])
