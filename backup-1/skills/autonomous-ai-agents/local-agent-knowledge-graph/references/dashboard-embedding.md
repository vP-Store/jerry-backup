# Streamlit Dashboard — Einbettung der Graphen

Erstellt: 09.06.2026 (Upgrade Night)
Nutzt: brain.html (vis.js) + graph-3d.html (Three.js) im Streamlit Dashboard

## Pattern

```python
import streamlit as st

st.set_page_config(layout="wide")

tab_brain, tab_3d, tab_system = st.tabs(["Knowledge Graph", "3D Graph", "System"])

with tab_brain:
    st.caption("419 Nodes · 1995 Edges")
    st.components.v1.iframe("http://localhost:5000/brain.html", height=700, scrolling=False)

with tab_3d:
    st.caption("1136 Nodes · 1334 Edges · 46 Communities")
    st.components.v1.iframe("http://localhost:5000/graph-3d.html", height=700, scrolling=False)
```

## Wichtige Details

- **`scrolling=False`** verhindert doppelte Scrollbars (iframe + Streamlit)
- **`height=700`** ist ein guter Default — vis.js/Three.js passen sich an Container-Grösse an
- Der HTTP Server (serve.py) MUSS laufen auf Port 5000 für die iframes
- **Start-Reihenfolge:** serve.py → dann Dashboard, sonst zeigt der iframe einen Error

## Sidebar System Status

Praktisches Pattern für die Sidebar:

```python
import socket

def check_port(port=5000):
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    result = sock.connect_ex(('127.0.0.1', port))
    sock.close()
    return result == 0

http_ok = check_port(5000)
st.sidebar.markdown(f"- **HTTP Server:** {'Online' if http_ok else 'Offline'}")
```

## Speicherort

Das Dashboard lebt unter `D:\jerrys-brain\dashboard\` und hat ein eigenes venv
mit Streamlit + pandas + pillow. Start via `start_dashboard.bat`.
