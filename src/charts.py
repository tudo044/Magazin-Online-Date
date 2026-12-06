from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import matplotlib.ticker as ticker
import seaborn as sns

FIGURES_DIR = Path(__file__).resolve().parent.parent / "reports" / "figures"
MAIN_COLOR = "#257de0"
MUTED_COLOR = "#b8c4d2"
TEXT_COLOR = "#191919"
SECONDARY_TEXT = "#666666"


def apply_style():
    sns.set_theme(style="whitegrid", font_scale=1.0)
    plt.rcParams.update({
        "axes.edgecolor": "#d0d0d0",
        "axes.labelcolor": SECONDARY_TEXT,
        "axes.titlecolor": TEXT_COLOR,
        "axes.titlesize": 13,
        "axes.titleweight": "bold",
        "axes.titlelocation": "left",
        "xtick.color": SECONDARY_TEXT,
        "ytick.color": SECONDARY_TEXT,
        "grid.color": "#ececec",
        "figure.dpi": 110,
        "savefig.dpi": 150,
        "savefig.bbox": "tight",
    })


def pounds(value, _position=None):
    if abs(value) >= 1_000_000:
        return f"£{value / 1_000_000:.1f}M"
    if abs(value) >= 1_000:
        return f"£{value / 1_000:.0f}k"
    return f"£{value:.0f}"


def save(figure, name, figures_dir=FIGURES_DIR):
    figures_dir.mkdir(parents=True, exist_ok=True)
    path = figures_dir / name
    figure.savefig(path)
    plt.close(figure)
    return path


def plot_monthly_revenue(months):
    figure, axis = plt.subplots(figsize=(10, 4.5))
    complete = months.iloc[:-1]
    axis.plot(complete["month"], complete["revenue"], color=MAIN_COLOR, linewidth=2, marker="o", markersize=4)
    axis.plot(months["month"].iloc[-2:], months["revenue"].iloc[-2:], color=MAIN_COLOR, linewidth=2, linestyle=":")
    axis.scatter(months["month"].iloc[-1:], months["revenue"].iloc[-1:], color="white", edgecolor=MAIN_COLOR, zorder=3)
    for _, row in months.nlargest(2, "revenue").iterrows():
        axis.annotate(
            f"{row['month']:%b %Y}\n{pounds(row['revenue'])}",
            (row["month"], row["revenue"]),
            textcoords="offset points", xytext=(-10, 8), ha="right", fontsize=9, color=TEXT_COLOR,
        )
    axis.annotate(
        "Dec 2011\n(data ends on the 9th)",
        (months["month"].iloc[-1], months["revenue"].iloc[-1]),
        textcoords="offset points", xytext=(-8, -30), ha="right", fontsize=9, color=SECONDARY_TEXT,
    )
    axis.yaxis.set_major_formatter(ticker.FuncFormatter(pounds))
    axis.set_ylim(0, months["revenue"].max() * 1.2)
    axis.set_title("Monthly revenue: sales peak every November")
    axis.set_xlabel("")
    axis.set_ylabel("Revenue")
    return save(figure, "01_monthly_revenue.png")


def plot_countries_outside_uk(countries, limit=10):
    others = countries[countries["country"] != "United Kingdom"].head(limit).iloc[::-1]
    uk_share = countries.loc[countries["country"] == "United Kingdom", "revenue_share"].iloc[0]
    figure, axis = plt.subplots(figsize=(9, 5))
    axis.barh(others["country"], others["revenue"], color=MAIN_COLOR, height=0.6)
    for position, (revenue, customers) in enumerate(zip(others["revenue"], others["customers"])):
        axis.text(revenue, position, f"  {pounds(revenue)} · {customers} customers", va="center", fontsize=9, color=TEXT_COLOR)
    axis.xaxis.set_major_formatter(ticker.FuncFormatter(pounds))
    axis.set_xlim(0, others["revenue"].max() * 1.45)
    axis.set_title(f"Top {limit} countries outside the UK (the UK alone is {uk_share:.0%} of revenue)")
    axis.set_xlabel("Revenue")
    axis.grid(axis="y", visible=False)
    return save(figure, "02_top_countries_outside_uk.png")


def plot_top_products(products):
    ordered = products.iloc[::-1]
    labels = ordered["description"].str.title()
    figure, axis = plt.subplots(figsize=(9, 5))
    axis.barh(labels, ordered["revenue"], color=MAIN_COLOR, height=0.6)
    for position, (revenue, units) in enumerate(zip(ordered["revenue"], ordered["units_sold"])):
        axis.text(revenue, position, f"  {pounds(revenue)} · {units:,} units", va="center", fontsize=9, color=TEXT_COLOR)
    axis.xaxis.set_major_formatter(ticker.FuncFormatter(pounds))
    axis.set_xlim(0, ordered["revenue"].max() * 1.4)
    axis.set_title(f"Top {len(products)} products by revenue")
    axis.set_xlabel("Revenue")
    axis.grid(axis="y", visible=False)
    return save(figure, "03_top_products.png")


def plot_orders_heatmap(table):
    figure, axis = plt.subplots(figsize=(11, 4))
    sns.heatmap(
        table, cmap="Blues", linewidths=2, linecolor="white",
        annot=True, fmt="d", annot_kws={"fontsize": 8}, cbar_kws={"label": "Orders"}, ax=axis,
    )
    axis.set_title("When customers order: weekdays around midday, almost never on Saturday")
    axis.set_xlabel("Hour of day")
    axis.set_ylabel("")
    axis.tick_params(axis="y", rotation=0)
    return save(figure, "04_orders_by_weekday_and_hour.png")


def plot_segments(summary):
    figure, axes = plt.subplots(1, 2, figsize=(11, 4.5), sharey=True)
    labels = summary.index[::-1]
    for axis, column, title in [
        (axes[0], "customer_share", "Share of customers"),
        (axes[1], "revenue_share", "Share of revenue"),
    ]:
        values = summary[column].iloc[::-1]
        colors = [MAIN_COLOR if label == "Champions" else MUTED_COLOR for label in labels]
        axis.barh(labels, values, color=colors, height=0.6)
        for position, value in enumerate(values):
            axis.text(value, position, f"  {value:.0%}", va="center", fontsize=9, color=TEXT_COLOR)
        axis.xaxis.set_major_formatter(ticker.PercentFormatter(1.0, decimals=0))
        axis.set_xlim(0, 0.85)
        axis.set_title(title, fontsize=11, fontweight="normal")
        axis.grid(axis="y", visible=False)
    figure.suptitle("RFM segments: a quarter of customers bring in most of the revenue", x=0.01, ha="left", fontsize=13, fontweight="bold")
    figure.tight_layout()
    return save(figure, "05_rfm_segments.png")


def plot_revenue_concentration(curve):
    figure, axis = plt.subplots(figsize=(7, 5))
    axis.plot(curve["customer_share"], curve["revenue_share"], color=MAIN_COLOR, linewidth=2)
    axis.plot([0, 1], [0, 1], color=MUTED_COLOR, linewidth=1, linestyle="--")
    for share in [0.1, 0.2]:
        revenue_share = curve.loc[curve["customer_share"] <= share, "revenue_share"].iloc[-1]
        axis.scatter([share], [revenue_share], color=MAIN_COLOR, s=40, edgecolor="white", zorder=3)
        axis.annotate(
            f"top {share:.0%} of customers\n→ {revenue_share:.0%} of revenue",
            (share, revenue_share), textcoords="offset points", xytext=(12, -28), fontsize=9, color=TEXT_COLOR,
        )
    axis.text(0.62, 0.55, "equal spending", rotation=35, fontsize=9, color=SECONDARY_TEXT)
    axis.xaxis.set_major_formatter(ticker.PercentFormatter(1.0, decimals=0))
    axis.yaxis.set_major_formatter(ticker.PercentFormatter(1.0, decimals=0))
    axis.set_xlim(0, 1)
    axis.set_ylim(0, 1.02)
    axis.set_title("Revenue is concentrated in few customers")
    axis.set_xlabel("Customers, from highest to lowest spend")
    axis.set_ylabel("Cumulative share of revenue")
    return save(figure, "06_revenue_concentration.png")
