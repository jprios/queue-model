# app_streamlit.py

import streamlit as st
import matplotlib.pyplot as plt

from Deterministic import DD1K
from Stochastic import MM1, MM1K, MMc, MMcK

if "dd1k_ready" not in st.session_state:
    st.session_state.dd1k_ready = False
if "dd1k_obj" not in st.session_state:
    st.session_state.dd1k_obj = None
if "dd1k_params" not in st.session_state:
    st.session_state.dd1k_params = None

# ------------------------ BASIC CONFIG ------------------------ #

st.set_page_config(
    page_title="Factory Production Queue Simulator",
    layout="wide"
)



st.markdown(
    """
    <style>
        .app-header {
            padding: 1.5rem 0 1rem 0;
            border-bottom: 1px solid #e5e7eb;
        }
        .app-header h1 {
            font-size: 2rem;
            margin-bottom: 0.3rem;
            color: #0f172a;
            font-weight: 700;
        }
        .app-header p {
            color: #4b5563;
            font-size: 0.95rem;
            max-width: 900px;
        }
        .section-title {
            font-size: 1.1rem;
            margin-top: 1.5rem;
            margin-bottom: 0.2rem;
            font-weight: 600;
            color: #111827;
        }
        .section-help {
            font-size: 0.9rem;
            color: #6b7280;
            margin-bottom: 0.8rem;
        }
    </style>
    """,
    unsafe_allow_html=True
)

# ------------------------ HEADER ------------------------ #

st.markdown(
    """
    <div class="app-header">
        <h1>Factory Production Queue Simulator</h1>
        <p>
            This application helps you analyze queue behavior in a factory production flow.
            You can represent items arriving to a workstation (or multiple parallel workstations),
            with optional finite capacity (buffer/WIP limit). By tuning parameters such as
            arrival rate, service rate, and total system capacity, you can quantify congestion,
            bottlenecks, blocking/losses, and utilization.
        </p>
        <p>
            The models below simulate and compute key indicators such as average number of items
            in the system, average waiting time, throughput-related losses (when capacity is finite),
            and resource utilization.
        </p>
    </div>
    """,
    unsafe_allow_html=True
)

# ------------------------ SIDEBAR: CONFIG ------------------------ #

st.sidebar.title("Production line configuration")

model_label = st.sidebar.selectbox(
    "Choose a queueing model",
    [
        "D/D/1/K (deterministic)",
        "M/M/1",
        "M/M/1/K",
        "M/M/c",
        "M/M/c/K"
    ]
)

st.sidebar.markdown(
    """
    **Parameter guide**

    • **λ (lambda)**: average arrival rate of items into the line  
      (items per time unit).

    • **μ (mu)**: average processing/service rate per machine  
      (items processed per time unit per machine).

    • **K**: maximum system capacity (buffer/WIP + machines), in number of items.
      When the system is full, new arrivals cannot enter (loss/blocking/starvation upstream).

    • **c**: number of identical machines working in parallel (servers).

    • **M**: initial number of items already in the system at time zero
      (used in the deterministic model).
    """
)

lambda_val = st.sidebar.number_input(
    "Average arrival rate λ (items / time unit)",
    min_value=0.0,
    value=5.0,
    step=0.1
)

mu_val = st.sidebar.number_input(
    "Average service rate μ (items / time unit per machine)",
    min_value=0.0,
    value=8.0,
    step=0.1
)

K_val = None
c_val = None
M_val = None
customer_limit = None
time_limit = None

if model_label in ["D/D/1/K (deterministic)", "M/M/1/K", "M/M/c/K"]:
    K_val = st.sidebar.number_input(
        "System capacity K (items)",
        min_value=1,
        value=50,
        step=1
    )

if model_label in ["M/M/c", "M/M/c/K"]:
    c_val = st.sidebar.number_input(
        "Number of parallel machines c",
        min_value=1,
        value=2,
        step=1
    )

if model_label == "D/D/1/K (deterministic)":
    M_val = st.sidebar.number_input(
        "Initial items in the system M",
        min_value=0,
        value=0,
        step=1
    )

    st.sidebar.markdown("---")
    st.sidebar.subheader("Deterministic simulation settings")

    customer_limit = st.sidebar.number_input(
        "Maximum number of items simulated",
        min_value=10,
        value=100,
        step=10
    )

    time_limit = st.sidebar.number_input(
        "Simulation time horizon",
        min_value=10,
        value=100,
        step=10
    )

st.sidebar.markdown("---")


btn_calculate = st.sidebar.button("Compute metrics")
if btn_calculate:
    st.session_state.dd1k_ready = True

# ------------------------ HELPERS ------------------------ #

def explain_model(name: str):
    if name.startswith("D/D/1/K"):
        st.markdown(
            """
            <div class="section-help">
            <strong>D/D/1/K</strong> is deterministic: both arrivals and service times are constant over time.
            There is a single machine and a finite total capacity <strong>K</strong> (buffer/WIP + machine).
            When capacity is reached, additional arrivals are blocked/lost, which may represent upstream blocking,
            rejection, or forced downtime of a previous stage.
            </div>
            """,
            unsafe_allow_html=True
        )
    elif name == "M/M/1":
        st.markdown(
            """
            <div class="section-help">
            <strong>M/M/1</strong> models a single-machine workstation where arrivals follow a Poisson process
            and service times are exponential. Capacity is assumed infinite (no physical WIP limit),
            so the queue can grow without bound if the system is overloaded.
            </div>
            """,
            unsafe_allow_html=True
        )
    elif name == "M/M/1/K":
        st.markdown(
            """
            <div class="section-help">
            <strong>M/M/1/K</strong> is a single-machine model with finite system capacity <strong>K</strong>.
            When the system is full, new arrivals do not enter. This is useful to quantify losses due to
            limited buffer/WIP space.
            </div>
            """,
            unsafe_allow_html=True
        )
    elif name == "M/M/c":
        st.markdown(
            """
            <div class="section-help">
            <strong>M/M/c</strong> models one common queue feeding <strong>c</strong> identical parallel machines
            (e.g., multiple inspection stations, parallel assembly cells, or parallel packaging machines).
            Capacity is assumed infinite.
            </div>
            """,
            unsafe_allow_html=True
        )
    elif name == "M/M/c/K":
        st.markdown(
            """
            <div class="section-help">
            <strong>M/M/c/K</strong> combines parallel machines with a finite total capacity <strong>K</strong>.
            When the system is full, new arrivals are blocked/lost. This is suitable when WIP space is constrained
            or excessive accumulation is unacceptable.
            </div>
            """,
            unsafe_allow_html=True
        )


import numpy as np
import matplotlib.pyplot as plt
from matplotlib.ticker import MaxNLocator

def plot_dd1k(dd1k_obj, K: int, lambda_val: float, mu_val: float, M_val: int):
    """
    Renders a single dashboard-like figure with all D/D/1/K charts in a grid layout.
    Uses Streamlit-friendly sizing via use_container_width=True at render time.
    """

    # ---------- Helpers ----------
    def _style_ax(ax, title, xlabel=None, ylabel=None):
        ax.set_title(title, pad=8, fontsize=12, fontweight="semibold")
        if xlabel:
            ax.set_xlabel(xlabel)
        if ylabel:
            ax.set_ylabel(ylabel)
        ax.grid(True, alpha=0.25, linewidth=0.8)
        ax.yaxis.set_major_locator(MaxNLocator(integer=True))
        # minimal look
        ax.spines["top"].set_alpha(0.2)
        ax.spines["right"].set_alpha(0.2)

    def _get_time_series(y):
        """
        Attempts to respect dd1k_obj.time_limit if the list is longer.
        Assumes 'one point per time unit' if we don't have explicit time stamps.
        """
        y = np.asarray(y, dtype=float)
        T = int(getattr(dd1k_obj, "time_limit", len(y) - 1))

        # If series is longer than T+1, cut it.
        if len(y) > (T + 1):
            y = y[:T + 1]

        t = np.arange(len(y), dtype=float)
        return t, y, T

    # ---------- Data ----------
    # 1) System size per time
    t_sys, y_sys, T = _get_time_series(dd1k_obj.system_size_per_time)

    # 2) Queue time per item
    q = np.asarray(dd1k_obj.queue_time, dtype=float) if hasattr(dd1k_obj, "queue_time") else np.array([])
    # 3) Total time per item
    tot = np.asarray(dd1k_obj.total_time, dtype=float) if hasattr(dd1k_obj, "total_time") else np.array([])
    # 4) Departures per item
    dep = np.asarray(dd1k_obj.departures, dtype=float) if hasattr(dd1k_obj, "departures") else np.array([])
    # 5) Losses / balking
    losses = np.asarray(dd1k_obj.balking_customers, dtype=float) if hasattr(dd1k_obj, "balking_customers") else np.array([])

    # Keep item-based plots readable (cap to first N)
    Nmax = 200
    q_plot = q[:Nmax]
    tot_plot = tot[:Nmax]
    dep_plot = dep[:Nmax]
    losses_plot = losses[:Nmax]

    idx_q = np.arange(len(q_plot))
    idx_tot = np.arange(len(tot_plot))
    idx_dep = np.arange(len(dep_plot))
    idx_loss = np.arange(len(losses_plot))

    # ---------- Figure Layout ----------
    # 3x2 grid (last cell used for a summary panel)
    fig, axes = plt.subplots(3, 2, figsize=(12, 9))
    fig.subplots_adjust(top=0.90, hspace=0.55, wspace=0.25)

    # Suptitle with scenario
    rho = (lambda_val / mu_val) if (mu_val and mu_val > 0) else np.nan
    fig.suptitle(
        f"D/D/1/K — Factory Queue Dashboard | λ={lambda_val:.3g}, μ={mu_val:.3g}, ρ={rho:.3g}, K={K}, M={M_val}, T={T}",
        fontsize=14,
        fontweight="bold"
    )

    # ---------- Plot 1: Items in the system over time ----------
    ax = axes[0, 0]
    ax.step(t_sys, y_sys, where="post", linewidth=1.8)
    # capacity reference
    ax.axhline(K, linestyle="--", linewidth=1.2, alpha=0.7)
    ax.set_xlim(0, T)
    _style_ax(ax, "Items in the system over time", xlabel="Time", ylabel="Number of items")

    # ---------- Plot 2: Queue waiting time per item ----------
    ax = axes[0, 1]
    if len(q_plot) > 0:
        ax.plot(idx_q, q_plot, linewidth=1.6)
        ax.set_xlim(0, max(10, len(q_plot) - 1))
    _style_ax(ax, f"Queue waiting time per item (first {min(Nmax, len(q))})", xlabel="Item index", ylabel="Time")

    # ---------- Plot 3: Total time in system per item ----------
    ax = axes[1, 0]
    if len(tot_plot) > 0:
        ax.plot(idx_tot, tot_plot, linewidth=1.6)
        ax.set_xlim(0, max(10, len(tot_plot) - 1))
    _style_ax(ax, f"Total time in system per item (first {min(Nmax, len(tot))})", xlabel="Item index", ylabel="Time")

    # ---------- Plot 4: Departure time per item ----------
    ax = axes[1, 1]
    if len(dep_plot) > 0:
        ax.plot(idx_dep, dep_plot, linewidth=1.6)
        ax.set_xlim(0, max(10, len(dep_plot) - 1))
    _style_ax(ax, f"Departure time per item (first {min(Nmax, len(dep))})", xlabel="Item index", ylabel="Departure time")

    # ---------- Plot 5: Losses due to capacity ----------
    ax = axes[2, 0]
    if len(losses_plot) > 0:
        # Show events as vertical impulses (but lighter than stem)
        nonzero = losses_plot > 0
        ax.vlines(idx_loss[nonzero], 0, losses_plot[nonzero], linewidth=1.6, alpha=0.85)
        ax.set_xlim(0, max(10, len(losses_plot) - 1))
    _style_ax(ax, f"Blocked/Lost items due to capacity (first {min(Nmax, len(losses))})", xlabel="Item index", ylabel="Loss indicator")

    # ---------- Panel 6: Summary stats ----------
    ax = axes[2, 1]
    ax.axis("off")

    # Simple summary
    sys_mean = float(np.mean(y_sys)) if len(y_sys) else np.nan
    sys_max = float(np.max(y_sys)) if len(y_sys) else np.nan
    hitK = float(np.mean(y_sys >= K)) if len(y_sys) else np.nan
    q_mean = float(np.mean(q)) if len(q) else np.nan
    tot_mean = float(np.mean(tot)) if len(tot) else np.nan
    loss_events = int(np.sum(losses > 0)) if len(losses) else 0

    summary = (
        "Summary\n"
        f"• Avg items in system: {sys_mean:.3g}\n"
        f"• Max items in system: {sys_max:.3g}\n"
        f"• Time at capacity (≈): {hitK*100:.1f}%\n"
        f"• Avg queue wait: {q_mean:.3g}\n"
        f"• Avg total time: {tot_mean:.3g}\n"
        f"• Loss events: {loss_events}\n"
    )

    ax.text(
        0.0, 1.0, summary,
        va="top",
        fontsize=12,
        family="monospace"
    )

    return fig


# ------------------------ MAIN CONTENT ------------------------ #

col_left, col_right = st.columns([2, 3])

with col_left:
    st.markdown('<div class="section-title">Selected model description</div>', unsafe_allow_html=True)
    explain_model(model_label)

    st.markdown(
        """
        <div class="section-title">How to interpret results in factory production</div>
        <div class="section-help">
        • Check whether the service rate <strong>μ</strong> (per machine) is greater than the arrival rate <strong>λ</strong>.
          If not, the queue tends to grow and congestion increases over time.<br><br>
        • Metrics like <strong>L</strong> (average items in the system) and <strong>Lq</strong> (average items waiting)
          quantify typical WIP levels and help identify bottlenecks.<br><br>
        • <strong>W</strong> and <strong>Wq</strong> (average time in system and average waiting time) indicate lead time,
          cycle time, and how long items spend queued vs. being processed.<br><br>
        • Utilization <strong>ρ</strong> shows whether resources are underused (very low ρ) or near saturation (ρ close to 1),
          which usually increases queue length variability and the risk of blocking/losses in finite-capacity systems.
        </div>
        """,
        unsafe_allow_html=True
    )

with col_right:
    st.markdown('<div class="section-title">Results</div>', unsafe_allow_html=True)

    if not btn_calculate:
        st.info(
            "Set the production line parameters in the sidebar and click **Compute metrics** "
            "to view results."
        )
    else:
        try:
            if model_label == "D/D/1/K (deterministic)":
                if lambda_val <= 0 or mu_val <= 0:
                    st.error("For the deterministic model, λ and μ must be strictly positive.")
                else:
                    # botão
                    if btn_calculate:
                        st.session_state.dd1k_ready = True

                    # parâmetros que definem o "estado" do cenário
                    params = (
                        float(lambda_val),
                        float(mu_val),
                        int(K_val),
                        int(M_val),
                        int(customer_limit),
                        int(time_limit),
                    )

                    # recalcula apenas quando necessário
                    need_recompute = (
                        (st.session_state.dd1k_obj is None)
                        or (st.session_state.dd1k_params != params)
                        or btn_calculate
                    )

                    if st.session_state.dd1k_ready and need_recompute:
                        dd1k = DD1K(str(lambda_val), str(mu_val), str(K_val), str(M_val),
                                    customer_limit=int(customer_limit),
                                    time_limit=int(time_limit))
                        dd1k.customer_limit = int(customer_limit)
                        dd1k.time_limit = int(time_limit)

                        st.session_state.dd1k_obj = dd1k
                        st.session_state.dd1k_params = params

                    if (not st.session_state.dd1k_ready) or (st.session_state.dd1k_obj is None):
                        st.info("Set the production line parameters in the sidebar and click **Compute metrics** to view results.")
                    else:
                        dd1k = st.session_state.dd1k_obj
                        st.success("Deterministic simulation completed successfully.")

                        st.markdown(
                            """
                            <div class="section-help">
                            All charts are shown below. Change parameters and click <strong>Compute metrics</strong> to update.
                            </div>
                            """,
                            unsafe_allow_html=True
                        )

                        # ---- DASHBOARD EM GRADE (ÚNICA FIGURA) ----
                        fig = plot_dd1k(
                            dd1k_obj=dd1k,
                            K=int(K_val),
                            lambda_val=float(lambda_val),
                            mu_val=float(mu_val),
                            M_val=int(M_val),
                        )

                        st.pyplot(fig, use_container_width=True)
            elif model_label == "M/M/1":
                mm1 = MM1(str(lambda_val), str(mu_val))
                if mm1.get_mu() <= mm1.get_lambda():
                    st.warning(
                        "Service rate μ is less than or equal to arrival rate λ. "
                        "The queue tends to build up continuously. "
                        "Consider increasing capacity (μ) or adding parallel machines."
                    )

                L = mm1.capital_l()
                Lq = mm1.capital_lq()
                W = mm1.capital_w()
                Wq = mm1.capital_wq()
                rho = mm1.get_rho()

                c1, c2, c3 = st.columns(3)
                c1.metric("L (items in system)", f"{L:.4f}")
                c2.metric("Lq (items waiting)", f"{Lq:.4f}")
                c3.metric("ρ (machine utilization)", f"{rho:.4f}")

                c4, c5 = st.columns(2)
                c4.metric("W (avg time in system)", f"{W:.4f} t.u.")
                c5.metric("Wq (avg waiting time)", f"{Wq:.4f} t.u.")

            elif model_label == "M/M/1/K":
                mm1k = MM1K(str(lambda_val), str(mu_val), str(K_val))

                L = mm1k.capital_l()
                Lq = mm1k.capital_lq()
                W = mm1k.capital_w()
                Wq = mm1k.capital_wq()
                rho = mm1k.get_rho()

                c1, c2, c3 = st.columns(3)
                c1.metric("L (items in system)", f"{L:.4f}")
                c2.metric("Lq (items waiting)", f"{Lq:.4f}")
                c3.metric("ρ (machine utilization)", f"{rho:.4f}")

                c4, c5 = st.columns(2)
                c4.metric("W (avg time in system)", f"{W:.4f} t.u.")
                c5.metric("Wq (avg waiting time)", f"{Wq:.4f} t.u.")

            elif model_label == "M/M/c":
                mmc = MMc(str(lambda_val), str(mu_val), str(c_val))

                L = mmc.capital_l()
                Lq = mmc.capital_lq()
                W = mmc.capital_w()
                Wq = mmc.capital_wq()
                rho = mmc.get_rho()

                c1, c2, c3 = st.columns(3)
                c1.metric("L (items in system)", f"{L:.4f}")
                c2.metric("Lq (items waiting)", f"{Lq:.4f}")
                c3.metric("ρ (avg utilization per machine)", f"{rho:.4f}")

                c4, c5 = st.columns(2)
                c4.metric("W (avg time in system)", f"{W:.4f} t.u.")
                c5.metric("Wq (avg waiting time)", f"{Wq:.4f} t.u.")

            elif model_label == "M/M/c/K":
                mmck = MMcK(str(lambda_val), str(mu_val), str(c_val), str(K_val))

                L = mmck.capital_l()
                Lq = mmck.capital_lq()
                W = mmck.capital_w()
                Wq = mmck.capital_wq()
                rho = mmck.get_rho()

                c1, c2, c3 = st.columns(3)
                c1.metric("L (items in system)", f"{L:.4f}")
                c2.metric("Lq (items waiting)", f"{Lq:.4f}")
                c3.metric("ρ (avg utilization per machine)", f"{rho:.4f}")

                c4, c5 = st.columns(2)
                c4.metric("W (avg time in system)", f"{W:.4f} t.u.")
                c5.metric("Wq (avg waiting time)", f"{Wq:.4f} t.u.")

        except ZeroDivisionError as zde:
            st.error(f"A division by zero occurred while computing metrics: {zde}")
        except Exception as e:
            st.error(f"An error occurred while computing the model: {e}")