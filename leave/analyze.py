"""Check inputs, run the analytical SQL, then export the team metrics and work queue."""
from pathlib import Path
import sqlite3
import pandas as pd

HERE = Path(__file__).resolve().parent

def analyze():
    raw = pd.read_csv(HERE/'requests.csv')
    staff = pd.read_csv(HERE/'employees.csv')
    dedup = raw.drop_duplicates()
    assert dedup.request_id.is_unique, 'Same request ID has conflicting details'
    assert staff.employee_id.is_unique and staff.notna().all().all()
    assert raw.employee_id.isin(staff.employee_id).all(), 'Missing employee'
    assert raw[['request_id','employee_id','leave_type','submitted_at','status']].notna().all().all()
    assert raw.status.isin(['Pending', 'Approved', 'Rejected']).all()
    assert (raw.status.eq('Pending') == raw.decided_at.isna()).all()
    submitted = pd.to_datetime(raw.submitted_at)
    decided = pd.to_datetime(raw.decided_at)
    assert submitted.ge('2025-01-01').all() and submitted.lt('2026-01-01').all()
    assert (decided.isna() | ((decided >= submitted) & (decided < '2026-01-01'))).all()
    db = sqlite3.connect(':memory:')
    try:
        staff.to_sql('employees', db, index=False)
        raw.to_sql('requests', db, index=False)
        db.executescript((HERE/'review.sql').read_text(encoding='utf-8'))
        teams = pd.read_sql_query('SELECT * FROM team_performance ORDER BY target_hours, delay_rank', db)
        queue = pd.read_sql_query('SELECT * FROM overdue_48h', db)
    finally:
        db.close()
    # Verify the database output independently against elapsed time calculated in pandas.
    end = pd.to_datetime(dedup.decided_at)
    elapsed = (end.fillna(pd.Timestamp('2026-01-01')) - pd.to_datetime(dedup.submitted_at))
    for hours, group in teams.groupby('target_hours'):
        breach = elapsed > pd.Timedelta(hours=int(hours))
        assert group.requests.sum() == len(dedup)
        assert group.decided.sum() == end.notna().sum()
        assert group.late.sum() == (breach & end.notna()).sum()
        assert group.overdue_open.sum() == (breach & end.isna()).sum()
    assert len(queue) == teams.loc[teams.target_hours == 48, 'overdue_open'].sum()
    teams.to_csv(HERE/'performance.csv', index=False)
    queue.to_csv(HERE/'open_over_48h.csv', index=False)
    print(f'Leave: {len(raw)} input rows, {len(raw)-len(dedup)} repeats, {len(dedup)} unique.')
    print(teams[teams.target_hours.eq(48)].to_string(index=False))
    return teams

if __name__ == '__main__':
    analyze()
