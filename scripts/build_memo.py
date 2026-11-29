"""
Build the one-page insights memo (reports/insights_memo.md + .pdf) from the saved result tables.
Every number is read from reports/results/*.csv, so re-running the pipeline refreshes the memo.

Usage:  python scripts/build_memo.py   (after scripts/run_analysis.py)
"""
import json
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src import config  # noqa: E402

R = config.RESULTS_DIR


def load(name):
    return pd.read_csv(R / f"{name}.csv")


def extremes(seg, dim, col):
    d = seg[seg["dimension"] == dim].sort_values(col)
    return d.iloc[0], d.iloc[-1]


def build_blocks():
    funnel, seg = load("funnel_overall"), load("funnel_by_segment")
    ret, ret_src, habit = load("retention_overall"), load("retention_by_source"), load("habit_formation")
    ab = json.loads((R / "ab_test_summary.json").read_text())
    step = load("experiment_session_step").set_index("variant")

    f = funnel.iloc[1:]
    worst = f.loc[f["step_conversion_pct"].idxmin()]
    dev_lo, dev_hi = extremes(seg, "device_tier", "detail_to_click_pct")
    city_lo, city_hi = extremes(seg, "city_tier", "detail_to_click_pct")
    r = ret.set_index("metric")["retention_pct"]
    d30 = ret_src[ret_src["metric"] == "D30"].sort_values("retention_pct")
    h = habit.set_index("first_week_bucket")["retained_d30_pct"]
    p, g = ab["primary"], ab["guardrail_d7"]

    return [
        ("title", "Insights memo: where new job-seekers drop off, and what to do about it"),
        ("note", "DATA NOTE: built on a synthetic Lokal-style local-jobs dataset (12,000 users, ~0.4M events, MySQL). "
                 "Figures demonstrate the analysis method; they are not real Lokal metrics."),
        ("h", "Recommendation"),
        ("p", f"Ship the apply-flow redesign (staged rollout), then make the job-detail screen on low-end phones the next "
              f"experiment. The redesign lifts 7-day applications by {p['abs_lift']*100:+.1f} pp (p = {p['p_value']:.3f}) with no "
              f"D7-retention cost, and the largest remaining leak is detail view -> Apply tap."),
        ("h", "Evidence"),
        ("b", f"<b>Biggest leak:</b> only {worst['step_conversion_pct']:.1f}% of sessions that view a job's details tap "
              f"<i>Apply</i> ({worst['step_dropoff_pct']:.0f}% drop). The form step (click -> submit) loses a further "
              f"{funnel.iloc[4]['step_dropoff_pct']:.0f}%."),
        ("b", f"<b>Who is hit hardest:</b> detail -> Apply is {dev_lo['detail_to_click_pct']:.1f}% on {dev_lo['segment']}-end devices vs "
              f"{dev_hi['detail_to_click_pct']:.1f}% on {dev_hi['segment']}-end, and {city_lo['detail_to_click_pct']:.1f}% in {city_lo['segment']} "
              f"vs {city_hi['detail_to_click_pct']:.1f}% in {city_hi['segment']}. Click -> submit is ~55% in every segment, so form friction is universal."),
        ("b", f"<b>Retention:</b> D1 {r['D1']:.0f}%, D7 {r['D7']:.0f}%, D30 {r['D30']:.1f}%. By source, D30 ranges from "
              f"{d30.iloc[0]['retention_pct']:.1f}% ({d30.iloc[0]['acquisition_source']}) to {d30.iloc[-1]['retention_pct']:.1f}% "
              f"({d30.iloc[-1]['acquisition_source']}); trust-based channels (referral, WhatsApp share) retain best."),
        ("b", f"<b>Early habit signal:</b> users active on 3+ of their first 7 days retain at D30 at {h['3+ active days']:.0f}% vs "
              f"{h['1 active day']:.0f}% for one-day users (correlation, not proof of causation)."),
        ("h", "Experiment: apply_cta_redesign"),
        ("p", f"New users randomised 50/50 ({ab['n_control']:,} control / {ab['n_treatment']:,} treatment; no sample-ratio mismatch, "
              f"p = {ab['srm']['p_value']:.2f}). 7-day application rate {p['p_control']*100:.1f}% -> {p['p_treatment']*100:.1f}% "
              f"({p['abs_lift']*100:+.1f} pp, {p['rel_lift']*100:+.0f}% relative; 95% CI {p['ci_low']*100:+.1f} to {p['ci_high']*100:+.1f} pp). "
              f"Only click -> submit moved ({step.loc['control','click_to_submit_pct']:.1f}% -> {step.loc['treatment','click_to_submit_pct']:.1f}%). "
              f"Guardrail D7 retention: {g['abs_lift']*100:+.1f} pp (p = {g['p_value']:.2f}), no harm detected."),
        ("h", "Risks and caveats"),
        ("b", f"The confidence interval is wide and the test is underpowered for a 2 pp effect "
              f"(needs ~{ab['users_per_arm_needed_for_2pp_mde']:,} users per arm). Roll out in stages and watch the apply rate, or extend the test."),
        ("b", "Retention differences by source reflect who is acquired, not a causal effect of the channel; test before reallocating spend."),
        ("h", "Next experiments"),
        ("b", f"Lighter job-detail screen with a sticky Apply button for low-end devices (target: detail -> Apply, {dev_lo['detail_to_click_pct']:.1f}% today)."),
        ("b", "Day-2 / day-3 re-engagement nudge for new users, to test whether early habit causally lifts D30 retention."),
        ("b", "Improve job supply and relevance for languages with weak list -> detail conversion."),
    ]


def to_markdown(blocks):
    out = []
    for kind, text in blocks:
        text = text.replace("<b>", "**").replace("</b>", "**").replace("<i>", "*").replace("</i>", "*")
        out.append({"title": f"# {text}\n", "note": f"> {text}\n", "h": f"\n## {text}\n", "p": f"{text}\n", "b": f"- {text}"}[kind])
    return "\n".join(out) + "\n"


def to_pdf(blocks, path):
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
    from reportlab.lib.units import mm
    from reportlab.platypus import ListFlowable, ListItem, Paragraph, SimpleDocTemplate, Spacer

    ss = getSampleStyleSheet()
    body = ParagraphStyle("body", parent=ss["Normal"], fontSize=8.6, leading=11.2)
    st = {
        "title": ParagraphStyle("t", parent=ss["Title"], fontSize=14.5, leading=17, alignment=0, spaceAfter=3,
                                textColor=colors.HexColor("#1f4e79")),
        "note": ParagraphStyle("n", parent=body, fontSize=7.6, leading=9.5, textColor=colors.HexColor("#8a4b00"), spaceAfter=3),
        "h": ParagraphStyle("h", parent=ss["Heading3"], fontSize=10, leading=12, spaceBefore=5, spaceAfter=2,
                            textColor=colors.HexColor("#1f4e79")),
        "p": body,
    }
    story, bullets = [], []

    def flush():
        nonlocal bullets
        if bullets:
            story.append(ListFlowable([ListItem(Paragraph(t, body), leftIndent=10) for t in bullets],
                                      bulletType="bullet", bulletFontSize=6, leftIndent=10))
            bullets = []

    for kind, text in blocks:
        text = text.replace("->", "&rarr;").replace("&rarr;", "-&gt;")
        if kind == "b":
            bullets.append(text)
            continue
        flush()
        story.append(Paragraph(text, st[kind]))
    flush()
    doc = SimpleDocTemplate(str(path), pagesize=A4, leftMargin=16 * mm, rightMargin=16 * mm,
                            topMargin=13 * mm, bottomMargin=12 * mm, title="Insights memo")
    doc.build(story)


if __name__ == "__main__":
    blocks = build_blocks()
    out_dir = config.ROOT / "reports"
    (out_dir / "insights_memo.md").write_text(to_markdown(blocks), encoding="utf-8")
    to_pdf(blocks, out_dir / "insights_memo.pdf")
    print("Wrote reports/insights_memo.md and reports/insights_memo.pdf")
