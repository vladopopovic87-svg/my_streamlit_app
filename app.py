
import streamlit as st
from pulp import *
import random
import pandas as pd
from collections import defaultdict

st.title("Optimization Model with PuLP and Streamlit")

# Define stanja and varijante for sidebar selection
stanja_options = ["staro", "novo"]
varijante_options = ["bezodl", "saodl"]

# Streamlit sidebar for user input
st.sidebar.header("Model Parameters")
selected_stanje = st.sidebar.selectbox("Select State (stanje)", stanja_options)
selected_varijanta = st.sidebar.selectbox("Select Variant (varijanta)", varijante_options)

# Define initial demand data based on 'stanje'
initial_demand_staro = {
    'komisioniranje1': [0, 10, 11, 11, 12, 0, 0, 0, 0, 0, 0, 0],
    'komisioniranje2': [0, 0, 0, 0, 0, 12, 13, 10, 14, 0, 0, 0],
    'komisioniranje3': [0, 0, 0, 0, 0, 0, 0, 0, 0, 13, 13, 12],
    'utovar': [0, 3, 2, 2, 0, 3, 3, 0, 2, 3, 0, 0],
    'istovar': [0, 2, 2, 2, 2, 2, 2, 2, 2, 2, 0, 0]
}
initial_demand_novo = {
    'komisioniranje1': [0, 10, 10, 10, 10, 0, 0, 0, 0, 0, 0, 0],
    'komisioniranje2': [0, 0, 0, 0, 0, 10, 8, 7, 14, 0, 0, 0],
    'komisioniranje3': [0, 0, 0, 0, 0, 0, 0, 0, 0, 14, 13, 13],
    'utovar': [0, 3, 2, 2, 0, 2, 3, 0, 2, 2, 0, 0],
    'istovar': [0, 2, 2, 2, 2, 2, 2, 2, 2, 2, 0, 0]
}

def get_demand_for_state(stanje):
    if stanje == "staro":
        return {k: list(v) for k, v in initial_demand_staro.items()}
    else:
        return {k: list(v) for k, v in initial_demand_novo.items()}

# N_set is used for intervals 1-11
N_set_display = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11]

# Get the base demand for the selected state
base_demand = get_demand_for_state(selected_stanje)

# Convert demand to a DataFrame for Streamlit's data_editor
# We take slices [1:] because N_set starts from 1, and the demand lists are 0-indexed
# with index 0 seemingly unused for intervals 1-11.
initial_df_data = {activity: base_demand[activity][1:] for activity in base_demand.keys()}
df_demand_editable = pd.DataFrame(initial_df_data, index=N_set_display)

st.subheader("Edit Demand per Interval")
# Use st.data_editor for an editable table
edited_df_demand = st.data_editor(df_demand_editable, num_rows="fixed", use_container_width=True)

# Recalculate 'control' demand based on the (potentially edited) 'istovar' column
edited_df_demand['control'] = (edited_df_demand['istovar'] * 0.5).apply(round)

# Convert the edited DataFrame back to the dictionary format for the optimization model
# Prepend 0 to each list to match the original 0-indexed demand structure expected by the model.
final_demand_for_model = {}
for col in edited_df_demand.columns:
    final_demand_for_model[col] = [0] + edited_df_demand[col].tolist()

# Streamlit button to run the optimization
if st.button('Run Optimization'):
    st.write(f"Running optimization for **Stanje**: `{selected_stanje}` and **Varijanta**: `{selected_varijanta}`")

    # Use the demand data from the editable table
    demand = final_demand_for_model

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

    if selected_varijanta == "bezodl":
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

    ytija = LpVariable.dicts("u intervalu",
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
                model += lpSum([xaijk[a, i, j, k] for i in range(1, k + 1)]) == lpSum([ytija[t, k, j, a] for t in allowed[a]])

    # 4
    for t in profil_types:
        for i in N_set:
            for j in M_set:
                model += lpSum([ytija[t, i, j, a] for a in able[t]]) <= ytj[t, j]

    # 5 q=30
    for i in N_set:
        model += lpSum([ytija[t, i, j, a] for t in profil_types for j in M_set for a in activities]) <= 40

    # 6
    for j in M1_set:
        for t in profil_types:
            model += lpSum([ytija[t, i, j, a] * bij[i, j] for i in Oj[j] for a in activities]) <= 2 * ytj[t, j]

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
            model += lpSum([ytija[t, i, j, a] * bij[i, j] for i in N_set for a in able_ne[t]]) <= 0.5 * lpSum([ytija[t, i, j, a] * bij[i, j] for i in N_set for a in able[t]])

    # 12
    for i in N_set:
        model += lpSum([ytj[t, j] * bij[i, j] for j in M1_set for t in profil_types]) >= 0.0000001 * lpSum([ytj[t, j] * bij[i, j] for j in M2_set for t in profil_types])

    with st.spinner('Solving optimization problem...'):
        model.solve(PULP_CBC_CMD(msg=0)) # msg=0 to suppress solver output in Streamlit console

    Ms=[]; Ms.append(M1_set); Ms.append(M2_set)
    smjena_output = defaultdict(list)
    if model.status == LpStatusOptimal:
      for M in Ms:
        for j in M:
            if M is M1_set:
              i_range=range(j,j+9)
            else:
              i_range=range(j-5,j-5+4)
            for t in profil_types:
                for i in i_range:
                    kraj=0
                    broj_usmjeni=int(ytj[t,j].varValue)
                    for a in activities:
                        broj_uintervalu=int(ytija[t,i,j,a].varValue)
                        if broj_uintervalu > 0:
                            pocetak=kraj+1;kraj=kraj+broj_uintervalu
                            for k in range(pocetak,kraj+1):
                                smjena_output[j,t,k].append(s[a][0])
                    for b_idx in range(kraj+1,broj_usmjeni+1):
                        smjena_output[j,t,b_idx].append(0)

        for j in M:
            for t in profil_types:
                d={}; balance_loop_active=True
                broj_usmjeni=int(ytj[t,j].varValue)
                while balance_loop_active:
                    if j in M1_set:
                      for k in range(1,broj_usmjeni+1):
                          if len(smjena_output[j,t,k]) >= 6:
                              d[k]=smjena_output[j,t,k][3:6].count(0)
                          else:
                              d[k] = 0
                    else:
                      for k in range(1,broj_usmjeni+1):
                          d[k]=smjena_output[j,t,k].count(0)

                    if len(d.keys()) > 0:
                        (max_kljuc, max_v)=max(d.items(), key=lambda k_v: k_v[1])
                        (min_kljuc, min_v)=min(d.items(), key=lambda k_v: k_v[1])

                        balance_loop_active=False
                        if max_v-min_v > 1:
                                balance_loop_active=True
                                if smjena_output[j,t,max_kljuc] and smjena_output[j,t,min_kljuc]: # Check if lists are not empty
                                    if len(smjena_output[j,t,max_kljuc]) >= 6 and len(smjena_output[j,t,min_kljuc]) >= 6: # Ensure index 3,4,5 exist
                                        if smjena_output[j,t,max_kljuc][3]==0:
                                            smjena_output[j,t,max_kljuc][3]=smjena_output[j,t,min_kljuc][3]
                                            smjena_output[j,t,min_kljuc][3]=0

                                        elif smjena_output[j,t,max_kljuc][4]==0:
                                            smjena_output[j,t,max_kljuc][4]=smjena_output[j,t,min_kljuc][4]
                                            smjena_output[j,t,min_kljuc][4]=0

                                        elif smjena_output[j,t,max_kljuc][5]==0:
                                            smjena_output[j,t,max_kljuc][5]=smjena_output[j,t,min_kljuc][5]
                                            smjena_output[j,t,min_kljuc][5]=0
                    else:
                        balance_loop_active=False

    # Display Results
    st.header("Optimization Results")
    if model.status == LpStatusOptimal:
        st.success(f"Optimal Objective Value: {value(model.objective):.2f}")
        st.info(f"Solver Status: {LpStatus[model.status]}")

        st.subheader("Employees per Shift and Profile (ytj)")
        ytj_data = []
        for j in M_set:
          for t in profil_types:
                if value(ytj[(t, j)]) > 0:
                    ytj_data.append({"Shift": j, "Profile": t,  "Count": value(ytj[(t, j)])})
        if ytj_data:
            df_ytj = pd.DataFrame(ytj_data)
            st.dataframe(df_ytj)
        else:
            st.write("No ytj variables with non-zero values.")

        st.subheader("Shift Allocation Timetable (smjena)")
        max_rows1=9;max_rows2=4
        df = pd.DataFrame(index=range(1, 14+1))
        rbkolone = 0

        for j in M_set:
            for t in profil_types:
                broj_usmjeni = int(ytj[t, j].varValue)
                for k in range(1, broj_usmjeni + 1):
                    col_name = f"Kolona_{rbkolone+k}"
                    df.loc[1, col_name] = sp[t][0]  # prva Ä‡elija s profilom
                    if j in M1_set:
                      for i in range(0, max_rows1):
                          if (j+i+1) <= 14 and (j,t,k) in smjena_output and i < len(smjena_output[j,t,k]): # Added boundary check
                            df.loc[j+i+1, col_name] = smjena_output[j, t, k][i]
                          else:
                            df.loc[j+i+1, col_name] = "" # Placeholder for missing data
                    else:
                      for i in range(0, max_rows2):
                          if (j-5+i+1) <= 14 and (j,t,k) in smjena_output and i < len(smjena_output[j,t,k]): # Added boundary check
                            df.loc[j-5+i+1, col_name] = smjena_output[j, t, k][i]
                          else:
                            df.loc[j-5+i+1, col_name] = "" # Placeholder for missing data

                rbkolone += broj_usmjeni

        st.dataframe(df.style.hide(axis="columns").hide(axis="index"))

        st.subheader("Total activities per interval (Demanded vs. Realized)")
        activity_per_interval = defaultdict(lambda: defaultdict(float))
        for i in N_set:
                    for a in activities:
                        total_activity_for_interval_and_activity = 0
                        for t in profil_types:
                            for j in M_set:
                                if (t, i, j, a) in ytija and ytija[(t, i, j, a)].varValue is not None:
                                    total_activity_for_interval_and_activity += ytija[(t, i, j, a)].varValue
                        activity_per_interval[i][a] = total_activity_for_interval_and_activity

        df_data = []
        for i in sorted(activity_per_interval.keys()):
                    row_data = {"Interval": i}
                    for a in activities:
                        row_data[f"{a}_rasporedjeno"] = activity_per_interval[i][a]
                        demanded_value = 0
                        demand_index = i

                        if a in demand:
                            if demand_index < len(demand[a]):
                                demanded_value = demand[a][demand_index]
                        elif a == 'kontrola':
                            if 'control' in demand and demand_index < len(demand['control']): # Make sure 'control' is handled correctly
                                demanded_value = demand['control'][demand_index]

                        row_data[f"{a}_zahtjevano"] = demanded_value
                    df_data.append(row_data)

        df_activities_by_interval = pd.DataFrame(df_data).set_index("Interval")

        ordered_columns = []
        for a in activities:
                    ordered_columns.append(f"{a}_zahtjevano")
                    ordered_columns.append(f"{a}_rasporedjeno")

        df_activities_by_interval = df_activities_by_interval[ordered_columns]
        st.dataframe(df_activities_by_interval)

        if st.checkbox("Show all PuLP variables with non-zero values"):
            st.subheader("All Non-Zero PuLP Variables")
            for v in model.variables():
                if v.varValue is not None and v.varValue > 0:
                    st.write(f"{v.name} = {v.varValue}")


    elif model.status == LpStatusInfeasible:
        st.error(f"Solver Status: {LpStatus[model.status]} (No feasible solution found)")
    else:
        st.warning(f"Solver Status: {LpStatus[model.status]} (Solution might not be optimal or problem not solved)")

