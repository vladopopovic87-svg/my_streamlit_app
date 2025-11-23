import streamlit as st
from pulp import *
import random

st.title("Optimization Model with PuLP and Streamlit")

# Define stanja and varijante (from original code)
stanja = ["staro", "novo"]
varijante = [" bezodl", " saodl"]

# Streamlit sidebar for user input
st.sidebar.header("Model Parameters")
selected_stanje = st.sidebar.selectbox("Select State (stanje)", stanja)
selected_varijanta = st.sidebar.selectbox("Select Variant (varijanta)", varijante)

st.write(f"Running optimization for **Stanje**: `{selected_stanje}` and **Varijanta**: `{selected_varijanta}`")

# Main logic (adapted from the original notebook cell)
demand = {}
if selected_stanje == "staro":
    demand['komisioniranje1'] = [0, 10, 11, 11, 12, 0, 0, 0, 0, 0, 0, 0]
    demand['komisioniranje2'] = [0, 0, 0, 0, 0, 12, 13, 10, 14, 0, 0, 0]
    demand['komisioniranje3'] = [0, 0, 0, 0, 0, 0, 0, 0, 0, 13, 13, 12]
    demand['utovar'] = [0, 3, 2, 2, 0, 3, 3, 0, 2, 3, 0, 0]
    demand['istovar'] = [0, 2, 2, 2, 2, 2, 2, 2, 2, 2, 0, 0]
else: # novo stanje
    demand['komisioniranje1'] = [0, 10, 10, 10, 10, 0, 0, 0, 0, 0, 0, 0]
    demand['komisioniranje2'] = [0, 0, 0, 0, 0, 10, 8, 7, 14, 0, 0, 0]
    demand['komisioniranje3'] = [0, 0, 0, 0, 0, 0, 0, 0, 0, 14, 13, 13]
    demand['utovar'] = [0, 3, 2, 2, 0, 2, 3, 0, 2, 2, 0, 0]
    demand['istovar'] = [0, 2, 2, 2, 2, 2, 2, 2, 2, 2, 0, 0]

demand['control'] = []
for x in demand['istovar']:
    demand['control'].append(round(x * 0.5))

model = LpProblem("Cost minimising problem", LpMinimize)

profil_types = ['komisioner', 'kontrolor', 'viljuskarista']
activities = ['komisioniranje1', 'komisioniranje2', 'komisioniranje3', 'kontrola', 'utovar', 'istovar']
s = {}; s['komisioniranje1'] = ["k1"]; s['komisioniranje2'] = ['k2']; s['komisioniranje3'] = ['k3']; s['utovar'] = ['ut']; s['istovar'] = ['is']; s['kontrola'] = ['ka']
sp = {}; sp['komisioner'] = ["ks"]; sp['kontrolor'] = ["kr"]; sp['viljuskarista'] = ["vi"];

Oj = {}; Oj[1] = [4, 5, 6]; Oj[2] = [5, 6, 7]; Oj[3] = [6, 7, 8];

N = 12  # broj intervala (zapravo je 14)
M = 16  # broj smena(zapravo je 17)

N_set = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11]
M_set = [1, 2, 3, 6, 7, 8, 9, 10, 11, 12, 13]
M1_set = [1, 2, 3]; M2_set = [6, 7, 8, 9, 10, 11, 12, 13]

if selected_varijanta == " bezodl":
    st.write("Variant: **bez odlaganja**")
    ind_within = ['utovar', 'istovar', 'komisioniranje1', 'komisioniranje2', 'komisioniranje3']
    ind_until = []
    dep_within = ['kontrola']
    within = {}; within['utovar'] = 1; within['istovar'] = 1; within['kontrola'] = 1;
    within['komisioniranje1'] = 1; within['komisioniranje2'] = 1; within['komisioniranje3'] = 1;
else:
    st.write("Variant: **sa odlaganjem**")
    ind_within = ['utovar', 'istovar']
    ind_until = ['komisioniranje1', 'komisioniranje2', 'komisioniranje3']
    dep_within = ['kontrola']
    within = {}; within['utovar'] = 1; within['istovar'] = 2; within['kontrola'] = 1;
    until = {}; until['komisioniranje1'] = 5; until['komisioniranje2'] = 9; until['komisioniranje3'] = 12;

allowed = {}
allowed['komisioniranje1'] = ['komisioner', 'kontrolor', 'viljuskarista']
allowed['komisioniranje2'] = ['komisioner', 'kontrolor', 'viljuskarista']
allowed['komisioniranje3'] = ['komisioner', 'kontrolor', 'viljuskarista']
allowed['kontrola'] = ['kontrolor']
allowed['utovar'] = ['viljuskarista']
allowed['istovar'] = ['viljuskarista']

able = {}
able['komisioner'] = ['komisioniranje1', 'komisioniranje2', 'komisioniranje3']
able['kontrolor'] = ['komisioniranje1', 'komisioniranje2', 'komisioniranje3', 'kontrola']
able['viljuskarista'] = ['komisioniranje1', 'komisioniranje2', 'komisioniranje3', 'utovar', 'istovar']

able_ne = {}
able_ne['komisioner'] = []
able_ne['kontrolor'] = ['komisioniranje1', 'komisioniranje2', 'komisioniranje3']
able_ne['viljuskarista'] = ['komisioniranje1', 'komisioniranje2', 'komisioniranje3']

bij = {}
ct = {}
for j in M_set:
    for i in N_set:
        if j in M1_set:
            ct['komisioner', j] = 1.28; ct['kontrolor', j] = 1.6; ct['viljuskarista', j] = 1.4
            if j > i or i > j + 8:
                bij[(i, j)] = 0.00
            else:
                bij[(i, j)] = 1.00
        else:
            ct['komisioner', j] = 0.64; ct['kontrolor', j] = 0.8; ct['viljuskarista', j] = 0.7
            if j - 5 > i or i > j - 5 + 3:
                bij[(i, j)] = 0.00
            else:
                bij[(i, j)] = 1.00

yjz = LpVariable.dicts("u smeni z",
                                     ((j) for j in M_set),
                                     lowBound=0,
                                     cat='Integer')

yj = LpVariable.dicts("u smeni",
                                     ((j) for j in M_set),
                                     lowBound=0,
                                     upBound=1,
                                     cat='Integer')

ytj = LpVariable.dicts("u smeni profila",
                                     ((t, j) for t in profil_types for j in M_set),
                                     lowBound=0,
                                     cat='Integer')

yija = LpVariable.dicts("u intervalu",
                                     ((t, i, j, a) for t in profil_types for i in N_set for j in M_set for a in activities),
                                     lowBound=0,
                                     cat='Integer')

xaijk = LpVariable.dicts("u intervalu",
                                     ((a, i, j, k) for a in activities for i in N_set for j in M_set for k in N_set),
                                     lowBound=0,
                                     cat='Integer')

# Objective Function
model += (
    lpSum([
        ct[('komisioner', j)] * ytj[('komisioner', j)]
        + ct[('kontrolor', j)] * ytj[('kontrolor', j)]
        + ct[('viljuskarista', j)] * ytj[('viljuskarista', j)]
        for j in M_set]))

# Constraints (as in the original code)
# 2a
for a in ind_within:
    for i in N_set:
        model += lpSum([xaijk[a, i, j, k] * bij[k, j] for k in range(i, min(i + within[a], N)) for j in M_set]) == demand[a][i]
        model += lpSum([xaijk[a, i, j, k] for k in N_set for j in M_set]) == demand[a][i]
# 2b
for a in ind_until:
    for i in N_set:
        model += lpSum([xaijk[a, i, j, k] * bij[k, j] for k in range(i, until[a]) for j in M_set]) == demand[a][i]
# 2d sa=0.5
for a in dep_within:
    for k in N_set:
        model += lpSum([xaijk["istovar", i, j, k] for i in N_set for j in M_set]) * 0.5 <= lpSum([xaijk[a, k, j, k] * bij[k, j] for j in M_set])

# 3
for a in activities:
    for j in M_set:
        for k in N_set:
            model += lpSum([xaijk[a, i, j, k] for i in range(1, k + 1)]) == lpSum([yija[t, k, j, a] for t in allowed[a]])

# 4
for t in profil_types:
    for i in N_set:
        for j in M_set:
            model += lpSum([yija[t, i, j, a] for a in able[t]]) <= ytj[t, j]

# 5 q=30
for i in N_set:
    model += lpSum([yija[t, i, j, a] for t in profil_types for j in M_set for a in activities]) <= 40

# 6
for j in M1_set:
    for t in profil_types:
        model += lpSum([yija[t, i, j, a] * bij[i, j] for i in Oj[j] for a in activities]) <= 2 * ytj[t, j]

# 7 f-p=0.3
for t in profil_types:
    model += lpSum([ytj[t, j] for j in M2_set]) <= 0.3 * lpSum([ytj[t, j] for j in M_set])

# 8,9,10 broj smijena sa punim radnim vremenom ne smije biti veÄ‡i od 3 da ne bude previse, a ovih sa pola r.v. ne veÄ‡i od 1.
for j in M_set:
    model += lpSum([ytj[t, j] for t in profil_types]) <= 1000 * yj[j]

model += lpSum([yj[j] for j in M1_set]) <= 3
model += lpSum([yj[j] for j in M2_set]) <= 1

# 11 ukupan broj intervala u kojim radnici rade poslove koji im nisu primarni, mora biti manji od pola. vaÅ¾i samo za smjene sa punim radnim vremenom.
for j in M1_set:
    for t in profil_types:
        model += lpSum([yija[t, i, j, a] * bij[i, j] for i in N_set for a in able_ne[t]]) <= 0.5 * lpSum([yija[t, i, j, a] * bij[i, j] for i in N_set for a in able[t]])

# 12
for i in N_set:
    model += lpSum([ytj[t, j] * bij[i, j] for j in M1_set for t in profil_types]) >= 0.0000001 * lpSum([ytj[t, j] * bij[i, j] for j in M2_set for t in profil_types])

# Moved solving logic inside Streamlit app flow for interactive use
if st.button('Run Optimization'):
    with st.spinner('Solving optimization problem...'):
        model.solve(PULP_CBC_CMD(msg=0)) # msg=0 to suppress solver output in Streamlit console

    st.header("Optimization Results")
    if model.status == LpStatusOptimal:
        st.success(f"Optimal Objective Value: {value(model.objective)}")
        st.info(f"Solver Status: {LpStatus[model.status]}")
        #if st.checkbox("Show detailed variable values"):
        st.subheader("Variable Names:") # Add a subheader for clarity
        for v in model.variables():
          if v.varValue > 0:
            st.write(f"{v.name} = {v.varValue}") # Display all variable names
    elif model.status == LpStatusInfeasible:
        st.error(f"Solver Status: {LpStatus[model.status]} (No feasible solution found)")
    else:
        st.warning(f"Solver Status: {LpStatus[model.status]} (Solution might not be optimal or problem not solved)")

