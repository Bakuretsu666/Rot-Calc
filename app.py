import streamlit as st

R = 119411764705.88235

COEFFS = (
    -0.012177659459327148,
     0.012254123027705574,
    -0.00007651791006615648,
     0.00000028412483491554753,
    -0.0000000005699531715824416,
     0.0000000000004698403066013759,
)

SUFFIXES = {
    "k": 1e3,
    "m": 1e6,
    "b": 1e9,
    "t": 1e12,
    "qa": 1e15,
    "qi": 1e18,
    "sx": 1e21,
}


def log_progress(level: float, p_offset: float = 0.0) -> float:
    a0, a1, a2, a3, a4, a5 = COEFFS
    raw_p = (
        a0
        + a1 * level
        + a2 * (level ** 2)
        + a3 * (level ** 3)
        + a4 * (level ** 4)
        + a5 * (level ** 5)
        + p_offset
    )
    return max(0.0, min(1.0, raw_p))


def format_base(base: float) -> str:
    if base >= 1e21:
        return f"{base / 1e21:.2f}sx"
    if base >= 1e18:
        return f"{base / 1e18:.2f}qi"
    if base >= 1e15:
        return f"{base / 1e15:.2f}qa"
    if base >= 1e12:
        return f"{base / 1e12:.2f}t"
    if base >= 1e9:
        return f"{base / 1e9:.2f}b"
    if base >= 1e6:
        return f"{base / 1e6:.1f}m"
    return f"{base:.2f}"


def format_max(max_val: float) -> str:
    if max_val >= 1e21:
        return f"{max_val / 1e21:.1f}sx"
    return f"{max_val / 1e18:.1f}qi"


st.set_page_config(page_title="Rot Base & Max Calculator", page_icon="🐾", layout="centered")

if "saved_rots" not in st.session_state:
    st.session_state.saved_rots = []

st.title("Rot Base & Max Calculator")
st.caption("Supports units: `k`, `m`, `b`, `t`, `qa`, `qi`, `sx` (1sx = 1000qi)")

col_in1, col_in2, col_in3 = st.columns([2, 2, 1])
with col_in1:
    level = st.number_input("Current Level (L)", min_value=1, max_value=350, value=250, step=1)
with col_in2:
    value_num = st.number_input(
        "Current Value (V)",
        min_value=0.0,
        value=22.8,
        step=0.1,
        format="%g",
    )
with col_in3:
    unit_list = list(SUFFIXES.keys())
    unit = st.selectbox("Unit", options=unit_list, index=unit_list.index("qi"))

with st.expander("Optional Calibration Offset (Δp)"):
    p_offset = st.number_input(
        "Progress Offset Δp",
        min_value=-0.05,
        max_value=0.05,
        value=0.0,
        step=0.0001,
        format="%.5f",
        help="Optional adjustment added to p(L) before clamping to [0, 1].",
    )

v = value_num * SUFFIXES[unit]
value_str = f"{value_num:g}{unit}"
p = log_progress(level, p_offset=p_offset)
base = v / (R ** p)
max_val = base * R

base_str = format_base(base)
max_str = format_max(max_val)

st.divider()
col_out1, col_out2 = st.columns(2)
col_out1.metric("Estimated Base (B)", base_str)
col_out2.metric("Estimated Max (M)", max_str)

st.progress(p, text=f"Log progress p(L): {p:.4f}")

if level >= 350:
    st.warning("Level is at or above the fitted range (350); log progress p(L) is clamped at 1.0.")

st.caption("Shareable summary (click the copy icon):")
st.code(f"L{level} ({value_str}) -> Base: {base_str} | Max: {max_str}", language=None)

col_btn1, col_btn2 = st.columns([1, 1])
with col_btn1:
    if st.button("Add to Compare", use_container_width=True):
        st.session_state.saved_rots.append(
            {
                "Level": level,
                "Current Value": value_str,
                "Est. Base": base_str,
                "Est. Max": max_str,
                "_max_raw": max_val,
            }
        )
with col_btn2:
    if st.button("Clear List", use_container_width=True):
        st.session_state.saved_rots = []
        st.rerun()

if st.session_state.saved_rots:
    st.divider()
    st.subheader("Comparison List")
    sorted_rots = sorted(
        st.session_state.saved_rots,
        key=lambda x: x["_max_raw"],
        reverse=True,
    )
    display_rows = [
        {k: v for k, v in row.items() if not k.startswith("_")}
        for row in sorted_rots
    ]
    st.dataframe(display_rows, use_container_width=True, hide_index=True)
