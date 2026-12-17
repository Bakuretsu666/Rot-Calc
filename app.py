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


def parse_number(value: str) -> float:
    cleaned = value.strip().lower().replace(",", "").replace(" ", "")
    if not cleaned:
        raise ValueError("Empty value")
    for suffix in sorted(SUFFIXES, key=len, reverse=True):
        if cleaned.endswith(suffix):
            return float(cleaned[: -len(suffix)]) * SUFFIXES[suffix]
    return float(cleaned)


def log_progress(level: float) -> float:
    a0, a1, a2, a3, a4, a5 = COEFFS
    raw_p = (
        a0
        + a1 * level
        + a2 * (level ** 2)
        + a3 * (level ** 3)
        + a4 * (level ** 4)
        + a5 * (level ** 5)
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


st.set_page_config(page_title="Pet Base & Max Calculator", page_icon="🐾", layout="centered")

st.title("Pet Base & Max Calculator")
st.caption("Supports suffixes: `k`, `m`, `b`, `t`, `qa`, `qi`, `sx` (1sx = 1000qi)")

col_in1, col_in2 = st.columns(2)
with col_in1:
    level = st.number_input("Current Level (L)", min_value=0.0, value=239.0, step=1.0)
with col_in2:
    value_str = st.text_input("Current Value (V)", value="32.5qi")

try:
    v = parse_number(value_str)
    p = log_progress(level)
    base = v / (R ** p)
    max_val = base * R

    st.divider()
    col_out1, col_out2 = st.columns(2)
    col_out1.metric("Estimated Base (B)", format_base(base))
    col_out2.metric("Estimated Max (M)", format_max(max_val))

    st.progress(p, text=f"Log progress p(L): {p:.4f}")
except ValueError:
    st.error("Enter a valid value with an optional suffix (e.g., `869.5m`, `32.5qi`, or `1.2sx`).")
