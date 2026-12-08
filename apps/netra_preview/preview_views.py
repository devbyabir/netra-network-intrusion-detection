"""Dashboard views backed by the same small illustrative flow collection."""
from collections import Counter
from html import escape

import plotly.graph_objects as go
import streamlit as st

SEVERITIES = ("Low", "Elevated", "High")


def chart(trace, title, palette, key):
    figure = go.Figure(trace)
    figure.update_layout(
        title=f"{title} · illustrative",
        paper_bgcolor=palette["panel"],
        plot_bgcolor=palette["panel"],
        font_color=palette["text"],
        height=320,
        margin=dict(l=40, r=20, t=64, b=40),
        showlegend=False,
    )
    figure.update_xaxes(gridcolor=palette["border"])
    figure.update_yaxes(gridcolor=palette["border"], rangemode="tozero", dtick=1)
    st.plotly_chart(
        figure, theme=None, key=key,
        config={"displaylogo": False, "modeBarButtonsToRemove": ["toImage"]},
    )


def traffic_chart(flows, palette, key):
    counts = Counter(flow["time"][:13] + ":00" for flow in flows)
    hours = sorted(counts)
    chart(
        go.Scatter(
            x=hours, y=[counts[hour] for hour in hours], mode="lines+markers",
            line=dict(color=palette["accent"], width=3),
            hovertemplate="%{x}<br>Example flows: %{y}<extra></extra>",
        ),
        "Traffic trend (UTC)", palette, key,
    )


def distribution(flows, field, categories, title, palette, key):
    counts = Counter(flow[field] for flow in flows)
    chart(
        go.Bar(
            x=categories, y=[counts[category] for category in categories],
            marker_color=palette["accent"],
            hovertemplate="%{x}<br>Example flows: %{y}<extra></extra>",
        ),
        title, palette, key,
    )


def table(rows, columns, caption):
    if not rows:
        st.caption("No illustrative records match these filters.")
        return
    headings = "".join(f'<th scope="col">{escape(label)}</th>' for _, label in columns)
    body = "".join(
        "<tr>" + "".join(f"<td>{escape(str(row[field]))}</td>" for field, _ in columns) + "</tr>"
        for row in rows
    )
    st.html(
        f'<div class="netra-table" role="region" aria-label="{escape(caption)}" tabindex="0">'
        f"<table><caption>{escape(caption)}</caption><thead><tr>{headings}</tr></thead>"
        f"<tbody>{body}</tbody></table></div>"
    )


def alert_rows(flows):
    return sorted(
        (flow for flow in flows if flow["alert"]), key=lambda flow: flow["time"], reverse=True
    )


def command_center(flows, palette):
    examples = alert_rows(flows)
    st.caption("Illustrative KPIs · counts derived from the bundled example records")
    total, alerts_metric, high = st.columns(3)
    total.metric("Example monitored flows", len(flows), border=True)
    alerts_metric.metric("Example threat alerts", len(examples), border=True)
    high.metric("Example high-risk flows", sum(flow["severity"] == "High" for flow in flows), border=True)
    traffic_chart(flows, palette, "command_traffic")
    distribution(examples, "severity", SEVERITIES, "Example alert distribution", palette, "command_severity")
    table(
        examples[:4], (("time", "Time (UTC)"), ("severity", "Example severity"), ("alert", "Activity")),
        "Recent activity · illustrative",
    )


def analytics(flows, palette):
    traffic_chart(flows, palette, "analytics_traffic")
    protocols = sorted({flow["protocol"] for flow in flows})
    distribution(flows, "protocol", protocols, "Protocol distribution", palette, "analytics_protocol")
    distribution(flows, "severity", SEVERITIES, "Severity distribution", palette, "analytics_severity")


def alerts(flows, _palette):
    table(
        alert_rows(flows),
        (("time", "Time (UTC)"), ("id", "Flow"), ("severity", "Example severity"), ("alert", "Description")),
        "Threat alerts · illustrative",
    )


def flow_explorer(flows, _palette):
    query = st.text_input("Search example flow ID or endpoint").strip().casefold()
    protocols = st.multiselect("Protocol", sorted({flow["protocol"] for flow in flows}))
    severities = st.multiselect("Example severity", SEVERITIES)
    matches = [
        flow for flow in flows
        if (not protocols or flow["protocol"] in protocols)
        and (not severities or flow["severity"] in severities)
        and (not query or any(query in flow[field].casefold() for field in ("id", "origin", "destination")))
    ]
    st.caption(f"{len(matches)} of {len(flows)} illustrative flows")
    columns = (
        ("id", "Flow"), ("time", "Time (UTC)"), ("origin", "Source"),
        ("destination", "Destination"), ("protocol", "Protocol"),
        ("bytes", "Bytes"), ("severity", "Example severity"),
    )
    table(matches, columns, "Flow explorer · illustrative")
    selection_key = "preview_selected_flow"
    if not matches:
        st.session_state.pop(selection_key, None)
        return

    by_id = {flow["id"]: flow for flow in matches}
    options = tuple(by_id)
    previous = st.session_state.get(selection_key)
    # Remount the browser control when the filtered options change.
    selected_id = st.selectbox(
        "Select an illustrative flow",
        options,
        index=options.index(previous) if previous in by_id else 0,
        key="preview_flow_choice_" + "_".join(options),
    )
    st.session_state[selection_key] = selected_id
    if selected_id is not None:
        selected_flow = by_id[selected_id]
        details = [
            {"field": label, "value": "—" if selected_flow[field] == "" else selected_flow[field]}
            for field, label in (*columns, ("alert", "Example alert description"))
        ]
        table(details, (("field", "Field"), ("value", "Value")), "Selected flow details · illustrative")
