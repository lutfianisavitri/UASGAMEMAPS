import streamlit as st
import networkx as nx
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches

# ── Data Kampus ───────────────────────────────────────────────
EDGES = [
    ("Gerbang",   "Parkiran",     50),
    ("Parkiran",  "Gedung A",     30),
    ("Parkiran",  "Kantin",       40),
    ("Gedung A",  "Gedung B",     20),
    ("Gedung A",  "Lab",          35),
    ("Gedung B",  "Perpustakaan", 25),
    ("Gedung B",  "Akademik",     30),
    ("Akademik",  "TU",           15),
    ("Akademik",  "Finance",      20),
    ("Kantin",    "Mushola",      40),
    ("Kantin",    "Lapangan",     50),
    ("Lapangan",  "Mushola",      30),
]

POS = {
    "Gerbang":      (0, 2),
    "Parkiran":     (1, 2),
    "Gedung A":     (2, 3),
    "Gedung B":     (3, 3),
    "Lab":          (2, 4),
    "Perpustakaan": (4, 3),
    "Akademik":     (3, 2),
    "TU":           (4, 2),
    "Finance":      (4, 1),
    "Kantin":       (1, 1),
    "Mushola":      (2, 0),
    "Lapangan":     (1, 0),
}

# ── Build Graph ───────────────────────────────────────────────
G = nx.Graph()
for u, v, w in EDGES:
    G.add_edge(u, v, weight=w)

# ── Visualisasi ───────────────────────────────────────────────
def gambar_peta(path=None, optimal_path=None):
    fig, ax = plt.subplots(figsize=(10, 6))
    fig.patch.set_facecolor("#f0f4f8")
    ax.set_facecolor("#f0f4f8")

    path_edges = set(zip(path, path[1:])) | set(zip(path[1:], path)) if path else set()
    optimal_edges = set(zip(optimal_path, optimal_path[1:])) | set(zip(optimal_path[1:], optimal_path)) if optimal_path else set()

    edge_colors = []
    edge_widths = []
    for u, v in G.edges():
        if (u, v) in path_edges or (v, u) in path_edges:
            edge_colors.append("#e74c3c")
            edge_widths.append(4)
        elif (u, v) in optimal_edges or (v, u) in optimal_edges:
            edge_colors.append("#2ecc71")
            edge_widths.append(3)
        else:
            edge_colors.append("#b0bec5")
            edge_widths.append(1.5)

    node_colors = []
    for node in G.nodes():
        if path and node == path[0]:   node_colors.append("#2ecc71")
        elif path and node == path[-1]: node_colors.append("#e74c3c")
        elif path and node in path:    node_colors.append("#f39c12")
        else:                          node_colors.append("#3498db")

    nx.draw(G, POS, ax=ax, with_labels=True, node_color=node_colors,
            edge_color=edge_colors, width=edge_widths,
            node_size=1200, font_size=7.5, font_weight="bold")

    labels = {k: f"{v}m" for k, v in nx.get_edge_attributes(G, "weight").items()}
    nx.draw_networkx_edge_labels(G, POS, edge_labels=labels, ax=ax, font_size=7)

    legend = [
        mpatches.Patch(color="#2ecc71", label="Asal / Rute Optimal"),
        mpatches.Patch(color="#e74c3c", label="Tujuan / Rute Kamu"),
        mpatches.Patch(color="#f39c12", label="Rute"),
        mpatches.Patch(color="#3498db", label="Area lain"),
    ]
    ax.legend(handles=legend, loc="lower right", fontsize=8)
    ax.set_title("🏫 Campus Glo Navigator", fontsize=13, fontweight="bold", pad=12)
    return fig

# ── Streamlit Page Config ──────────────────────────────────────
st.set_page_config(page_title="Campus Glo Navigator", page_icon="🏫", layout="centered")
st.title("🏫 Campus Glo Navigator")
st.caption("Navigasi & Game rute kampus menggunakan algoritma Dijkstra")

tab1, tab2 = st.tabs(["🧭 Navigasi", "🎮 Mode Game"])

nodes = sorted(G.nodes())

# ════════════════════════════════════════════════════════════════
# TAB 1: NAVIGASI BIASA
# ════════════════════════════════════════════════════════════════
with tab1:
    st.subheader("Cari Rute Tercepat")
    col1, col2 = st.columns(2)
    with col1:
        asal = st.selectbox("📍 Dari", nodes, index=nodes.index("Gerbang"), key="nav_asal")
    with col2:
        tujuan = st.selectbox("🎯 Ke", nodes, index=nodes.index("Kantin"), key="nav_tujuan")

    if st.button("🔍 Cari Rute", use_container_width=True):
        if asal == tujuan:
            st.warning("Asal dan tujuan sama!")
        else:
            path = nx.dijkstra_path(G, asal, tujuan, weight="weight")
            jarak = nx.dijkstra_path_length(G, asal, tujuan, weight="weight")
            st.success(f"**Rute:** {' → '.join(path)}")
            c1, c2 = st.columns(2)
            c1.metric("📏 Total Jarak", f"{jarak} meter")
            c2.metric("🚶 Estimasi Waktu", f"{round(jarak / 50)} menit")
            st.pyplot(gambar_peta(path))
    else:
        st.pyplot(gambar_peta())

    with st.expander("📊 Info Graph"):
        st.write(f"**Total area (node):** {G.number_of_nodes()}")
        st.write(f"**Total jalur (edge):** {G.number_of_edges()}")
        for u, v, d in G.edges(data=True):
            st.write(f"- {u} ↔ {v} : {d['weight']} meter")

# ════════════════════════════════════════════════════════════════
# TAB 2: MODE GAME
# ════════════════════════════════════════════════════════════════
with tab2:
    st.subheader("🎮 Cari Rute Sendiri!")
    st.write("Pilih jalur sendiri dari area ke area, sampai nyampe tujuan. "
              "Nanti dibandingkan sama rute paling optimal (Dijkstra). Makin mendekati, makin tinggi skornya!")

    # ── Init session state ──
    if "game_active" not in st.session_state:
        st.session_state.game_active = False
        st.session_state.game_path = []
        st.session_state.game_distance = 0
        st.session_state.game_start = None
        st.session_state.game_goal = None

    # ── Setup game (belum mulai) ──
    if not st.session_state.game_active:
        col1, col2 = st.columns(2)
        with col1:
            g_start = st.selectbox("📍 Mulai dari", nodes, index=nodes.index("Gerbang"), key="game_start_select")
        with col2:
            g_goal = st.selectbox("🎯 Tujuan", nodes, index=nodes.index("Perpustakaan"), key="game_goal_select")

        if st.button("▶️ Mulai Game", use_container_width=True, type="primary"):
            if g_start == g_goal:
                st.warning("Titik mulai dan tujuan tidak boleh sama!")
            else:
                st.session_state.game_active = True
                st.session_state.game_path = [g_start]
                st.session_state.game_distance = 0
                st.session_state.game_start = g_start
                st.session_state.game_goal = g_goal
                st.rerun()

    # ── Game sedang berjalan ──
    else:
        current = st.session_state.game_path[-1]
        goal = st.session_state.game_goal

        st.info(f"📍 Posisi sekarang: **{current}**  |  🎯 Tujuan: **{goal}**")
        st.write(f"**Rute kamu sejauh ini:** {' → '.join(st.session_state.game_path)}")
        st.write(f"**Jarak ditempuh:** {st.session_state.game_distance} meter")

        if current == goal:
            optimal_path = nx.dijkstra_path(G, st.session_state.game_start, goal, weight="weight")
            optimal_dist = nx.dijkstra_path_length(G, st.session_state.game_start, goal, weight="weight")
            skor = round((optimal_dist / st.session_state.game_distance) * 100) if st.session_state.game_distance > 0 else 100

            st.balloons()
            st.success("🎉 Selamat, kamu sampai tujuan!")

            c1, c2, c3 = st.columns(3)
            c1.metric("📏 Jarak Kamu", f"{st.session_state.game_distance} m")
            c2.metric("⭐ Jarak Optimal", f"{optimal_dist} m")
            c3.metric("🏆 Skor Efisiensi", f"{skor}%")

            if skor >= 100:
                st.success("Mantap! Itu rute paling optimal! 🥇")
            elif skor >= 80:
                st.info("Bagus, lumayan efisien! 🥈")
            else:
                st.warning("Lumayan, tapi masih ada rute yang lebih singkat. 🥉")

            st.pyplot(gambar_peta(st.session_state.game_path, optimal_path))

            if st.button("🔄 Main Lagi", use_container_width=True):
                st.session_state.game_active = False
                st.rerun()

        else:
            tetangga = list(G.neighbors(current))
            tetangga = [n for n in tetangga if n != current]

            st.write("**Pilih area selanjutnya:**")
            pilihan = {}
            for n in tetangga:
                jarak_edge = G[current][n]["weight"]
                pilihan[f"{n}  ({jarak_edge} m)"] = (n, jarak_edge)

            label_pilihan = st.radio("Tujuan berikutnya:", list(pilihan.keys()), key=f"pilih_{len(st.session_state.game_path)}")

            colA, colB = st.columns(2)
            with colA:
                if st.button("➡️ Lanjut", use_container_width=True, type="primary"):
                    next_node, jarak_edge = pilihan[label_pilihan]
                    st.session_state.game_path.append(next_node)
                    st.session_state.game_distance += jarak_edge
                    st.rerun()
            with colB:
                if st.button("❌ Batal / Reset", use_container_width=True):
                    st.session_state.game_active = False
                    st.rerun()

            st.pyplot(gambar_peta(st.session_state.game_path))
