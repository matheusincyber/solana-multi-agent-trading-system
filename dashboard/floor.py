"""Render a portable dashboard snapshot from the same result as the order ledger."""
from html import escape
from pathlib import Path

ROLES = [
    ("Scout", "Token discovery", "Candidate discovery is outside this synthetic run."),
    ("Filter", "Candidate screening", "This run contains no holder or liquidity checks."),
    ("Bear", "Counterarguments", "This run records no objections."),
    ("Analyst", "Evidence review", "This run records no analyst reviews."),
    ("Executor", "Paper fills", "The simulator records fills in the ledger below."),
    ("Risk", "Risk decisions", "Stops appear in the fill ledger. Independent risk decisions are unavailable."),
]


def render_floor(result, output):
    orders = result["orders"]
    cards = []
    colors = ["#80d3b3", "#a9aff8", "#eea87e", "#6bc7ed", "#ffd685", "#dba8ef"]
    for (name, job, detail), color in zip(ROLES, colors):
        status = f"{len(orders)} simulated fills" if name == "Executor" else "No agent telemetry"
        cards.append(f"""<details style="--agent:{color}"><summary>
        <span class="station" aria-hidden="true"><i></i><b></b><em></em></span>
        <strong>{name}</strong><small>{job}</small><span class="status">{status}</span>
        </summary><p>{detail}</p></details>""")
    rows = []
    for order in reversed(orders):
        values = [order["timestamp"], order["side"], order["quantity"], order["price"],
                  order["reason"], order["realized_pnl"]]
        rows.append("<tr>" + "".join(f"<td>{escape(str(v)) if v != '' else '—'}</td>" for v in values) + "</tr>")
    page = Path(__file__).with_name("floor.html").read_text(encoding="utf-8")
    fields = {"CASH": f'${result["ending_cash"]:.2f}', "EQUITY": f'${result["marked_equity_before_exit_cost"]:.2f}',
              "COUNT": str(len(orders)), "POSITION": "Open" if result["open_position"] else "Flat",
              "DESKS": "".join(cards), "ROWS": "".join(rows) or '<tr><td colspan="6">No simulated fills in this run.</td></tr>'}
    for key, value in fields.items():
        page = page.replace("{{" + key + "}}", value)
    (output / "dashboard.html").write_text(page, encoding="utf-8")
