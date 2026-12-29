"""Build a local, review-only regression queue from confirmed historical defects."""
import argparse
from pathlib import Path

import qai


def recommend(run):
    run = Path(run).resolve()
    current = qai.load(run / 'report.json')
    project = current['project'].get('repository')
    if not project or run.parent.name != 'runs' or current.get('demo'):
        raise ValueError('Use a non-demo QAI project run with repository identity')
    tests = current['tests']
    queue = {}
    skipped = []
    for folder in sorted(run.parent.iterdir()):
        path = folder / 'report.json'
        if folder == run or folder.is_symlink() or path.is_symlink() or not path.is_file():
            continue
        try:
            prior = qai.load(path)
            if (prior.get('demo') or prior['project']['repository'] != project
                    or prior['createdAt'] >= current['createdAt']):
                continue
            if qai.validate(prior, folder):
                skipped.append(folder.name)
                continue
            historical = {t['id']: t for t in prior['tests']}
            evidence = {e['id'] for e in prior['evidence']}
            for issue in prior['issues']:
                if issue.get('classification') != 'Defect' or not issue.get('evidenceIds'):
                    continue
                if not set(issue['evidenceIds']) <= evidence:
                    continue
                for tid in issue.get('testIds', []):
                    original = historical.get(tid, {})
                    if not any(a.get('status') == 'Fail' and a.get('evidenceIds')
                               and set(a['evidenceIds']) <= evidence
                               for a in original.get('attempts', [])):
                        continue
                    reqs = set(original.get('requirementIds', []))
                    key = (issue['id'], tid, tuple(sorted(reqs)))
                    item = queue.setdefault(key, {
                        'bugId': issue['id'], 'originalTestId': tid,
                        'requirementIds': sorted(reqs), 'runs': [],
                        'reviewTestIds': sorted({t['id'] for t in tests if
                            t['id'] == tid or reqs.intersection(t.get('requirementIds', []))}),
                        'status': 'Needs review',
                    })
                    item['runs'].append(folder.name)
        except (OSError, ValueError, KeyError, TypeError, AttributeError):
            skipped.append(folder.name)
    suggestions = sorted(queue.values(), key=lambda x: (-len(x['runs']), x['bugId'], x['originalTestId']))
    return {'suggestions': suggestions, 'skippedRuns': skipped,
            'unmappedRequirements': sorted({rid for t in tests for rid in t.get('unmappedRequirementIds', [])}),
            'uncoveredRequirements': sorted(r['id'] for r in current['requirements']
                if r.get('authority') == 'Approved requirement'
                and not any(r['id'] in t.get('requirementIds', []) for t in tests))}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('run', type=Path)
    run = parser.parse_args().run
    output = run / 'regression-review.json'
    qai.save(output, recommend(run))
    print(output)
