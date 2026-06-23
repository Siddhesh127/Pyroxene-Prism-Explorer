# Phase 2.2 Ribbon Surface Version
# Generated from Phase21.
# Add the functions below into your Phase21 code and call
# add_equilibrium_surfaces(fig, equilibrium_df)
# after add_equilibrium_boundaries(...).

import pandas as pd
import numpy as np
import plotly.graph_objects as go

# ==========================================================
# PHASE 2.0 SETTINGS
# ==========================================================

MEASURED_DATA_FILE = "pyroxene_data.xlsx"
DATABASE_FILE = "master_equilibrium_database.xlsx"

SELECTED_PRESSURE = 5.0

TEMP_MIN = None
TEMP_MAX = None

SHOW_MEASURED_DATA = True
SHOW_THERMOCALC_DATA = True
SHOW_EQUILIBRIUM_BOUNDARIES = True

SURFACE_OPACITY = 0.25
RESAMPLE_POINTS = 100
SHOW_EQUILIBRIUM_VOLUMES = True

DATASET_FILTER = None

# ==========================================================
# PRISM GEOMETRY
# ==========================================================

VERTICES = np.array([
    [0.0, 0.0, 900],
    [4.0, 0.0, 900],
    [3.0, 2.0, 900],
    [1.0, 2.0, 900],
    [0.0, 0.0, 1300],
    [4.0, 0.0, 1300],
    [3.0, 2.0, 1300],
    [1.0, 2.0, 1300]
])

LABELS = ["En","Fs","Hd","Di","En","Fs","Hd","Di"]

EDGES = [
    (0,1),(1,2),(2,3),(3,0),
    (4,5),(5,6),(6,7),(7,4),
    (0,4),(1,5),(2,6),(3,7)
]

def load_dataset(filename):
    if filename.lower().endswith(".csv"):
        return pd.read_csv(filename)
    return pd.read_excel(filename)

def load_thermocalc_database(filename):
    if filename.lower().endswith(".csv"):
        return pd.read_csv(filename)
    return pd.read_excel(filename)

def validate_dataset(df):
    required = ["Sample","En","Fs","Di","Hd","Pyroxene_type"]

    for col in required:
        if col not in df.columns:
            raise ValueError(f"Missing column: {col}")

    valid_rows = []
    invalid_samples = []

    for i, row in df.iterrows():
        total = row["En"] + row["Fs"] + row["Di"] + row["Hd"]

        if total <= 0:
            invalid_samples.append(row["Sample"])
        else:
            valid_rows.append(i)

    return df.loc[valid_rows].copy(), invalid_samples

def map_pyroxene(en, fs, di, hd):
    total = en + fs + di + hd

    en = en / total
    fs = fs / total
    di = di / total
    hd = hd / total

    x = 4 * (fs + 0.5 * hd)
    y = 2 * (di + hd)

    return x, y

def process_dataset(df):
    xs = []
    ys = []
    totals = []

    for _, row in df.iterrows():
        total = row["En"] + row["Fs"] + row["Di"] + row["Hd"]

        x, y = map_pyroxene(
            row["En"],
            row["Fs"],
            row["Di"],
            row["Hd"]
        )

        xs.append(x)
        ys.append(y)
        totals.append(total)

    df["x"] = xs
    df["y"] = ys
    df["Total"] = totals
    df["Pyroxene_type"] = df["Pyroxene_type"].astype(str).str.strip().str.replace(r"\s+", " ", regex=True)

    return df


def map_to_trapezium(x, y):
    A = np.array([0.0, 0.0])
    B = np.array([4.0, 0.0])
    C = np.array([3.0, 2.0])
    D = np.array([1.0, 2.0])

    p = (
        (1 - x) * (1 - y) * A +
        x * (1 - y) * B +
        x * y * C +
        (1 - x) * y * D
    )

    return p[0], p[1]

def map_equilibrium_coordinates(df):
    xs = []
    ys = []

    for _, row in df.iterrows():
        x_m, y_m = map_to_trapezium(row["X"], row["Y"])
        xs.append(x_m)
        ys.append(y_m)

    df = df.copy()
    df["X_plot"] = xs
    df["Y_plot"] = ys
    return df


def filter_pressure(df, pressure):
    return df[np.isclose(df["Pressure_kbar"], pressure)].copy()

def filter_temperature(df):
    if TEMP_MIN is not None:
        df = df[df["Temperature_C"] >= TEMP_MIN]

    if TEMP_MAX is not None:
        df = df[df["Temperature_C"] <= TEMP_MAX]

    return df

def filter_datasets(df):
    if DATASET_FILTER is None:
        return df

    return df[df["Dataset"].isin(DATASET_FILTER)].copy()

def add_prism(fig):
    x = VERTICES[:,0]
    y = VERTICES[:,1]
    z = VERTICES[:,2]

    fig.add_trace(
        go.Mesh3d(
            x=x,y=y,z=z,
            opacity=0.15,
            color="lightgrey",
            i=[0,0,0,4,4,5,1,2,0,0,1,2],
            j=[1,2,3,5,6,6,5,6,1,4,5,6],
            k=[2,3,1,6,7,7,4,7,4,5,6,7],
            showlegend=False
        )
    )

    for a,b in EDGES:
        fig.add_trace(
            go.Scatter3d(
                x=[VERTICES[a,0],VERTICES[b,0]],
                y=[VERTICES[a,1],VERTICES[b,1]],
                z=[VERTICES[a,2],VERTICES[b,2]],
                mode="lines",
                line=dict(width=5,color="black"),
                showlegend=False
            )
        )

    fig.add_trace(
        go.Scatter3d(
            x=VERTICES[:,0],
            y=VERTICES[:,1],
            z=VERTICES[:,2],
            mode="text",
            text=LABELS,
            showlegend=False
        )
    )

def add_measured_trajectories(fig, df):
    for traj in sorted(df["Trajectory"].unique()):
        sub = df[df["Trajectory"] == traj].sort_values("T", ascending=False)

        fig.add_trace(
            go.Scatter3d(
                x=sub["x"],
                y=sub["y"],
                z=sub["T"],
                mode="lines",
                name=f"{traj} Path",
                line=dict(width=6)
            )
        )


def add_measured_points(fig, df):
    symbols = {
        "Augite":"circle",
        "Pigeonite":"diamond",
        "Orthopyroxene":"square"
    }

    colors = [
        "#1f77b4","#ff7f0e","#2ca02c","#d62728","#9467bd",
        "#8c564b","#e377c2","#7f7f7f","#bcbd22","#17becf"
    ]

    for idx, sample in enumerate(sorted(df["Sample"].unique())):

        sub = df[df["Sample"] == sample]
        ptype = str(sub.iloc[0]["Pyroxene_type"]).strip()

        fig.add_trace(
            go.Scatter3d(
                x=sub["x"],
                y=sub["y"],
                z=[1100] * len(sub),
                mode="markers+text",
                text=sub["Sample"],
                textposition="top center",
                name=sample,
                marker=dict(
                    size=8,
                    symbol=symbols.get(ptype, "circle"),
                    color=colors[idx % len(colors)]
                )
            )
        )

def add_equilibrium_boundaries(fig, df):
    closed_datasets = {"dataPoints3"}

    for ds in sorted(df["Dataset"].unique()):
        dataset = df[df["Dataset"] == ds]

        for temp in sorted(dataset["Temperature_C"].unique()):
            sub = dataset[dataset["Temperature_C"] == temp].sort_values("PointID")

            if len(sub) < 2:
                continue

            x = list(sub["X_plot"])
            y = list(sub["Y_plot"])
            z = list(sub["Temperature_C"])

            if ds in closed_datasets:
                x.append(x[0])
                y.append(y[0])
                z.append(z[0])

            fig.add_trace(
                go.Scatter3d(
                    x=x,
                    y=y,
                    z=z,
                    mode="lines",
                    name=FIELD_NAMES.get(ds, ds),
                    line=dict(width=4),
                    hovertemplate="<b>%{fullData.name}</b><extra></extra>"
                )
            )



def resample_polyline(x, y, n_points=100):
    """
    Resample a polyline into evenly spaced points along arc length.
    """
    pts = np.column_stack([x, y])

    seg_lengths = np.sqrt(np.sum(np.diff(pts, axis=0)**2, axis=1))
    cumulative = np.insert(np.cumsum(seg_lengths), 0, 0)

    total_length = cumulative[-1]

    if total_length == 0:
        return np.repeat(pts[:1], n_points, axis=0)

    target = np.linspace(0, total_length, n_points)

    x_new = np.interp(target, cumulative, pts[:, 0])
    y_new = np.interp(target, cumulative, pts[:, 1])

    return np.column_stack([x_new, y_new])




def add_equilibrium_paths(fig, df):
    """
    Create smooth ribbon surfaces between adjacent temperature slices
    using resampled boundary polylines.
    """
    closed_datasets = {"dataPoints3"}

    for ds in sorted(df["Dataset"].unique()):
        dataset = df[df["Dataset"] == ds]

        temps = sorted(dataset["Temperature_C"].unique())

        if len(temps) < 2:
            continue

        for t1, t2 in zip(temps[:-1], temps[1:]):
            slice1 = dataset[dataset["Temperature_C"] == t1].sort_values("PointID")
            slice2 = dataset[dataset["Temperature_C"] == t2].sort_values("PointID")

            if len(slice1) < 2 or len(slice2) < 2:
                continue

            x1 = slice1["X_plot"].tolist()
            y1 = slice1["Y_plot"].tolist()

            x2 = slice2["X_plot"].tolist()
            y2 = slice2["Y_plot"].tolist()

            if ds in closed_datasets:
                x1.append(x1[0])
                y1.append(y1[0])
                x2.append(x2[0])
                y2.append(y2[0])

            r1 = resample_polyline(x1, y1, n_points=RESAMPLE_POINTS)
            r2 = resample_polyline(x2, y2, n_points=RESAMPLE_POINTS)

            x = []
            y = []
            z = []

            for p in r1:
                x.append(p[0])
                y.append(p[1])
                z.append(t1)

            for p in r2:
                x.append(p[0])
                y.append(p[1])
                z.append(t2)

            i = []
            j = []
            k = []

            n = RESAMPLE_POINTS

            for idx in range(n - 1):
                i.append(idx)
                j.append(idx + 1)
                k.append(n + idx)

                i.append(idx + 1)
                j.append(n + idx + 1)
                k.append(n + idx)

            fig.add_trace(
                go.Mesh3d(
                    x=x,
                    y=y,
                    z=z,
                    i=i,
                    j=j,
                    k=k,
                    opacity=SURFACE_OPACITY,
                    flatshading=True,
                    name=FIELD_NAMES.get(ds, ds),
                    legendgroup=ds,
                    showlegend=bool(t1 == temps[0]),
                    hoverinfo="skip",
                    showscale=False
                )
            )



def add_equilibrium_volumes(fig, df):
    """
    Build closed equilibrium volumes for closed datasets.
    Currently implemented for dataPoints3.
    """
    closed_datasets = {"dataPoints3"}

    for ds in sorted(df["Dataset"].unique()):
        if ds not in closed_datasets:
            continue

        dataset = df[df["Dataset"] == ds]
        temps = sorted(dataset["Temperature_C"].unique())

        if len(temps) < 2:
            continue

        polygons = []

        for temp in temps:
            sub = dataset[dataset["Temperature_C"] == temp].sort_values("PointID")

            x = sub["X_plot"].tolist()
            y = sub["Y_plot"].tolist()

            x.append(x[0])
            y.append(y[0])

            poly = resample_polyline(x, y, n_points=RESAMPLE_POINTS)
            polygons.append(poly)

        x_all, y_all, z_all = [], [], []

        for t_index, temp in enumerate(temps):
            for p in polygons[t_index]:
                x_all.append(p[0])
                y_all.append(p[1])
                z_all.append(temp)

        i, j, k = [], [], []
        n = RESAMPLE_POINTS
        n_layers = len(temps)

        # Side walls
        for layer in range(n_layers - 1):
            offset1 = layer * n
            offset2 = (layer + 1) * n

            for idx in range(n - 1):
                i.append(offset1 + idx)
                j.append(offset1 + idx + 1)
                k.append(offset2 + idx)

                i.append(offset1 + idx + 1)
                j.append(offset2 + idx + 1)
                k.append(offset2 + idx)

        # Bottom cap
        base = 0
        for idx in range(1, n - 1):
            i.append(base)
            j.append(base + idx)
            k.append(base + idx + 1)

        # Top cap
        top = (n_layers - 1) * n
        for idx in range(1, n - 1):
            i.append(top)
            j.append(top + idx + 1)
            k.append(top + idx)

        # Store volume geometry for membership testing
        vertices = np.column_stack([
            np.array(x_all),
            np.array(y_all),
            np.array(z_all) / TEMP_SCALE
        ])

        triangles = np.column_stack([
            np.array(i, dtype=int),
            np.array(j, dtype=int),
            np.array(k, dtype=int)
        ])

        VOLUME_REGISTRY[ds] = {
            "vertices": vertices,
            "triangles": triangles
        }

        fig.add_trace(
            go.Mesh3d(
                x=x_all,
                y=y_all,
                z=z_all,
                i=i,
                j=j,
                k=k,
                opacity=0.15,
                flatshading=True,
                name=f"{FIELD_NAMES.get(ds, ds)} Volume",
                hoverinfo="skip",
                showscale=False
            )
        )



# ==========================================================
# PHASE 2.4 EQUILIBRIUM FIELD IDENTIFICATION ENGINE
# ==========================================================

TEMP_SCALE = 100.0
SURFACE_REGISTRY = {}
VOLUME_REGISTRY = {}


FIELD_NAMES = {
    "dataPoints1": "Augite",
    "dataPoints2": "Orthopyroxene",
    "dataPoints3": "Augite + Pigeonite + Orthopyroxene",
    "dataPoints4": "Augite + Pigeonite",
    "dataPoints5": "Orthopyroxene + Pigeonite",
    "dataPoints6": "Orthopyroxene"
}

ALLOWED_DATASETS = {
    "Augite": ["dataPoints1","dataPoints3","dataPoints4"],
    "Pigeonite": ["dataPoints3","dataPoints4","dataPoints5"],
    "Orthopyroxene": ["dataPoints2","dataPoints3","dataPoints5","dataPoints6"]
}

FIELD_COLORS = {
    "dataPoints1": "red",
    "dataPoints2": "blue",
    "dataPoints3": "green",
    "dataPoints4": "orange",
    "dataPoints5": "purple"
}

def build_equilibrium_cloud(df):
    return df[[
        "Dataset",
        "Pressure_kbar",
        "Temperature_C",
        "PointID",
        "X_plot",
        "Y_plot"
    ]].copy()


def point_to_segment_distance(M, A, B):
    AB = B - A
    AB2 = np.dot(AB, AB)

    if AB2 == 0:
        return np.linalg.norm(M - A), 0.0

    t = np.dot(M - A, AB) / AB2
    t = np.clip(t, 0.0, 1.0)

    Q = A + t * AB
    return np.linalg.norm(M - Q), t


def find_inverse_thermobarometer_match(sample_row, cloud):

    ptype = str(sample_row["Pyroxene_type"]).strip()

    allowed = ALLOWED_DATASETS.get(ptype, [])

    eq = cloud[cloud["Dataset"].isin(allowed)].copy()

    if len(eq) < 2:
        return {
            "Sample": sample_row["Sample"],
            "Pyroxene": ptype,
            "Dataset": None,
            "Field": None,
            "Pressure_kbar": np.nan,
            "Temperature_C": np.nan,
            "PointID": np.nan,
            "Distance": np.nan
        }

    M = np.array([sample_row["x"], sample_row["y"]])

    best_distance = np.inf
    best_result = None

    for ds in sorted(eq["Dataset"].unique()):

        ds_data = eq[eq["Dataset"] == ds]

        for pid in sorted(ds_data["PointID"].unique()):

            track = ds_data[ds_data["PointID"] == pid].sort_values("Temperature_C")

            if len(track) < 2:
                continue

            rows = track.to_dict("records")

            for r1, r2 in zip(rows[:-1], rows[1:]):

                A = np.array([r1["X_plot"], r1["Y_plot"]])
                B = np.array([r2["X_plot"], r2["Y_plot"]])

                d, t = point_to_segment_distance(M, A, B)

                if d < best_distance:

                    best_distance = d

                    Teq = r1["Temperature_C"] + t * (r2["Temperature_C"] - r1["Temperature_C"])
                    Peq = r1["Pressure_kbar"] + t * (r2["Pressure_kbar"] - r1["Pressure_kbar"])

                    best_result = {
                        "Sample": sample_row["Sample"],
                        "Pyroxene": ptype,
                        "Dataset": ds,
                        "Field": FIELD_NAMES.get(ds, ds),
                        "Pressure_kbar": float(Peq),
                        "Temperature_C": float(Teq),
                        "PointID": f'{r1["PointID"]}->{r2["PointID"]}',
                        "Distance": float(d)
                    }

    return best_result

def identify_equilibrium_fields(measured_df, equilibrium_df):

    cloud = build_equilibrium_cloud(equilibrium_df)

    results = []

    for _, sample in measured_df.iterrows():
        results.append(
            find_inverse_thermobarometer_match(sample, cloud)
        )

    return pd.DataFrame(results)



# ==========================================================
# PHASE 2.5 SURFACE DISTANCE ENGINE
# ==========================================================


def point_triangle_distance(P, A, B, C):
    """
    Real point-to-triangle distance based on closest-point search.
    """
    AB = B - A
    AC = C - A
    AP = P - A

    d1 = np.dot(AB, AP)
    d2 = np.dot(AC, AP)
    if d1 <= 0 and d2 <= 0:
        return np.linalg.norm(AP)

    BP = P - B
    d3 = np.dot(AB, BP)
    d4 = np.dot(AC, BP)
    if d3 >= 0 and d4 <= d3:
        return np.linalg.norm(BP)

    vc = d1 * d4 - d3 * d2
    if vc <= 0 and d1 >= 0 and d3 <= 0:
        v = d1 / (d1 - d3)
        proj = A + v * AB
        return np.linalg.norm(P - proj)

    CP = P - C
    d5 = np.dot(AB, CP)
    d6 = np.dot(AC, CP)
    if d6 >= 0 and d5 <= d6:
        return np.linalg.norm(CP)

    vb = d5 * d2 - d1 * d6
    if vb <= 0 and d2 >= 0 and d6 <= 0:
        w = d2 / (d2 - d6)
        proj = A + w * AC
        return np.linalg.norm(P - proj)

    va = d3 * d6 - d5 * d4
    if va <= 0 and (d4 - d3) >= 0 and (d5 - d6) >= 0:
        BC = C - B
        w = (d4 - d3) / ((d4 - d3) + (d5 - d6))
        proj = B + w * BC
        return np.linalg.norm(P - proj)

    denom = 1.0 / (va + vb + vc)
    v = vb * denom
    w = vc * denom
    proj = A + AB * v + AC * w
    return np.linalg.norm(P - proj)

def find_nearest_equilibrium_surface(sample_row):

    P = np.array([
        sample_row["x"],
        sample_row["y"],
        sample_row["T"] / TEMP_SCALE
    ])

    best_dataset = None
    best_distance = np.inf

    for dataset, triangles in SURFACE_REGISTRY.items():
        for A, B, C in triangles:
            d = point_triangle_distance(P, A, B, C)
            if d < best_distance:
                best_distance = d
                best_dataset = dataset

    return {
        "Dataset": best_dataset,
        "SurfaceDistance": float(best_distance),
        "Confidence": float(100.0/(1.0+best_distance))
    }

def identify_equilibrium_surfaces(measured_df):

    results = []

    for _, sample in measured_df.iterrows():
        results.append({
            "Sample": sample["Sample"],
            **find_nearest_equilibrium_surface(sample)
        })

    return pd.DataFrame(results)



# ==========================================================
# PHASE 3.0 EQUILIBRIUM VOLUME MEMBERSHIP
# ==========================================================

def point_in_volume_bbox(sample_row, dataset="dataPoints3"):
    if dataset not in VOLUME_REGISTRY:
        return False

    verts = VOLUME_REGISTRY[dataset]["vertices"]

    P = np.array([
        sample_row["x"],
        sample_row["y"],
        sample_row["T"] / TEMP_SCALE
    ])

    mins = verts.min(axis=0)
    maxs = verts.max(axis=0)

    return bool(np.all(P >= mins) and np.all(P <= maxs))

def identify_volume_membership(measured_df):

    results = []

    if "dataPoints3" not in VOLUME_REGISTRY:
        return pd.DataFrame(results)

    for _, sample in measured_df.iterrows():
        results.append({
            "Sample": sample["Sample"],
            "Dataset": "dataPoints3",
            "Inside": point_in_volume_bbox(sample, "dataPoints3")
        })

    return pd.DataFrame(results)

def plot_prism(measured_df, equilibrium_df):
    fig = go.Figure()

    add_prism(fig)

    if SHOW_MEASURED_DATA and measured_df is not None:
        add_measured_points(fig, measured_df)

    if SHOW_THERMOCALC_DATA and equilibrium_df is not None:
        add_equilibrium_boundaries(fig, equilibrium_df)
        add_equilibrium_paths(fig, equilibrium_df)

        if SHOW_EQUILIBRIUM_VOLUMES:
            add_equilibrium_volumes(fig, equilibrium_df)

    

    fig.update_layout(
        title=f"PYROXENE PRISM EXPLORER by Siddhesh Jadhav (P = {SELECTED_PRESSURE} kbar)",
        scene=dict(
            xaxis_title="Fs-Hd Axis",
            yaxis_title="Di-Hd Axis",
            zaxis_title="Temperature (°C)"
        )
    )

    fig.show()

def main():
    measured_df = None

    if SHOW_MEASURED_DATA:
        measured_df = load_dataset(MEASURED_DATA_FILE)
        measured_df, invalid = validate_dataset(measured_df)

        if len(invalid) > 0:
            print("\\nInvalid Samples:")
            for s in invalid:
                print(s)

        measured_df = process_dataset(measured_df)

    equilibrium_df = load_thermocalc_database(DATABASE_FILE)
    equilibrium_df = filter_pressure(equilibrium_df, SELECTED_PRESSURE)
    equilibrium_df = filter_temperature(equilibrium_df)
    equilibrium_df = filter_datasets(equilibrium_df)
    equilibrium_df = map_equilibrium_coordinates(equilibrium_df)

    if measured_df is not None:
        field_results = identify_equilibrium_fields(
            measured_df,
            equilibrium_df
        )

        print("\n=== EQUILIBRIUM FIELD IDENTIFICATION ===")
        print(field_results.to_string(index=False))

        volume_results = identify_volume_membership(measured_df)

        if len(volume_results) > 0:
            print("\n=== EQUILIBRIUM VOLUME MEMBERSHIP ===")
            print(volume_results.to_string(index=False))

    plot_prism(measured_df, equilibrium_df)

if __name__ == "__main__":
    main()
