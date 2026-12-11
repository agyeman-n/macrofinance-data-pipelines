"""
Plots the outputs of the Financial Accounts and repo scripts.

Reads the CSV files written by financial_accounts/main.py (for L.210 and L.211),
repo_market/process_repo.py and repo_market/RRPON_quarterly_avg.py from one folder
and writes three figures into the same folder:
    fig_l210.png   holders of Treasury securities, percent of GDP
    fig_l211.png   holders of agency- and GSE-backed securities, percent of GDP
    fig_repo.png   tri-party repo collateral and the Fed's overnight reverse repo

Usage: python figures/make_figures.py <output_folder>
"""
import os
import sys
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

plt.rcParams.update({'font.family': ['Times New Roman', 'Liberation Serif', 'serif'], 'font.size': 10,
                     'axes.spines.top': False, 'axes.spines.right': False, 'axes.grid': True,
                     'grid.alpha': 0.25, 'legend.frameon': False})
COLORS = ['#1f3b73', '#c0392b', '#2e8b57', '#d68910', '#7d3c98', '#5d6d7e']


def qindex(labels):
    """Turns quarter labels such as '2025:Q1' into quarter-end timestamps."""
    return pd.PeriodIndex([s.replace(':', '') for s in labels], freq='Q').to_timestamp(how='end')


def holdings_figure(folder, table, holders, title, fname, start='2000'):
    """Plots the largest holding sectors of one Z.1 table as a share of GDP."""
    p = pd.read_csv(os.path.join(folder, f'{table}_holdings_pct_gdp.csv'), index_col=0) * 100
    p.index = qindex(p.index)
    p = p[p.index >= start]
    fig, ax = plt.subplots(figsize=(7.2, 4.0))
    for c, (col, lab) in zip(COLORS, holders.items()):
        ax.plot(p.index, p[f'{col}_pct_gdp'], color=c, lw=1.6, label=lab)
    # Everything not plotted separately, so the lines add up to total holdings
    other = p['Total Assets_pct_gdp'] - sum(p[f'{c}_pct_gdp'] for c in holders)
    ax.plot(p.index, other, color='#999999', lw=1.3, ls='--', label='All other holders')
    ax.axhline(0, color='black', lw=0.6)
    ax.set_ylabel('Percent of GDP')
    ax.set_title(title, fontsize=11, loc='left')
    ax.legend(ncol=3, fontsize=8.5, loc='upper center', bbox_to_anchor=(0.5, -0.09))
    fig.tight_layout()
    fig.savefig(os.path.join(folder, fname), dpi=220)
    plt.close(fig)


def repo_figure(folder, fname='fig_repo.png'):
    """Plots tri-party collateral (quarterly average and end of quarter) and ON RRP usage."""
    qa = pd.read_csv(os.path.join(folder, 'quarterly_average_collateral.csv'))
    eq = pd.read_csv(os.path.join(folder, 'end_of_quarter_collateral.csv'))
    rr = pd.read_csv(os.path.join(folder, 'rrpon_qaverage.csv'))
    for d, col in ((qa, 'quarter'), (eq, 'quarter'), (rr, 'QUARTER')):
        d.index = qindex(d[col])
    rr = rr[rr.index >= qa.index.min()]  # same start date as the tri-party series

    fig, (a1, a2) = plt.subplots(1, 2, figsize=(7.2, 3.0))
    a1.plot(qa.index, qa['average_collateral_value'] / 1000, color=COLORS[0], lw=1.6, label='Quarterly average')
    a1.plot(eq.index, eq['end_of_quarter_collateral_value'] / 1000, color=COLORS[1], lw=1.1, ls='--',
            label='End of quarter')
    a1.set_title('Tri-party repo collateral', fontsize=11, loc='left')
    a1.legend(fontsize=8.5, loc='upper left')
    a2.plot(rr.index, rr['AVERAGE_RRPONTTLD'] / 1000, color=COLORS[2], lw=1.6)
    a2.set_title('Fed overnight reverse repo, quarterly average', fontsize=11, loc='left')
    for a in (a1, a2):
        a.set_ylabel('Trillions of dollars')
        a.set_ylim(bottom=0)
    fig.tight_layout()
    fig.savefig(os.path.join(folder, fname), dpi=220)
    plt.close(fig)


def main(folder):
    holdings_figure(folder, 'l210',
                    {'Rest of the world': 'Rest of the world', 'Monetary authority': 'Federal Reserve',
                     'Money market funds': 'Money market funds',
                     'Households and nonprofit organizations': 'Households', 'Mutual funds': 'Mutual funds'},
                    'Holders of Treasury securities (Z.1 table L.210), 2000:Q1 to 2025:Q1', 'fig_l210.png')
    holdings_figure(folder, 'l211',
                    {'U.S.-chartered depository institutions': 'U.S. banks', 'Monetary authority': 'Federal Reserve',
                     'Rest of the world': 'Rest of the world',
                     'Households and nonprofit organizations': 'Households', 'Money market funds': 'Money market funds'},
                    'Holders of agency- and GSE-backed securities (Z.1 table L.211), 2000:Q1 to 2025:Q1',
                    'fig_l211.png')
    repo_figure(folder)
    print(f"Figures saved to: {folder}")


if __name__ == '__main__':
    if len(sys.argv) != 2:
        print("Usage: python figures/make_figures.py <output_folder>")
        sys.exit(1)
    main(sys.argv[1])
