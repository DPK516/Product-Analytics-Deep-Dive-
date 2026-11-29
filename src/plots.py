"""Matplotlib charts used by the notebooks, the dashboard screenshots and the memo."""
import matplotlib.pyplot as plt

PRIMARY, ACCENT, GREY = "#1f4e79", "#e07b00", "#9aa5b1"
plt.rcParams.update({"axes.spines.top": False, "axes.spines.right": False, "font.size": 10,
                     "axes.titleweight": "bold", "figure.dpi": 110})


def funnel_chart(funnel, path=None):
    fig, ax = plt.subplots(figsize=(8, 4))
    steps = funnel["step"].tolist()[::-1]
    pct = funnel["pct_of_sessions"].tolist()[::-1]
    conv = funnel["step_conversion_pct"].tolist()[::-1]
    worst = funnel["step_conversion_pct"].iloc[1:].idxmin()
    colors = [ACCENT if funnel.loc[worst, "step"] == s else PRIMARY for s in steps]
    ax.barh(steps, pct, color=colors)
    for i, (p, c) in enumerate(zip(pct, conv)):
        label = f"{p:.1f}% of sessions" + (f"   (step conversion {c:.1f}%)" if c == c else "")
        ax.text(p + 1, i, label, va="center", fontsize=9)
    ax.set_xlim(0, 150)
    ax.set_xlabel("% of app-open sessions reaching the step")
    ax.set_title("Session funnel (baseline sessions) - weakest step highlighted")
    return _finish(fig, path)


def segment_chart(seg, path=None):
    fig, axes = plt.subplots(1, 2, figsize=(11, 4))
    for ax, dim, title in zip(axes, ["device_tier", "city_tier"], ["Device tier", "City tier"]):
        d = seg[seg["dimension"] == dim].sort_values("detail_to_click_pct")
        ax.barh(d["segment"], d["detail_to_click_pct"], color=PRIMARY)
        for i, v in enumerate(d["detail_to_click_pct"]):
            ax.text(v + 0.3, i, f"{v:.1f}%", va="center")
        ax.set_title(f"Job detail -> Apply click, by {title.lower()}")
        ax.set_xlabel("conversion %")
    return _finish(fig, path)


def retention_chart(ret_src, cohort, path=None):
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.2))
    ax = axes[0]
    for src, g in ret_src.groupby("acquisition_source"):
        g = g.sort_values("day_n")
        ax.plot(g["day_n"], g["retention_pct"], marker="o", label=src)
    ax.set_xticks([1, 7, 30]); ax.set_xticklabels(["D1", "D7", "D30"])
    ax.set_ylabel("% of new users active on that day"); ax.legend(frameon=False)
    ax.set_title("Retention by acquisition source")
    ax = axes[1]
    pivot = cohort.pivot(index="cohort_week", columns="week_number", values="retention_pct")
    im = ax.imshow(pivot.values, aspect="auto", cmap="Blues", vmin=0, vmax=70)
    ax.set_xticks(range(pivot.shape[1])); ax.set_xticklabels([f"W{c}" for c in pivot.columns])
    ax.set_yticks(range(pivot.shape[0])); ax.set_yticklabels([str(i)[:10] for i in pivot.index], fontsize=7)
    ax.set_title("Weekly cohort retention (% active in week)")
    fig.colorbar(im, ax=ax, fraction=0.046)
    return _finish(fig, path)


def stickiness_chart(daily, path=None):
    fig, ax = plt.subplots(figsize=(9, 3.8))
    ax.plot(daily["activity_date"], daily["dau"], color=PRIMARY, label="DAU")
    ax.plot(daily["activity_date"], daily["wau"], color=GREY, label="WAU (rolling 7d)")
    ax.plot(daily["activity_date"], daily["mau"], color=ACCENT, label="MAU (rolling 30d)")
    ax.legend(frameon=False); ax.set_title("Active users over time")
    return _finish(fig, path)


def experiment_chart(res, path=None):
    fig, ax = plt.subplots(figsize=(6, 4))
    vals = [res["p_control"] * 100, res["p_treatment"] * 100]
    ax.bar(["control", "treatment"], vals, color=[GREY, PRIMARY], width=0.5)
    for i, v in enumerate(vals):
        ax.text(i, v + 0.4, f"{v:.1f}%", ha="center")
    ax.set_ylabel("% users applying within 7 days")
    ax.set_title(f"apply_cta_redesign: lift {res['abs_lift']*100:+.1f} pp "
                 f"(95% CI {res['ci_low']*100:.1f} to {res['ci_high']*100:.1f})", fontsize=9)
    ax.set_ylim(0, max(vals) * 1.25)
    return _finish(fig, path)


def _finish(fig, path):
    fig.tight_layout()
    if path:
        fig.savefig(path, bbox_inches="tight")
    return fig
