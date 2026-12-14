"""Generate executive-grade EDA charts for Coffee Shop Sales portfolio project."""

from pathlib import Path
import matplotlib.pyplot as plt
import matplotlib.ticker as mtick
import pandas as pd
import seaborn as sns

PROJECT_DIR = Path(__file__).resolve().parents[1]
CLEAN_FILE = PROJECT_DIR / "output" / "cleaned_coffee_shop_sales.csv"
CHARTS_DIR = PROJECT_DIR / "charts"
CHARTS_DIR.mkdir(parents=True, exist_ok=True)

# Palette: warm coffee + slate executive theme
BG = "#F8FAFC"
CARD = "#FFFFFF"
TEXT = "#0F172A"
MUTED = "#64748B"
ACCENT = "#92400E"       # Espresso amber-brown
ACCENT_LIGHT = "#D97706" # Warm caramel
TEAL = "#0F766E"         # Secondary contrast
SLATE = "#CBD5E1"


def setup_style() -> None:
    sns.set_theme(style="whitegrid")
    plt.rcParams.update({
        "figure.facecolor": BG,
        "axes.facecolor": CARD,
        "axes.edgecolor": "#E2E8F0",
        "axes.labelcolor": TEXT,
        "xtick.color": MUTED,
        "ytick.color": MUTED,
        "text.color": TEXT,
        "grid.color": "#F1F5F9",
        "font.size": 10.5,
    })


def chart_monthly_trend(df: pd.DataFrame) -> None:
    monthly = (
        df.groupby(["year_month", "month_name"], as_index=False)
        .agg(revenue=("revenue", "sum"), units=("transaction_qty", "sum"))
        .sort_values("year_month")
    )
    fig, ax = plt.subplots(figsize=(10, 5.2), dpi=200)
    bars = ax.bar(monthly["month_name"], monthly["revenue"], color=ACCENT, width=0.55, zorder=3)
    ax.plot(monthly["month_name"], monthly["revenue"], color=ACCENT_LIGHT, marker="o", linewidth=2.2, zorder=4)

    for bar, val in zip(bars, monthly["revenue"]):
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            val + 3500,
            f"${val/1000:.1f}K",
            ha="center",
            va="bottom",
            fontsize=9.5,
            fontweight="bold",
            color=TEXT,
        )

    growth = (monthly["revenue"].iloc[-1] / monthly["revenue"].iloc[0] - 1) * 100
    ax.set_title(
        f"Monthly Revenue Grew +{growth:.1f}% From January to June 2023",
        fontsize=13.5,
        fontweight="bold",
        loc="left",
        pad=14,
    )
    ax.set_ylabel("Total Revenue ($)")
    ax.yaxis.set_major_formatter(mtick.FuncFormatter(lambda x, _: f"${x/1000:.0f}K"))
    ax.set_ylim(0, monthly["revenue"].max() * 1.16)
    sns.despine(top=True, right=True)
    plt.tight_layout()
    plt.savefig(CHARTS_DIR / "01_monthly_revenue_trend.png", dpi=200)
    plt.close()


def chart_store_comparison(df: pd.DataFrame) -> None:
    stores = (
        df.groupby("store_location", as_index=False)
        .agg(revenue=("revenue", "sum"), tx=("transaction_id", "count"), avg_ticket=("revenue", "mean"))
        .sort_values("revenue", ascending=True)
    )
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.8), dpi=200)

    colors = [SLATE, SLATE, ACCENT]
    bars1 = axes[0].barh(stores["store_location"], stores["revenue"], color=colors, height=0.52)
    axes[0].set_title("Total Revenue by Store", fontsize=12, fontweight="bold", loc="left")
    axes[0].xaxis.set_major_formatter(mtick.FuncFormatter(lambda x, _: f"${x/1000:.0f}K"))
    axes[0].set_xlim(0, stores["revenue"].max() * 1.22)
    for b, v in zip(bars1, stores["revenue"]):
        axes[0].text(v + 4000, b.get_y() + b.get_height() / 2, f"${v:,.0f}", va="center", fontsize=9.5, fontweight="bold")

    bars2 = axes[1].barh(stores["store_location"], stores["avg_ticket"], color=[SLATE, TEAL, ACCENT_LIGHT], height=0.52)
    axes[1].set_title("Avg Transaction Value ($)", fontsize=12, fontweight="bold", loc="left")
    axes[1].xaxis.set_major_formatter(mtick.StrMethodFormatter("${x:.2f}"))
    axes[1].set_xlim(0, stores["avg_ticket"].max() * 1.22)
    for b, v in zip(bars2, stores["avg_ticket"]):
        axes[1].text(v + 0.08, b.get_y() + b.get_height() / 2, f"${v:.2f}", va="center", fontsize=9.5, fontweight="bold")

    fig.suptitle("Store Performance: All 3 Locations Contribute Nearly Equal Revenue (~33% Each)", fontsize=13.5, fontweight="bold", x=0.04, ha="left", y=0.98)
    for ax in axes:
        sns.despine(ax=ax, top=True, right=True)
    plt.tight_layout(rect=[0, 0, 1, 0.93])
    plt.savefig(CHARTS_DIR / "02_store_performance_comparison.png", dpi=200)
    plt.close()


def chart_hourly_heatmap(df: pd.DataFrame) -> None:
    day_order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    piv = (
        df.pivot_table(index="day_of_week", columns="transaction_hour", values="revenue", aggfunc="sum", fill_value=0)
        .reindex(day_order)
    )
    fig, ax = plt.subplots(figsize=(11.5, 4.8), dpi=200)
    sns.heatmap(
        piv / 1000.0,
        cmap="YlOrBr",
        linewidths=0.5,
        linecolor="#FFFFFF",
        cbar_kws={"label": "Revenue ($ Thousands)"},
        ax=ax,
    )
    ax.set_title("Peak Sales Window: 08:00–10:00 AM Drives Maximum Daily Revenue Across All Days", fontsize=13, fontweight="bold", loc="left", pad=12)
    ax.set_xlabel("Hour of Day (24h)")
    ax.set_ylabel("")
    plt.tight_layout()
    plt.savefig(CHARTS_DIR / "03_hourly_daypart_heatmap.png", dpi=200)
    plt.close()


def chart_category_and_products(df: pd.DataFrame) -> None:
    cats = df.groupby("product_category", as_index=False)["revenue"].sum().sort_values("revenue", ascending=True)
    top_prods = df.groupby("product_detail", as_index=False)["revenue"].sum().sort_values("revenue", ascending=True).tail(10)

    fig, axes = plt.subplots(1, 2, figsize=(12.5, 5.4), dpi=200)

    cat_colors = [SLATE] * (len(cats) - 2) + [TEAL, ACCENT]
    b1 = axes[0].barh(cats["product_category"], cats["revenue"], color=cat_colors, height=0.6)
    axes[0].set_title("Revenue by Product Category", fontsize=12, fontweight="bold", loc="left")
    axes[0].xaxis.set_major_formatter(mtick.FuncFormatter(lambda x, _: f"${x/1000:.0f}K"))
    axes[0].set_xlim(0, cats["revenue"].max() * 1.24)
    for b, v in zip(b1, cats["revenue"]):
        axes[0].text(v + 4000, b.get_y() + b.get_height() / 2, f"${v/1000:.1f}K", va="center", fontsize=9)

    b2 = axes[1].barh(top_prods["product_detail"], top_prods["revenue"], color=ACCENT_LIGHT, height=0.6)
    axes[1].set_title("Top 10 Menu Items by Revenue", fontsize=12, fontweight="bold", loc="left")
    axes[1].xaxis.set_major_formatter(mtick.FuncFormatter(lambda x, _: f"${x/1000:.0f}K"))
    axes[1].set_xlim(0, top_prods["revenue"].max() * 1.24)
    for b, v in zip(b2, top_prods["revenue"]):
        axes[1].text(v + 350, b.get_y() + b.get_height() / 2, f"${v/1000:.1f}K", va="center", fontsize=9)

    fig.suptitle("Coffee & Tea Generate Over 66% of Revenue, Led by Chai & Hot Chocolate", fontsize=13.5, fontweight="bold", x=0.03, ha="left", y=0.98)
    for ax in axes:
        sns.despine(ax=ax, top=True, right=True)
    plt.tight_layout(rect=[0, 0, 1, 0.93])
    plt.savefig(CHARTS_DIR / "04_category_and_top_products.png", dpi=200)
    plt.close()


def chart_menu_matrix(df: pd.DataFrame) -> None:
    menu_cats = ["Coffee", "Tea", "Drinking Chocolate", "Bakery"]
    items = (
        df[df["product_category"].isin(menu_cats)]
        .groupby(["product_detail", "product_category"], as_index=False)
        .agg(units=("transaction_qty", "sum"), revenue=("revenue", "sum"), avg_price=("unit_price", "mean"))
    )
    med_units = items["units"].median()
    med_price = items["avg_price"].median()

    fig, ax = plt.subplots(figsize=(10.5, 5.8), dpi=200)
    palette = {
        "Coffee": ACCENT,
        "Tea": TEAL,
        "Drinking Chocolate": ACCENT_LIGHT,
        "Bakery": "#64748B",
    }
    sns.scatterplot(
        data=items,
        x="units",
        y="avg_price",
        size="revenue",
        sizes=(55, 380),
        hue="product_category",
        palette=palette,
        alpha=0.84,
        ax=ax,
    )
    ax.axvline(med_units, color=MUTED, linestyle="--", linewidth=1.1)
    ax.axhline(med_price, color=MUTED, linestyle="--", linewidth=1.1)

    # Clean non-overlapping callouts placed in open whitespace
    top3 = items.nlargest(3, "revenue").reset_index(drop=True)
    placements = [
        (3350, 4.75, "right"),   # Sustainably Grown Organic Lg
        (3350, 4.42, "right"),   # Dark chocolate Lg
        (3350, 4.10, "right"),   # Latte Rg
    ]
    for idx, row in top3.iterrows():
        tx, ty, ha_align = placements[idx]
        ax.annotate(
            f"{row['product_detail']} (${row['revenue']:,.0f})",
            xy=(row["units"], row["avg_price"]),
            xytext=(tx, ty),
            textcoords="data",
            ha=ha_align,
            va="center",
            fontsize=8.5,
            fontweight="bold",
            color=TEXT,
            arrowprops=dict(arrowstyle="->", color=MUTED, lw=0.9),
        )

    ax.text(5080, 5.15, "STARS (High Volume + Higher Price)", fontsize=9, fontweight="bold", color=TEAL, ha="right")
    ax.text(5080, 2.04, "TRAFFIC DRIVERS (High Volume + Lower Price)", fontsize=9, fontweight="bold", color=ACCENT, ha="right")
    ax.text(1750, 5.15, "PUZZLES (Lower Volume + Higher Price)", fontsize=9, fontweight="bold", color=MUTED, ha="left")

    ax.set_title("Core Menu Matrix (Beverages & Bakery): High-Price Large Drinks Lead Revenue", fontsize=13, fontweight="bold", loc="left", pad=12)
    ax.set_xlabel("Total Units Sold (Popularity)")
    ax.set_ylabel("Average Unit Price ($)")
    ax.set_ylim(1.92, 5.35)
    ax.set_xlim(1650, 5180)
    ax.yaxis.set_major_formatter(mtick.StrMethodFormatter("${x:.2f}"))
    handles, labels = ax.get_legend_handles_labels()
    # Keep only category legend items (skip size legend clutter)
    cat_handles = [h for h, l in zip(handles, labels) if l in menu_cats]
    cat_labels = [l for l in labels if l in menu_cats]
    ax.legend(cat_handles, cat_labels, bbox_to_anchor=(1.02, 1), loc="upper left", frameon=False, title="Category")
    sns.despine(top=True, right=True)
    plt.tight_layout()
    plt.savefig(CHARTS_DIR / "05_menu_performance_matrix.png", dpi=200)
    plt.close()


def chart_store_decomposition_and_weekend(df: pd.DataFrame) -> None:
    stores = (
        df.groupby("store_location", as_index=False)
        .agg(rev=("revenue", "sum"), units=("transaction_qty", "sum"), tx=("transaction_id", "count"))
    )
    stores["units_per_line"] = stores["units"] / stores["tx"]
    stores["rev_per_unit"] = stores["rev"] / stores["units"]
    stores["avg_line"] = stores["rev"] / stores["tx"]

    wd = (
        df.groupby(["store_location", "is_weekend"], as_index=False)
        .agg(rev=("revenue", "sum"), days=("transaction_date", "nunique"))
    )
    wd["daily_rev"] = wd["rev"] / wd["days"]
    wd["Day Type"] = wd["is_weekend"].map({False: "Weekday (130d)", True: "Weekend (51d)"})

    fig, axes = plt.subplots(1, 2, figsize=(12.2, 5.0), dpi=200)

    # Left: Units/Line vs Revenue/Unit decomposition
    x = range(len(stores))
    w = 0.36
    b1 = axes[0].bar([i - w / 2 for i in x], stores["units_per_line"], width=w, color=ACCENT, label="Units / Line Item")
    ax0_r = axes[0].twinx()
    b2 = ax0_r.bar([i + w / 2 for i in x], stores["rev_per_unit"], width=w, color=TEAL, label="Avg Revenue / Unit ($)")

    axes[0].set_xticks(list(x))
    axes[0].set_xticklabels(stores["store_location"], fontsize=9.5)
    axes[0].set_ylim(0, 1.85)
    ax0_r.set_ylim(0, 4.1)
    axes[0].set_ylabel("Units per Line Item", color=ACCENT, fontweight="bold")
    ax0_r.set_ylabel("Avg Revenue per Unit ($)", color=TEAL, fontweight="bold")
    ax0_r.yaxis.set_major_formatter(mtick.StrMethodFormatter("${x:.2f}"))
    ax0_r.grid(False)
    for bar, val in zip(b1, stores["units_per_line"]):
        axes[0].text(bar.get_x() + bar.get_width() / 2, val + 0.04, f"{val:.2f}", ha="center", fontsize=8.8, fontweight="bold", color=ACCENT)
    for bar, val in zip(b2, stores["rev_per_unit"]):
        ax0_r.text(bar.get_x() + bar.get_width() / 2, val + 0.08, f"${val:.2f}", ha="center", fontsize=8.8, fontweight="bold", color=TEAL)
    axes[0].set_title("Avg Line Value = Units/Line x Price/Unit", fontsize=11.5, fontweight="bold", loc="left")
    sns.despine(ax=axes[0], top=True, right=False)
    sns.despine(ax=ax0_r, top=True, left=True)

    # Right: Weekday vs Weekend daily revenue by store
    order = ["Hell's Kitchen", "Astoria", "Lower Manhattan"]
    sns.barplot(data=wd, x="store_location", y="daily_rev", hue="Day Type", order=order, palette=[ACCENT, ACCENT_LIGHT], ax=axes[1])
    axes[1].set_title("Daily Revenue: Weekday vs. Weekend (~1% Diff)", fontsize=11.5, fontweight="bold", loc="left")
    axes[1].set_xlabel("")
    axes[1].set_ylabel("Daily Revenue ($ / Day)")
    axes[1].set_ylim(0, 1580)
    axes[1].yaxis.set_major_formatter(mtick.StrMethodFormatter("${x:,.0f}"))
    for container in axes[1].containers:
        axes[1].bar_label(container, fmt="$%.0f", padding=3, fontsize=8.5, fontweight="bold")
    axes[1].legend(frameon=False, loc="upper right")
    sns.despine(ax=axes[1], top=True, right=True)

    fig.suptitle("Store Root-Cause & Staffing Check: Lower Manhattan Holds 98.9% Demand on Weekends", fontsize=13, fontweight="bold", x=0.03, ha="left", y=0.98)
    plt.tight_layout(rect=[0, 0, 1, 0.93])
    plt.savefig(CHARTS_DIR / "06_store_decomposition_and_weekend.png", dpi=200)
    plt.close()


def main() -> None:
    setup_style()
    df = pd.read_csv(CLEAN_FILE)
    chart_monthly_trend(df)
    chart_store_comparison(df)
    chart_hourly_heatmap(df)
    chart_category_and_products(df)
    chart_menu_matrix(df)
    chart_store_decomposition_and_weekend(df)
    print("CHARTS_GENERATED_OK")


if __name__ == "__main__":
    main()
