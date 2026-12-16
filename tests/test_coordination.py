"""Coordination contracts on isolated, registered Git checkouts; no simulated Paseo service."""
import json
import shlex

from test_mw import Case, Goal, GATE_FULL


class Coordination(Case):
    def test_one_answer_per_required_region_on_the_assigned_revision(self):
        r = self.s.repo()
        head = self.s.git(r, 'rev-parse', 'HEAD')
        args = ['check-swarm', '--at', head, '--region', 'api', '--region', 'ui']
        def report(region):
            path = self.s.root / region
            path.write_text(f'HANDBACK inline completed\nRegion: {region}\nCommit: {head}\n'
                            'Method: git grep checkout\nEvidence: src/app.py:2\n')
            return path
        api, ui = report('api'), report('ui')
        self.ok(self.s.mw(*args, api, cwd=r), 1)
        self.ok(self.s.mw(*args, api, api, cwd=r), 1)
        self.ok(self.s.mw(*args, api, ui, cwd=r))
        original = ui.read_text()
        for old, new in ((head, '1' * 40), ('completed', 'partial'), ('Method:', 'Claim:')):
            ui.write_text(original.replace(old, new))
            self.ok(self.s.mw(*args, api, ui, cwd=r), 1)
        self.assertFalse(self.s.mwh.exists())

    def test_tick_replay_stall_progress_and_late_stop(self):
        g = Goal(self.s)
        g.path.write_text(g.path.read_text() + '\n## Ticks\nheartbeat id: hb-1\n')
        self.s.env.update(MW_ROLE='supervisor', PASEO_AGENT_ID='sup-1')
        args = ['tick', '--goal', 'G01']
        self.ok(self.s.mw(*args, '--heartbeat', 'other', cwd=g.repo), 3)
        args += ['--heartbeat', 'hb-1']
        self.ok(self.s.mw(*args, cwd=g.repo))
        self.ok(self.s.mw(*args, cwd=g.repo), 3)
        state = g.d / 'goals/G01.tick.json'
        def advance():
            row = json.loads(state.read_text())
            row['at'] -= 1800
            row['started'] -= 1800
            state.write_text(json.dumps(row))
        advance()
        self.ok(self.s.mw(*args, cwd=g.repo))
        self.s.commit(g.gwt, {'progress': 'next'})
        advance()
        self.ok(self.s.mw(*args, cwd=g.repo))
        self.assertEqual(json.loads(state.read_text())['idle'], 0)
        advance()
        self.ok(self.s.mw(*args, cwd=g.repo))
        advance()
        self.ok(self.s.mw(*args, cwd=g.repo), 3)
        self.assertEqual(json.loads(state.read_text())['idle'], 2)
        self.ok(self.s.mw('halt', '--goal', 'G01', cwd=g.repo))
        advance()
        stopped = state.read_bytes()
        self.ok(self.s.mw(*args, cwd=g.repo), 3)
        self.assertEqual(state.read_bytes(), stopped)

    def test_expired_or_transferred_tick_requires_reconciliation_not_a_new_budget(self):
        g = Goal(self.s)
        g.path.write_text(g.path.read_text() + '\n## Ticks\nheartbeat id: hb-1\n')
        self.s.env.update(MW_ROLE='supervisor', PASEO_AGENT_ID='sup-1')
        args = ['tick', '--goal', 'G01', '--heartbeat', 'hb-1']
        self.ok(self.s.mw(*args, cwd=g.repo))
        state = g.d / 'goals/G01.tick.json'
        recorded = json.loads(state.read_text())
        recorded['started'] -= 1800
        for changes in ({'started': recorded['at'] - 36001}, {'runs': 20}, {'actor': 'previous'}):
            state.write_text(json.dumps(dict(recorded, **changes, at=recorded['at'] - 1800)))
            before = state.read_bytes()
            self.ok(self.s.mw(*args, cwd=g.repo), 3)
            self.assertEqual(before, state.read_bytes())


class Director(Case):
    def setUp(self):
        super().setUp()
        self.d = self.s.mwh / 'director'
        self.goals = {}
        self.program = self.d / 'goals/M01.md'
        for letter, repo in [('a', 'api'), ('b', 'web')]:
            g = Goal(self.s, repo=repo, granted=[], owner="Add mul to calc.").ready()
            self.goals[letter] = g
            part = 'M01-' + letter
            g.path.write_text(g.path.read_text().replace('parent: none', 'parent: ' + part)
                              .replace('supervisor: sup-1', 'supervisor: sup-' + letter))
            folder = self.d / 'parts' / part
            tip = self.s.git(g.gwt, 'rev-parse', 'HEAD')
            base = self.s.git(g.repo, 'rev-parse', 'HEAD')
            header = f'---\nschema: 1\nid: {part}\nround: 1\nbase: {base}\n'
            self.s.write(folder, {
                'brief-r1.md': header + f'repo: {repo}\nhandback: {folder}/handback-r1.md\n---\n'
                '## From the Owner\n> Add mul to calc.\n## Granted\nnone\n## Done when\n'
                f'- A1 calc multiplies — `{GATE_FULL}` (serves D1; proof: goal)\n## MUST HOLD\n## Answers\n',
                'handback-r1.md': header + f'goal: {g.path}\nhead: {tip}\nstatus: completed\n---\n'
                '## Criteria\n- A1: met — goal\n## Verified\nD1\n## Untested\nnone\n## Failed\nnone\n## Unknown\nnone\n'})
        self.s.write(self.d, {'goals/M01.md': '''---
schema: 1
id: M01
repos: [api, web]
director: dir-1
status: running
---
## From the Owner
> Add mul to calc.
## Done when
- D1 Both apps multiply
## Granted
none
## Order
1. M01-a
2. M01-b
## Parts
| part | repo | supervisor | goal | round | serves | status |
| M01-a | api | sup-a | G01 | 1 | D1 | running |
| M01-b | web | sup-b | G01 | 1 | D1 | running |
'''})
        self.s.env.update(MW_ROLE='director', PASEO_AGENT_ID='dir-1')

    def part(self, letter, kind='handback'):
        return self.d / 'parts' / ('M01-' + letter) / (kind + '-r1.md')

    def accept(self, letter, code=0):
        return self.ok(self.s.mw('accept', self.part(letter), '--decision', 'ACCEPT', '--once', '--caught-by', 'none'), code)

    def test_part_draft_is_bound_to_the_child_and_never_overwrites_a_submitted_reply(self):
        hb, g = self.part('a'), self.goals['a']
        hb.unlink()
        new = ['new', 'handback', self.part('a', 'brief'), '--auto']
        self.s.env.update(MW_ROLE='supervisor', PASEO_AGENT_ID='sup-b')
        self.ok(self.s.mw(*new, cwd=g.repo), 3)
        self.assertFalse(hb.exists())
        self.s.env['PASEO_AGENT_ID'] = 'sup-a'
        self.ok(self.s.mw(*new, cwd=g.repo))
        self.ok(self.s.mw('check-handback', hb))
        original = hb.read_bytes()
        self.ok(self.s.mw(*new, cwd=g.repo), 2)
        self.assertEqual(hb.read_bytes(), original)

    def test_two_repos_ordered_delivery_and_revalidation(self):
        self.assertIn(str(self.goals['b'].repo), self.ok(self.s.mw('status', '--all')).stdout)
        self.ok(self.s.mw('check-brief', self.part('a', 'brief')))
        self.ok(self.s.mw('check-handback', self.part('a')))
        self.accept('a')
        self.accept('a')
        self.assertEqual(len((self.d / 'accepts.jsonl').read_text().splitlines()), 1)
        self.ok(self.s.mw('check-goal', 'M01'), 1)
        self.accept('b')
        self.ok(self.s.mw('check-goal', 'M01'))
        def land(letter, code):
            self.s.env.update(MW_ROLE='supervisor', PASEO_AGENT_ID='sup-' + letter)
            self.ok(self.s.mw('integrate', 'G01', cwd=self.goals[letter].repo), code)
        land('a', 3)
        for letter, g in self.goals.items():
            with self.part(letter, 'brief').open('a') as f:
                f.write('- LAND ' + self.s.git(g.gwt, 'rev-parse', 'HEAD') + '\n')
        land('b', 3)
        land('a', 0)
        land('b', 0)
        self.s.commit(self.goals['a'].gwt, {'other': 'changed after approval'})
        self.ok(self.s.mw('check-goal', 'M01'), 1)

    def test_wrong_actor_rewritten_requirement_wrong_goal_and_stop(self):
        self.s.env['PASEO_AGENT_ID'] = 'another'
        self.accept('a', 3)
        self.s.env['PASEO_AGENT_ID'] = 'dir-1'
        brief = self.part('a', 'brief')
        original = brief.read_text()
        for old, new in [('none', '- P5: push'), ('calc multiplies', 'unrelated'), ('proof: goal', 'proof: read')]:
            brief.write_text(original.replace(old, new))
            self.ok(self.s.mw('check-handback', self.part('a')), 1)
        brief.write_text(original)
        hb = self.part('a')
        hb.write_text(hb.read_text().replace(str(self.goals['a'].path), str(self.goals['b'].path)))
        self.ok(self.s.mw('check-handback', hb), 1)
        self.ok(self.s.mw('halt', '--goal', 'M01'))
        self.accept('b', 3)
        self.s.env.update(MW_ROLE='supervisor', PASEO_AGENT_ID='sup-b')
        g = self.goals['b']
        self.ok(self.s.mw('check-active', '--goal', 'G01', cwd=g.repo), 3)
        self.assertFalse(json.loads(self.ok(self.s.mw('status', '--control', cwd=g.repo)).stdout)['goals'][0]['active'])

    def test_no_approval_reuse_for_a_different_child(self):
        self.accept('a')
        self.accept('b')
        self.ok(self.s.mw('check-goal', 'M01'))
        g = self.goals['a']
        g.path.write_text(g.path.read_text().replace('sup-a', 'sup-b'))
        self.ok(self.s.mw('check-goal', 'M01'), 1)
        self.s.env.update(MW_ROLE='supervisor', PASEO_AGENT_ID='sup-b')
        self.ok(self.s.mw('check-active', '--goal', 'G01', cwd=g.repo), 3)

    def test_shared_artifact_requires_the_provider_head_in_the_consumer_receipt(self):
        api, web = self.goals.values()
        self.accept('a')
        head = self.s.git(api.gwt, 'rev-parse', 'HEAD')
        contract = (f'- artifact: api:calc.py@{head}\n- provider check: `{GATE_FULL}`\n'
                    f'- consumer check: `{GATE_FULL}`\n')
        self.program.write_text(self.program.read_text() + '## Shared contract\n' + contract)
        brief = self.part('b', 'brief')
        self.ok(self.s.mw('check-brief', brief), 1)
        brief.write_text(brief.read_text().replace('## Answers', contract + '## Answers'))
        self.ok(self.s.mw('check-brief', brief))
        self.ok(self.s.mw('check-handback', self.part('b')), 1)
        self.s.env.update(MW_ROLE='supervisor', PASEO_AGENT_ID='sup-b')
        self.ok(self.s.mw('verify', '--with', api.gwt, '--', *shlex.split(GATE_FULL), cwd=web.gwt))
        self.s.env.update(MW_ROLE='director', PASEO_AGENT_ID='dir-1')
        self.accept('b')
        self.ok(self.s.mw('check-goal', 'M01'))
        pinned = self.program.read_text()
        self.program.write_text(pinned.split('## Shared contract')[0])
        self.ok(self.s.mw('check-goal', 'M01'), 1)
        self.program.write_text(pinned.replace('api:calc.py', 'api:missing.py'))
        self.ok(self.s.mw('check-goal', 'M01'), 1)
