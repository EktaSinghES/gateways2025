import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from collections import Counter
import re

st.set_page_config(
    page_title="GATEWAYS-2025 | Fest Analytics",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded",
)

PALETTE = ["#4C72B0", "#DD8452", "#55A868", "#C44E52", "#8172B2",
           "#937860", "#DA8BC3", "#8C8C8C", "#CCB974", "#64B5CD"]

@st.cache_data
def load_data():
    df = pd.read_csv("fest_dataset.csv")
    df.columns = df.columns.str.strip()
    df["Rating"] = pd.to_numeric(df["Rating"], errors="coerce")
    df["Amount Paid"] = pd.to_numeric(df["Amount Paid"], errors="coerce")
    return df

df_raw = load_data()

# ── Sidebar ──────────────────────────────────────────────────────────────────────
with st.sidebar:
    
    st.image("logo-2.png", use_container_width=True)   
    st.markdown("**Christ (Deemed to be University)**")
    st.title("🎓 GATEWAYS-2025")
    st.caption("Fest Analytics Dashboard")
    st.divider()
    st.subheader("🔧 Filters")

    all_states = sorted(df_raw["State"].dropna().unique())
    all_events = sorted(df_raw["Event Name"].dropna().unique())
    all_types  = sorted(df_raw["Event Type"].dropna().unique())

    sel_states = st.multiselect("State(s)", all_states, default=all_states)
    sel_events = st.multiselect("Event(s)", all_events, default=all_events)
    sel_types  = st.multiselect("Event Type", all_types, default=all_types)
    rating_min, rating_max = st.slider("Rating Range", 1, 5, (1, 5))
    st.divider()
    st.caption("Made for GATEWAYS-2025 · Website Dev Team")

df = df_raw[
    df_raw["State"].isin(sel_states) &
    df_raw["Event Name"].isin(sel_events) &
    df_raw["Event Type"].isin(sel_types) &
    df_raw["Rating"].between(rating_min, rating_max)
].copy()

# ── Header ────────────────────────────────────────────────────────────────────────
st.title("🎓 GATEWAYS-2025 — Fest Analytics Dashboard")
st.caption("National-Level Fest · Interactive Participation Analytics for the Core Organizing Team")
st.divider()

# ── KPI Row ───────────────────────────────────────────────────────────────────────
k1, k2, k3, k4, k5 = st.columns(5)
k1.metric("👥 Participants",  len(df))
k2.metric("🏛️ Colleges",      df["College"].nunique())
k3.metric("📍 States",        df["State"].nunique())
k4.metric("🎯 Events",        df["Event Name"].nunique())
k5.metric("⭐ Avg Rating",    f"{df['Rating'].mean():.2f}" if len(df) else "—")
st.divider()

# ── Tabs ──────────────────────────────────────────────────────────────────────────
tab1, tab2, tab3 = st.tabs([
    "📊  Participation Trends",
    "💬  Feedback & Ratings",
    "🗂️  Dashboard Overview",
])

# ════════════════════════ TAB 1 ══════════════════════════════════════════════════
with tab1:
    st.header("📊 Participation Trend Analysis")

    if df.empty:
        st.warning("No data matches the current filters.")
        st.stop()

    state_counts = df["State"].value_counts().reset_index()
    state_counts.columns = ["State", "Count"]

    st.subheader("🗺️ State-wise Participant Distribution across India")
    col_map, col_bar = st.columns([1.1, 0.9])

    with col_map:
        state_coords = {
            "Andhra Pradesh": (15.9, 79.7), "Arunachal Pradesh": (27.1, 93.6),
            "Assam": (26.2, 92.9), "Bihar": (25.1, 85.3),
            "Chhattisgarh": (21.3, 81.9), "Goa": (15.3, 74.0),
            "Gujarat": (22.3, 71.2), "Haryana": (29.1, 76.1),
            "Himachal Pradesh": (31.1, 77.2), "Jharkhand": (23.6, 85.3),
            "Karnataka": (15.3, 75.7), "Kerala": (10.9, 76.3),
            "Madhya Pradesh": (22.9, 78.7), "Maharashtra": (19.7, 75.7),
            "Manipur": (24.7, 93.9), "Meghalaya": (25.5, 91.4),
            "Mizoram": (23.2, 92.9), "Nagaland": (26.2, 94.6),
            "Odisha": (20.9, 85.1), "Punjab": (31.1, 75.3),
            "Rajasthan": (27.0, 74.2), "Sikkim": (27.5, 88.5),
            "Tamil Nadu": (11.1, 78.7), "Telangana": (18.1, 79.0),
            "Tripura": (23.9, 91.9), "Uttar Pradesh": (26.9, 80.9),
            "Uttarakhand": (30.1, 79.3), "West Bengal": (22.9, 87.9),
            "Delhi": (28.7, 77.1), "Jammu & Kashmir": (33.7, 75.7),
            "Ladakh": (34.2, 77.6),
        }
        sc_dict = dict(zip(state_counts["State"], state_counts["Count"]))
        max_count = state_counts["Count"].max()

        fig_map, ax_map = plt.subplots(figsize=(5.5, 6.5))
        ax_map.set_xlim(67, 98); ax_map.set_ylim(6, 38)
        ax_map.set_aspect("equal")
        india_x = [68, 77, 72, 76, 80, 88, 97, 96, 92, 89, 86, 80, 77, 73, 70, 68]
        india_y = [23, 37, 26, 13, 8,  8,  28, 29, 25, 22, 20, 10, 8,  14, 22, 23]
        ax_map.fill(india_x, india_y, color="#EEF2FF", alpha=0.8, zorder=0)
        ax_map.plot(india_x + [india_x[0]], india_y + [india_y[0]],
                    color="#9CA3AF", lw=1, zorder=1)
        cmap = plt.cm.Blues
        for state, (lat, lon) in state_coords.items():
            count = sc_dict.get(state, 0)
            if count == 0:
                ax_map.scatter(lon, lat, s=15, color="#D1D5DB", zorder=2, alpha=0.6)
            else:
                norm_val = count / max_count
                color = cmap(0.35 + 0.65 * norm_val)
                size = 60 + 280 * norm_val
                ax_map.scatter(lon, lat, s=size, color=color, zorder=3,
                               edgecolors="#1D4ED8", linewidths=0.7, alpha=0.9)
                ax_map.text(lon, lat - 1.2, state.split()[0], fontsize=6.5,
                            ha="center", color="#374151", zorder=4)
                ax_map.text(lon, lat, str(count), fontsize=7, ha="center",
                            va="center", color="white", fontweight="bold", zorder=5)
        ax_map.set_title("India — Participant Heatmap", fontsize=11, fontweight="bold", pad=10)
        ax_map.axis("off")
        sm = plt.cm.ScalarMappable(cmap=cmap, norm=plt.Normalize(vmin=0, vmax=max_count))
        sm.set_array([])
        cbar = fig_map.colorbar(sm, ax=ax_map, fraction=0.03, pad=0.02)
        cbar.set_label("Participants", fontsize=8)
        fig_map.tight_layout()
        st.pyplot(fig_map)
        plt.close(fig_map)

    with col_bar:
        fig_sb, ax_sb = plt.subplots(figsize=(5, 6.5))
        colors_bar = [PALETTE[i % len(PALETTE)] for i in range(len(state_counts))]
        bars = ax_sb.barh(state_counts["State"], state_counts["Count"],
                          color=colors_bar, edgecolor="white", linewidth=0.5)
        for bar, cnt in zip(bars, state_counts["Count"]):
            ax_sb.text(bar.get_width() + 0.2, bar.get_y() + bar.get_height() / 2,
                       str(cnt), va="center", ha="left", fontsize=9)
        ax_sb.set_xlabel("Number of Participants")
        ax_sb.set_title("State-wise Participant Count", fontsize=11, fontweight="bold")
        ax_sb.invert_yaxis()
        ax_sb.grid(axis="x", linestyle="--", alpha=0.4)
        fig_sb.tight_layout()
        st.pyplot(fig_sb)
        plt.close(fig_sb)

    top_state = state_counts.iloc[0]
    st.info(f"💡 **State Insight:** **{top_state['State']}** leads with **{top_state['Count']}** participants "
            f"({top_state['Count']/len(df)*100:.1f}% of total). "
            f"Representation spans **{df['State'].nunique()}** states, showing strong national reach.")

    st.divider()
    col_ev, col_col = st.columns(2)

    with col_ev:
        st.subheader("🎯 Event-wise Participation")
        event_counts = df["Event Name"].value_counts()
        fig_ev, ax_ev = plt.subplots(figsize=(5.5, 4))
        wedges, texts, autotexts = ax_ev.pie(
            event_counts, labels=event_counts.index, autopct="%1.1f%%",
            colors=PALETTE[:len(event_counts)], startangle=140, pctdistance=0.78,
            wedgeprops=dict(edgecolor="white", linewidth=1.5),
        )
        for t in texts: t.set_fontsize(8)
        for a in autotexts: a.set_fontsize(7.5); a.set_fontweight("bold")
        ax_ev.set_title("Event Distribution", fontweight="bold")
        fig_ev.tight_layout()
        st.pyplot(fig_ev)
        plt.close(fig_ev)

    with col_col:
        st.subheader("🏛️ Top 10 Colleges by Participation")
        college_counts = df["College"].value_counts().head(10)
        fig_col, ax_col = plt.subplots(figsize=(5.5, 4))
        ax_col.bar(range(len(college_counts)), college_counts.values,
                   color=PALETTE[:len(college_counts)], edgecolor="white", linewidth=0.5)
        ax_col.set_xticks(range(len(college_counts)))
        ax_col.set_xticklabels(
            [c[:12] + "…" if len(c) > 13 else c for c in college_counts.index],
            rotation=35, ha="right", fontsize=7.5)
        ax_col.set_ylabel("Participants")
        ax_col.set_title("Top 10 Colleges", fontweight="bold")
        for i, v in enumerate(college_counts.values):
            ax_col.text(i, v + 0.1, str(v), ha="center", fontsize=8)
        ax_col.grid(axis="y", linestyle="--", alpha=0.4)
        fig_col.tight_layout()
        st.pyplot(fig_col)
        plt.close(fig_col)

    st.divider()
    col_type, col_amt = st.columns(2)

    with col_type:
        st.subheader("👥 Individual vs Group Events")
        type_counts = df["Event Type"].value_counts()
        fig_t, ax_t = plt.subplots(figsize=(5, 3.5))
        ax_t.bar(type_counts.index, type_counts.values,
                 color=["#4C72B0", "#DD8452"], edgecolor="white", width=0.45)
        for i, v in enumerate(type_counts.values):
            ax_t.text(i, v + 0.3, str(v), ha="center", fontsize=11, fontweight="bold")
        ax_t.set_ylabel("Participants")
        ax_t.set_title("Event Type Split", fontweight="bold")
        ax_t.grid(axis="y", linestyle="--", alpha=0.4)
        fig_t.tight_layout()
        st.pyplot(fig_t)
        plt.close(fig_t)

    with col_amt:
        st.subheader("💰 Amount Paid Distribution")
        fig_a, ax_a = plt.subplots(figsize=(5, 3.5))
        ax_a.hist(df["Amount Paid"].dropna(), bins=10,
                  color="#8172B2", edgecolor="white", linewidth=0.6)
        ax_a.set_xlabel("Amount Paid (₹)")
        ax_a.set_ylabel("Frequency")
        ax_a.set_title("Fee Distribution", fontweight="bold")
        ax_a.grid(axis="y", linestyle="--", alpha=0.4)
        fig_a.tight_layout()
        st.pyplot(fig_a)
        plt.close(fig_a)

# ════════════════════════ TAB 2 ══════════════════════════════════════════════════
with tab2:
    st.header("💬 Feedback Analysis & Rating Insights")

    if df.empty:
        st.warning("No data matches the current filters.")
        st.stop()

    col_r1, col_r2, col_r3 = st.columns(3)
    col_r1.metric("⭐ Mean Rating",   f"{df['Rating'].mean():.2f}")
    col_r2.metric("📊 Median Rating", f"{df['Rating'].median():.1f}")
    col_r3.metric("🏆 5-Star Count",  int((df["Rating"] == 5).sum()))

    st.subheader("⭐ Rating Distribution")
    col_rbar, col_rpie = st.columns(2)
    rating_counts = df["Rating"].value_counts().sort_index()
    star_colors = {1: "#EF4444", 2: "#F97316", 3: "#F59E0B", 4: "#84CC16", 5: "#10B981"}

    with col_rbar:
        fig_r, ax_r = plt.subplots(figsize=(5, 3.5))
        bar_colors = [star_colors.get(int(r), "#4C72B0") for r in rating_counts.index]
        bars_r = ax_r.bar(rating_counts.index.astype(str), rating_counts.values,
                          color=bar_colors, edgecolor="white", width=0.55)
        for b in bars_r:
            ax_r.text(b.get_x() + b.get_width()/2, b.get_height() + 0.3,
                      str(int(b.get_height())), ha="center", fontsize=9, fontweight="bold")
        ax_r.set_xlabel("Star Rating"); ax_r.set_ylabel("Count")
        ax_r.set_title("Rating Frequency", fontweight="bold")
        ax_r.grid(axis="y", linestyle="--", alpha=0.4)
        fig_r.tight_layout()
        st.pyplot(fig_r)
        plt.close(fig_r)

    with col_rpie:
        fig_rp, ax_rp = plt.subplots(figsize=(5, 3.5))
        wedge_colors = [star_colors.get(int(r), "#4C72B0") for r in rating_counts.index]
        ax_rp.pie(
            rating_counts.values,
            labels=[f"{'★'*int(r)} ({int(r)})" for r in rating_counts.index],
            autopct="%1.1f%%", colors=wedge_colors, startangle=90, pctdistance=0.75,
            wedgeprops=dict(edgecolor="white", linewidth=1.5),
        )
        ax_rp.set_title("Rating Breakdown", fontweight="bold")
        fig_rp.tight_layout()
        st.pyplot(fig_rp)
        plt.close(fig_rp)

    st.divider()
    st.subheader("📊 Average Rating per Event")
    avg_rating_event = df.groupby("Event Name")["Rating"].mean().sort_values(ascending=False)
    fig_are, ax_are = plt.subplots(figsize=(9, 3.5))
    ax_are.bar(avg_rating_event.index, avg_rating_event.values,
               color=PALETTE[:len(avg_rating_event)], edgecolor="white", width=0.5)
    for i, (name, val) in enumerate(avg_rating_event.items()):
        ax_are.text(i, val + 0.03, f"{val:.2f}", ha="center", fontsize=8.5, fontweight="bold")
    ax_are.set_ylim(0, 5.5)
    ax_are.axhline(df["Rating"].mean(), color="#EF4444", lw=1.5, linestyle="--",
                   label=f"Overall avg {df['Rating'].mean():.2f}")
    ax_are.legend(fontsize=9)
    ax_are.set_ylabel("Average Rating")
    ax_are.set_title("Event-wise Average Rating", fontweight="bold")
    ax_are.grid(axis="y", linestyle="--", alpha=0.4)
    fig_are.tight_layout()
    st.pyplot(fig_are)
    plt.close(fig_are)

    st.divider()
    st.subheader("💬 Participant Feedback — Word Frequency Analysis")

    stopwords = {"and","the","is","it","a","an","of","to","was","very","but",
                 "in","on","for","with","this","that","are","at","by","be",
                 "as","from","or","so","my","i","we","our","had","were","have","has"}

    all_text = " ".join(df["Feedback on Fest"].dropna().astype(str).str.lower())
    words = re.findall(r"\b[a-z]{3,}\b", all_text)
    filtered = [w for w in words if w not in stopwords]
    word_freq = Counter(filtered).most_common(20)
    wf_df = pd.DataFrame(word_freq, columns=["Word", "Frequency"])

    col_wf, col_fb = st.columns([1.1, 0.9])

    with col_wf:
        fig_wf, ax_wf = plt.subplots(figsize=(5.5, 5))
        cmap_wf = plt.cm.get_cmap("Blues", len(wf_df) + 4)
        bar_wf_cols = [cmap_wf(i + 4) for i in range(len(wf_df))]
        ax_wf.barh(wf_df["Word"], wf_df["Frequency"],
                   color=bar_wf_cols, edgecolor="white", linewidth=0.4)
        ax_wf.invert_yaxis()
        ax_wf.set_xlabel("Frequency")
        ax_wf.set_title("Top 20 Feedback Words", fontweight="bold")
        ax_wf.grid(axis="x", linestyle="--", alpha=0.4)
        fig_wf.tight_layout()
        st.pyplot(fig_wf)
        plt.close(fig_wf)

    with col_fb:
        st.markdown("**📋 Feedback Phrase Frequency Table**")
        feedback_counts = df["Feedback on Fest"].value_counts().reset_index()
        feedback_counts.columns = ["Feedback", "Count"]
        st.dataframe(
            feedback_counts, use_container_width=True, height=320,
            column_config={
                "Feedback": st.column_config.TextColumn("Feedback Phrase"),
                "Count": st.column_config.ProgressColumn(
                    "Count", min_value=0, max_value=int(feedback_counts["Count"].max()))
            }
        )

    st.divider()
    st.subheader("🔥 Feedback vs Rating Heatmap")
    pivot = df.groupby(["Feedback on Fest", "Rating"]).size().unstack(fill_value=0)
    fig_hm, ax_hm = plt.subplots(figsize=(10, max(4, len(pivot) * 0.5)))
    sns.heatmap(pivot, annot=True, fmt="d", cmap="YlOrRd",
                linewidths=0.4, linecolor="white", ax=ax_hm,
                cbar_kws={"label": "Count"}, annot_kws={"size": 9})
    ax_hm.set_title("Feedback Phrase × Rating Cross-tabulation", fontweight="bold", pad=12)
    ax_hm.set_xlabel("Rating"); ax_hm.set_ylabel("Feedback Phrase")
    fig_hm.tight_layout()
    st.pyplot(fig_hm)
    plt.close(fig_hm)

    st.info(
        f"💡 **Feedback Insight:** Most frequent phrase: **\"{feedback_counts.iloc[0]['Feedback']}\"** "
        f"({feedback_counts.iloc[0]['Count']} responses). "
        f"{round((df['Rating'] >= 4).mean()*100, 1)}% of participants gave 4★ or above. "
        f"Top keyword: **\"{wf_df.iloc[0]['Word']}\"**."
    )

# ════════════════════════ TAB 3 ══════════════════════════════════════════════════
with tab3:
    st.header("🗂️ Comprehensive Dashboard Overview")

    if df.empty:
        st.warning("No data matches the current filters.")
        st.stop()

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("💵 Total Revenue",  f"₹{df['Amount Paid'].sum():,.0f}")
    m2.metric("💵 Avg Fee",        f"₹{df['Amount Paid'].mean():.0f}")
    m3.metric("🥇 Top Event",      df["Event Name"].value_counts().idxmax())
    top_col = df["College"].value_counts().idxmax()
    m4.metric("🏅 Top College",    top_col[:20] + "…" if len(top_col) > 20 else top_col)

    st.divider()
    col_g1, col_g2 = st.columns(2)

    with col_g1:
        st.subheader("🏆 State × Average Rating")
        state_rating = df.groupby("State")["Rating"].mean().sort_values(ascending=False)
        fig_sr, ax_sr = plt.subplots(figsize=(5.5, 4))
        ax_sr.bar(state_rating.index, state_rating.values,
                  color=PALETTE[:len(state_rating)], edgecolor="white", width=0.55)
        ax_sr.set_ylim(0, 5.5)
        ax_sr.axhline(df["Rating"].mean(), color="#EF4444", lw=1.5, linestyle="--",
                      label=f"Avg {df['Rating'].mean():.2f}")
        ax_sr.legend(fontsize=8)
        ax_sr.set_xticklabels(state_rating.index, rotation=40, ha="right", fontsize=7.5)
        ax_sr.set_ylabel("Avg Rating")
        ax_sr.set_title("State-wise Average Rating", fontweight="bold")
        ax_sr.grid(axis="y", linestyle="--", alpha=0.4)
        fig_sr.tight_layout()
        st.pyplot(fig_sr)
        plt.close(fig_sr)

    with col_g2:
        st.subheader("🎯 Event × Type Split")
        ct = pd.crosstab(df["Event Type"], df["Event Name"])
        fig_ct, ax_ct = plt.subplots(figsize=(5.5, 4))
        ct.T.plot(kind="bar", ax=ax_ct, color=["#4C72B0", "#DD8452"],
                  edgecolor="white", width=0.65)
        ax_ct.set_xticklabels(ax_ct.get_xticklabels(), rotation=35, ha="right", fontsize=7.5)
        ax_ct.set_ylabel("Participant Count")
        ax_ct.set_title("Event × Type Split", fontweight="bold")
        ax_ct.legend(title="Event Type", fontsize=8, title_fontsize=8)
        ax_ct.grid(axis="y", linestyle="--", alpha=0.4)
        fig_ct.tight_layout()
        st.pyplot(fig_ct)
        plt.close(fig_ct)

    st.divider()
    st.subheader("💰 Revenue by State & Event")
    col_rev1, col_rev2 = st.columns(2)

    with col_rev1:
        state_rev = df.groupby("State")["Amount Paid"].sum().sort_values(ascending=False)
        fig_rev1, ax_rev1 = plt.subplots(figsize=(5.5, 4))
        ax_rev1.barh(state_rev.index, state_rev.values,
                     color=PALETTE[:len(state_rev)], edgecolor="white")
        ax_rev1.set_xlabel("Total Amount Paid (₹)")
        ax_rev1.set_title("Revenue by State", fontweight="bold")
        ax_rev1.invert_yaxis()
        ax_rev1.grid(axis="x", linestyle="--", alpha=0.4)
        for i, v in enumerate(state_rev.values):
            ax_rev1.text(v + 50, i, f"₹{v:,}", va="center", fontsize=7.5)
        fig_rev1.tight_layout()
        st.pyplot(fig_rev1)
        plt.close(fig_rev1)

    with col_rev2:
        event_rev = df.groupby("Event Name")["Amount Paid"].sum().sort_values(ascending=False)
        fig_rev2, ax_rev2 = plt.subplots(figsize=(5.5, 4))
        ax_rev2.barh(event_rev.index, event_rev.values,
                     color=PALETTE[:len(event_rev)], edgecolor="white")
        ax_rev2.set_xlabel("Total Amount Paid (₹)")
        ax_rev2.set_title("Revenue by Event", fontweight="bold")
        ax_rev2.invert_yaxis()
        ax_rev2.grid(axis="x", linestyle="--", alpha=0.4)
        for i, v in enumerate(event_rev.values):
            ax_rev2.text(v + 50, i, f"₹{v:,}", va="center", fontsize=7.5)
        fig_rev2.tight_layout()
        st.pyplot(fig_rev2)
        plt.close(fig_rev2)

    st.divider()
    st.subheader("🔍 Participant Data Explorer")
    search_query = st.text_input("Search by name, college or state…", "")
    df_display = df.drop(columns=["Phone Number"], errors="ignore")
    if search_query:
        mask = df_display.apply(
            lambda col: col.astype(str).str.contains(search_query, case=False, na=False)
        ).any(axis=1)
        df_display = df_display[mask]

    st.dataframe(
        df_display.reset_index(drop=True),
        use_container_width=True, height=340,
        column_config={
            "Rating": st.column_config.NumberColumn("⭐ Rating", min_value=1, max_value=5),
            "Amount Paid": st.column_config.NumberColumn("💵 Amount (₹)", format="₹%d"),
        }
    )
    st.caption(f"Showing {len(df_display)} of {len(df)} filtered records")

    st.divider()
    st.subheader("📌 Key Actionable Insights")
    top_state   = df["State"].value_counts().idxmax()
    top_event   = df["Event Name"].value_counts().idxmax()
    top_college = df["College"].value_counts().idxmax()
    best_event_r = df.groupby("Event Name")["Rating"].mean().idxmax()
    pct_positive = round((df["Rating"] >= 4).mean() * 100, 1)

    c1, c2, c3 = st.columns(3)
    with c1:
        st.success(
            f"🗺️ **Geographic Reach**\n\n"
            f"Top state: **{top_state}**\n\n"
            f"States covered: **{df['State'].nunique()}**\n\n"
            f"Strong national-level outreach."
        )
    with c2:
        st.info(
            f"🎯 **Event Performance**\n\n"
            f"Most popular: **{top_event}**\n\n"
            f"Highest rated: **{best_event_r}**\n\n"
            f"**{pct_positive}%** gave 4★ or above."
        )
    with c3:
        st.warning(
            f"🏛️ **College Engagement**\n\n"
            f"Leading: **{top_college}**\n\n"
            f"Total colleges: **{df['College'].nunique()}**\n\n"
            f"Avg fee: **₹{df['Amount Paid'].mean():.0f}**"
        )

st.divider()
st.caption("GATEWAYS-2025 Analytics Dashboard · Built with Streamlit, Pandas, Matplotlib & Seaborn")
