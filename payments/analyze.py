"""Compare UPI with IMPS using quarterly NPCI figures, April 2022 through December 2025."""
from pathlib import Path
import pandas as pd

HERE = Path(__file__).resolve().parent

def analyze():
    data = pd.read_csv(HERE/'npci.csv', parse_dates=['quarter_start'])
    assert data.notna().all().all() and set(data.system) == {'UPI','IMPS'}
    assert not data.duplicated(['system', 'quarter_start']).any()
    assert (data[['volume_million', 'value_billion_inr']] > 0).all().all()
    data = data.sort_values(['system','quarter_start']).reset_index(drop=True)
    # A four-row lag means a full year only if quarters are contiguous.
    expected = pd.date_range('2022-04-01','2025-10-01',freq='QS')
    for key, rows in data.groupby('system'):
        assert list(rows.quarter_start) == list(expected), f'Check the quarters for {key}'
    # Cross-check 12 quarterly sums against the fiscal totals in NPCI source B.
    # Raw observations and annual totals are rounded independently.
    annual = {'UPI': [(83751.14,139206.78),(131164.69,199866.97),(185866.02,260569.55)],
              'IMPS': [(5653.72,55861.47),(5991.50,64744.77),(5624.97,71391.10)]}
    for key, totals in annual.items():
        subset = data.loc[data.system == key, ['volume_million','value_billion_inr']]
        for n, target in enumerate(totals):
            assert (subset.iloc[n*4:n*4+4].sum().sub(target).abs() <= 0.021).all()
    # One billion rupees divided by one million transactions is 1,000 rupees each.
    data['average_inr'] = data.value_billion_inr * 1000 / data.volume_million
    for name, col in [('volume','volume_million'), ('value','value_billion_inr'), ('average','average_inr')]:
        previous = data.groupby('system')[col].shift(4)
        data[name+'_yoy_pct'] = (data[col] / previous - 1) * 100
    data['period'] = data.quarter_start.dt.strftime('%b') + '–' + (
        data.quarter_start + pd.DateOffset(months=2)).dt.strftime('%b %Y')
    data['quarter_start'] = data.quarter_start.dt.strftime('%Y-%m-%d')
    data = data.round(4)
    data.to_csv(HERE/'trends.csv', index=False)
    print(data.groupby('system').tail(1).to_string(index=False))
    return data

if __name__ == '__main__':
    analyze()
