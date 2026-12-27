"""Matplotlib only draws; fuzzy calculations remain in fuzzy_system.py."""
from pathlib import Path
import matplotlib.pyplot as plt
from fuzzy_system import fuzzify_income, credit_membership

CATEGORIES = ['Very_low', 'Low', 'Medium', 'High', 'Very_high']
COLORS = ['tab:blue', 'tab:orange', 'tab:green', 'tab:red', 'tab:purple']


def plot_income(income, output_dir):
    values = list(range(0, 100001, 100))
    memberships = [fuzzify_income(x) for x in values]
    selected = fuzzify_income(income)
    fig, ax = plt.subplots(figsize=(10, 5))
    for category in ['Low', 'Medium', 'High', 'Very_high']:
        line, = ax.plot(values, [m[category] for m in memberships], label=category)
        if selected[category] > 0:
            ax.scatter(income, selected[category], color=line.get_color(), zorder=5)
            offset = 12 if category == 'Low' else -20
            ax.annotate(f'{category}: {selected[category]:.3f}',
                        (income, selected[category]), xytext=(10, offset),
                        textcoords='offset points', color=line.get_color())
    ax.axvline(income, color='black', linestyle='--', label=f'Income: ${income:,.0f}')
    ax.set(title='Income membership functions', xlabel='Income ($)',
           ylabel='Membership degree', xlim=(0, 100000), ylim=(-.03, 1.1))
    ax.grid(alpha=.3)
    ax.legend()
    fig.tight_layout()
    fig.savefig(Path(output_dir) / 'income_memberships.png', dpi=180)
    return fig


def plot_credit(credit_amount, strengths, output_dir):
    amounts = list(range(0, 500001, 250))
    combined = [0.0] * len(amounts)
    fig, axes = plt.subplots(1, 3, figsize=(17, 5), sharey=True)
    for category, color in zip(CATEGORIES, COLORS):
        original = [credit_membership(x, category) for x in amounts]
        clipped = [min(strengths[category], degree) for degree in original]
        axes[0].plot(amounts, original, color=color, label=category)
        if strengths[category] > 0:
            axes[1].plot(amounts, clipped, color=color,
                         label=f'{category}: {strengths[category]:.3f}')
            axes[1].fill_between(amounts, clipped, color=color, alpha=.15)
        combined = [max(a, b) for a, b in zip(combined, clipped)]
    axes[2].plot(amounts, combined, color='black')
    axes[2].fill_between(amounts, combined, color='steelblue', alpha=.4,
                         label='Aggregated output')
    axes[2].axvline(credit_amount, color='crimson', linestyle='--',
                    label=f'Centroid: ${credit_amount:,.2f}')
    for ax, title in zip(axes, ['1. Original sets', '2. Clipped sets', '3. Aggregation and centroid']):
        ax.set(title=title, xlabel='Credit amount ($)', xlim=(0, 500000), ylim=(0, 1.05))
        ax.ticklabel_format(axis='x', style='plain', useOffset=False)
        ax.tick_params(axis='x', labelrotation=45)
        ax.grid(alpha=.3)
        ax.legend(fontsize=8)
    axes[0].set_ylabel('Membership degree')
    fig.tight_layout()
    fig.savefig(Path(output_dir) / 'credit_inference.png', dpi=180)
    return fig
