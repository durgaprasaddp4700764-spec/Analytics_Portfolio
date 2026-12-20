"""Rebuild the fictional leave data. No personal records are used."""
import csv
from datetime import datetime, timedelta
from pathlib import Path
from random import Random

HERE = Path(__file__).resolve().parent
rng = Random(2025)
start, cutoff = datetime(2025, 1, 1), datetime(2026, 1, 1)
# Relative workloads and delay parameters are assumptions for the exercise.
teams = {'Engineering': (30, 22), 'Sales': (24, 27), 'Operations': (19, 40),
         'Customer Support': (17, 29), 'Finance': (10, 25)}
types = ['Annual', 'Sick', 'Personal', 'Other']
roster = [(f'E{i:04}', rng.choices(list(teams), weights=[v[0] for v in teams.values()])[0])
          for i in range(1, 801)]
records = []
for i in range(1, 5001):
    emp, team = rng.choice(roster)
    kind = rng.choices(types, weights=[49, 24, 21, 6])[0]
    submitted = start + timedelta(minutes=rng.randrange(365*24*60))
    wait = rng.gammavariate(2.1, teams[team][1] / 2.1)
    if kind == 'Sick':
        wait *= 0.65
    if submitted.weekday() in (4, 5):
        wait += rng.uniform(12, 36)
    if rng.random() < 0.12:
        wait += rng.uniform(24, 96)
    # Some late December requests are still open at the cutoff.
    if submitted.month == 12 and submitted.day >= 24 and rng.random() < 0.24:
        wait += 240
    decided = submitted + timedelta(minutes=max(1, round(wait * 60)))
    status = 'Pending' if decided >= cutoff else rng.choices(['Approved', 'Rejected'], [87, 13])[0]
    records.append([f'L{i:05}', emp, kind, submitted.isoformat(' '),
                    decided.isoformat(' ') if status != 'Pending' else '', status])
# Simulate a file import with overlapping rows.
records.extend(rng.sample(records, 75))
rng.shuffle(records)
for path, header, rows in [
    ('employees.csv', ['employee_id', 'department'], roster),
    ('requests.csv', ['request_id','employee_id','leave_type','submitted_at','decided_at','status'],records)]:
    with (HERE / path).open('w', encoding='utf-8', newline='') as out:
        writer = csv.writer(out)
        writer.writerow(header)
        writer.writerows(rows)
