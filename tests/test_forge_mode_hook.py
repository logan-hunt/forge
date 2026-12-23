import contextlib
import importlib.util
import io
import json
import os
from pathlib import Path
import shlex
import subprocess
import sys
import tempfile
import unittest

REPOSITORY = Path(__file__).resolve().parents[1]
HOOK = REPOSITORY / 'hooks/forge-mode.py'

import sys
sys.path.insert(0, str(REPOSITORY / 'scripts'))

spec = importlib.util.spec_from_file_location('install_forge_hooks', REPOSITORY / 'scripts/install-forge-hooks.py')
installer = importlib.util.module_from_spec(spec)
spec.loader.exec_module(installer)


class TemporaryHome(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.home = Path(self.temp.name)


class ModeHookTests(TemporaryHome):
    def hook_output(self, event, session='session-1', **fields):
        payload = {'hook_event_name': event, 'session_id': session, **fields}
        result = subprocess.run([sys.executable, str(HOOK)], input=json.dumps(payload), capture_output=True,
                                text=True, env={**os.environ, 'HOME': str(self.home)}, check=True)
        if not result.stdout:
            return None
        output = json.loads(result.stdout)['hookSpecificOutput']
        self.assertEqual(output['hookEventName'], event)
        return output

    def run_hook(self, event, session='session-1', **fields):
        output = self.hook_output(event, session, **fields)
        return output and output['additionalContext']

    def first_edit(self, *transcript, session='session-1'):
        path = self.home / f'{session}.jsonl'
        path.write_text(''.join(json.dumps(entry) + '\n' for entry in transcript))
        return self.hook_output('PreToolUse', session, tool_name='Edit', transcript_path=str(path))

    def write_config(self, text):
        config = self.home / '.config/forge/config.json'
        config.parent.mkdir(parents=True, exist_ok=True)
        config.write_text(text)

    def test_new_session_reports_standard_by_default(self):
        context = self.run_hook('SessionStart', source='startup')
        self.assertTrue(context.startswith('Forge mode: Standard (configured default; no mode selected in this session).'))

    def test_new_session_uses_configured_default(self):
        self.write_config('{"defaultMode": "lite"}')
        self.assertTrue(self.run_hook('SessionStart', source='startup').startswith('Forge mode: Lite (configured default'))

    def test_session_start_resolves_configured_roles_before_ponytail(self):
        project = self.home / 'project with spaces'
        nested = project / 'src'
        (project / '.git').mkdir(parents=True)
        nested.mkdir()
        target = {'providerInstanceId': 'codex', 'model': 'test-model'}
        self.write_config(json.dumps({'roles': {'research': target}}))

        for source in ('startup', 'resume', 'compact'):
            with self.subTest(source=source):
                context = self.run_hook('SessionStart', source=source, cwd=str(nested))
                heading, ponytail = context.split('\n\n', 1)
                self.assertIn("Before delegating, run `", heading)
                self.assertIn("use the role's provider, model and options.", heading)
                command = heading.split('`')[1]
                self.assertEqual(shlex.split(command), ['python3', str(REPOSITORY / 'scripts/forge_config.py'),
                                                       '--project', str(project.resolve())])
                self.assertTrue(ponytail.startswith('Ponytail level:'))

        project_config = installer.config_path('project', self.home, project.resolve())
        project_config.parent.mkdir(parents=True)
        project_config.write_text(json.dumps({'roles': {'research': None}}))
        self.assertNotIn('Before delegating', self.run_hook('SessionStart', cwd=str(nested)))

    def test_invalid_config_falls_back_to_standard(self):
        for text in ('{"defaultMode": "turbo"}', 'not json', '[]'):
            with self.subTest(text=text):
                self.write_config(text)
                context = self.run_hook('SessionStart', source='startup')
                self.assertTrue(context.startswith('Forge mode: Standard'))
                self.assertIn('Forge could not load saved settings', context)

    def test_selector_prompt_switches_mode_for_the_session(self):
        for prompt, mode in (('/forge lite fix the bug', 'Lite'), ('/forge-max', 'Max'),
                             ('$forge-lite plan it', 'Lite'), ('  /Forge Standard', 'Standard')):
            with self.subTest(prompt=prompt):
                context = self.run_hook('UserPromptSubmit', prompt=prompt)
                self.assertTrue(context.startswith(f'Forge mode: {mode} (selected by this prompt'))
                self.assertIn(f'Forge mode: {mode} (selected earlier', self.run_hook('SessionStart', source='compact'))

    def test_other_prompts_add_nothing_and_keep_the_mode(self):
        self.run_hook('UserPromptSubmit', prompt='/forge max')
        for prompt in ('fix the bug', 'use /forge lite later', '/forge-help', '/forge litefoo', '/forge'):
            with self.subTest(prompt=prompt):
                self.assertIsNone(self.run_hook('UserPromptSubmit', prompt=prompt))
        self.assertIn('Forge mode: Max (selected earlier', self.run_hook('SessionStart', source='resume'))

    def test_sessions_keep_separate_modes(self):
        self.run_hook('UserPromptSubmit', session='first', prompt='/forge lite')
        self.assertIn('Forge mode: Standard (configured default', self.run_hook('SessionStart', session='second', source='startup'))

    def test_subagent_inherits_the_parent_session_mode(self):
        self.assertIn('Forge mode: Standard (configured default; the parent session has not selected',
                      self.run_hook('SubagentStart', agent_type='Explore'))
        self.run_hook('UserPromptSubmit', prompt='/forge-max')
        self.assertIn('Forge mode: Max (selected in the parent session)', self.run_hook('SubagentStart', agent_type='Explore'))

    def test_unsafe_session_id_is_not_used_as_a_path(self):
        self.run_hook('UserPromptSubmit', session='../escape', prompt='/forge lite')
        self.assertFalse((self.home / '.local/state/forge/escape').exists())
        self.assertIn('Forge mode: Standard', self.run_hook('SessionStart', session='../escape', source='resume'))

    def test_forked_session_start_is_reported(self):
        self.assertIn('Forge mode: Standard', self.run_hook('SessionStart', session='forked', source='fork'))

    @staticmethod
    def claude_call(name, **tool_input):
        return {'type': 'assistant', 'message': {'content': [{'type': 'tool_use', 'name': name, 'input': tool_input}]}}

    @staticmethod
    def codex_call(command):
        return {'type': 'response_item', 'payload': {'type': 'custom_tool_call', 'name': 'exec', 'input': command}}

    def test_first_edit_is_refused_once_when_forge_was_only_named(self):
        forge = str(HOOK.parents[1] / 'skills/forge/SKILL.md')
        named_only = [
            {'type': 'user', 'message': {'content': f'Use `{forge}` for coding.'}},
            {'type': 'response_item', 'payload': {'type': 'message', 'content': forge}},
            self.claude_call('Bash', command=f'realpath {forge}; wc -l {forge}'),
            self.claude_call('Agent', prompt=f'Forge workflow at {forge}. Review the diff.'),
            self.codex_call(f'text(await tools.exec_command({{cmd:"realpath {forge}"}}))'),
        ]

        refusal = self.first_edit(*named_only)
        self.assertEqual(refusal['permissionDecision'], 'deny')
        self.assertIn('forge/skills/forge/SKILL.md', refusal['permissionDecisionReason'])
        self.assertIsNone(self.first_edit(*named_only))

    def test_parallel_first_edits_are_refused_only_once(self):
        transcript = self.home / 'parallel.jsonl'
        transcript.write_text('')
        payload = json.dumps({'hook_event_name': 'PreToolUse', 'session_id': 'parallel', 'transcript_path': str(transcript)})

        hooks = [subprocess.Popen([sys.executable, str(HOOK)], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True,
                                  env={**os.environ, 'HOME': str(self.home)}) for _ in range(12)]
        outputs = [hook.communicate(payload)[0] for hook in hooks]
        self.assertEqual(sum('deny' in output for output in outputs), 1)

    def test_first_edit_passes_when_forge_was_opened(self):
        opened = {
            'claude-read': self.claude_call('Read', file_path='/workspace/plugins/forge/skills/forge/SKILL.md'),
            'claude-skill': self.claude_call('Skill', skill='forge'),
            'claude-shell': self.claude_call('Bash', command="sed -n '1,120p' ~/.claude/skills/forge/SKILL.md"),
            'codex-shell': self.codex_call('text(await tools.exec_command({cmd:"cat /example/forge/skills/forge/SKILL.md"}))'),
        }
        for session, entry in opened.items():
            with self.subTest(session=session):
                self.assertIsNone(self.first_edit(entry, session=session))

    def test_first_edit_passes_after_a_typed_forge_command_or_without_a_transcript(self):
        for index, prompt in enumerate(('/forge', '/forge-plan', '/forge:forge-plan', '$forge-plan')):
            session = f'typed-{index}'
            with self.subTest(prompt=prompt):
                self.assertIsNone(self.run_hook('UserPromptSubmit', session=session, prompt=prompt))
                self.assertIsNone(self.first_edit(session=session))
        self.assertIsNone(self.hook_output('PreToolUse', 'no-transcript', tool_name='Edit', transcript_path=None))

    def edit_with(self, *transcript, session='session-1', tool_name='Edit', tool_input=None):
        path = self.home / f'{session}.jsonl'
        path.write_text(''.join(json.dumps(entry) + '\n' for entry in transcript))
        fields = {'tool_name': tool_name, 'transcript_path': str(path)}
        if tool_input is not None:
            fields['tool_input'] = tool_input
        return self.hook_output('PreToolUse', session, **fields)

    def test_first_test_edit_is_refused_once_across_test_path_shapes(self):
        opened_forge = self.claude_call('Read', file_path='/workspace/plugins/forge/skills/forge/SKILL.md')
        cases = (
            ('ts-unit', 'Edit', {'file_path': 'apps/web/src/foo.unit.test.ts'}),
            ('spec', 'Write', {'file_path': 'src/bar.spec.tsx'}),
            ('e2e-spec', 'Edit', {'file_path': 'test/app.e2e-spec.ts'}),
            ('cypress', 'Edit', {'file_path': 'e2e/login.cy.ts'}),
            ('go', 'Edit', {'file_path': 'pkg/billing_test.go'}),
            ('py', 'Edit', {'file_path': 'tests/test_billing.py'}),
            ('rb-spec', 'Edit', {'file_path': 'spec/models/user_spec.rb'}),
            ('java', 'Edit', {'file_path': 'src/test/java/FooTest.java'}),
            ('swift', 'Edit', {'file_path': 'Tests/FooTests.swift'}),
            ('jest-dir', 'Write', {'file_path': 'src/__tests__/helper.ts'}),
            ('codex-patch', 'apply_patch', {'command': '*** Begin Patch\n*** Update File: src/foo.test.ts\n@@\n*** End Patch'}),
        )
        for session, tool_name, tool_input in cases:
            with self.subTest(session=session):
                refusal = self.edit_with(opened_forge, session=session, tool_name=tool_name, tool_input=tool_input)
                self.assertEqual(refusal['permissionDecision'], 'deny')
                self.assertIn('test-behavior-not-implementation.md', refusal['permissionDecisionReason'])
                self.assertIsNone(self.edit_with(opened_forge, session=session, tool_name=tool_name, tool_input=tool_input))

    def test_non_test_edits_and_test_deletions_do_not_trigger_test_gate(self):
        opened_forge = self.claude_call('Read', file_path='/workspace/plugins/forge/skills/forge/SKILL.md')
        cases = (
            ('prod', 'Edit', {'file_path': 'src/checkout.ts'}),
            ('ab-test', 'Edit', {'file_path': 'src/experiments/ab_test.ts'}),
            ('doc', 'Edit', {'file_path': 'docs/test_plan.md'}),
            ('openapi', 'Edit', {'file_path': 'api/openapi.spec.yaml'}),
            ('shell', 'Edit', {'file_path': 'scripts/load_test.sh'}),
            ('fixture', 'Write', {'file_path': 'src/__tests__/fixtures/data.json'}),
            ('snapshot', 'Write', {'file_path': 'src/__tests__/__snapshots__/a.test.ts.snap'}),
            ('delete-test', 'apply_patch', {'command': '*** Begin Patch\n*** Delete File: src/old.test.ts\n*** End Patch'}),
        )
        for session, tool_name, tool_input in cases:
            with self.subTest(session=session):
                self.assertIsNone(self.edit_with(opened_forge, session=session, tool_name=tool_name, tool_input=tool_input))

    def test_first_edit_on_a_test_file_with_nothing_read_combines_both_reminders_once(self):
        refusal = self.edit_with(session='both-unread', tool_input={'file_path': 'src/a.test.ts'})
        self.assertEqual(refusal['permissionDecision'], 'deny')
        self.assertIn('skills/forge/SKILL.md', refusal['permissionDecisionReason'])
        self.assertIn('test-behavior-not-implementation.md', refusal['permissionDecisionReason'])
        self.assertIsNone(self.edit_with(session='both-unread', tool_input={'file_path': 'src/a.test.ts'}))

    def test_first_test_edit_passes_when_test_principle_was_opened(self):
        opened_forge = self.claude_call('Skill', skill='forge')
        principle = '/workspace/plugins/forge/skills/forge/references/principles/test-behavior-not-implementation.md'
        opened = {
            'claude-read': self.claude_call('Read', file_path=principle),
            'claude-shell': self.claude_call('Bash', command=f'cat {principle}'),
            'codex-shell': self.codex_call(f'text(await tools.exec_command({{cmd:"sed -n 1,40p {principle}"}}))'),
        }
        for session, entry in opened.items():
            with self.subTest(session=session):
                self.assertIsNone(self.edit_with(opened_forge, entry, session=session,
                                                 tool_input={'file_path': 'src/a.unit.test.ts'}))

    def test_parallel_first_test_edits_are_refused_only_once(self):
        transcript = self.home / 'parallel-tests.jsonl'
        transcript.write_text(json.dumps(self.claude_call('Skill', skill='forge')) + '\n')
        payload = json.dumps({
            'hook_event_name': 'PreToolUse',
            'session_id': 'parallel-tests',
            'tool_name': 'Write',
            'tool_input': {'file_path': 'src/a.unit.test.ts'},
            'transcript_path': str(transcript),
        })

        hooks = [subprocess.Popen([sys.executable, str(HOOK)], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True,
                                  env={**os.environ, 'HOME': str(self.home)}) for _ in range(12)]
        outputs = [hook.communicate(payload)[0] for hook in hooks]
        self.assertEqual(sum('test-behavior-not-implementation.md' in output for output in outputs), 1)

    def test_unknown_event_and_bad_payload_are_silent(self):
        self.assertIsNone(self.run_hook('Stop'))
        result = subprocess.run([sys.executable, str(HOOK)], input='not json', capture_output=True, text=True,
                                env={**os.environ, 'HOME': str(self.home)})
        self.assertEqual((result.returncode, result.stdout), (0, ''))


class InstallerTests(TemporaryHome):
    PYTHON = '/usr/bin/python3'
    FORGE_SCRIPT = installer.HOOK_SCRIPT

    def setUp(self):
        super().setUp()
        self.claude = self.home / '.claude/settings.json'
        self.codex = self.home / '.codex/hooks.json'
        self.cursor = self.home / '.cursor/hooks.json'
        self.antigravity = self.home / '.gemini/config/hooks.json'
        self.config = self.home / '.config/forge/config.json'
        self.claude.parent.mkdir()
        self.unrelated = {'type': 'command', 'command': 'echo keep'}
        self.claude.write_text(json.dumps({
            'permissions': {'allow': ['Bash(ls)']},
            'hooks': {'SessionStart': [{'hooks': [self.unrelated]}]},
        }))

    def run_installer(self, **options):
        with contextlib.redirect_stdout(io.StringIO()):
            return installer.run(REPOSITORY, self.home, self.PYTHON, **options)

    def commands(self, path, event, script):
        groups = json.loads(path.read_text())['hooks'].get(event, [])
        return [handler['command'] for group in groups for handler in group['hooks'] if script in handler['command']]

    def forge_commands(self, path, event):
        return self.commands(path, event, self.FORGE_SCRIPT)

    def test_preview_changes_nothing(self):
        before = self.claude.read_text()
        self.assertEqual(len(self.run_installer()), 4)
        self.assertEqual(self.claude.read_text(), before)
        self.assertFalse(self.codex.exists())
        self.assertFalse(self.cursor.exists())
        self.assertFalse(self.antigravity.exists())

    def test_apply_adds_hooks_and_keeps_unrelated_settings(self):
        self.run_installer(apply=True, default_mode='standard')

        settings = json.loads(self.claude.read_text())
        self.assertEqual(settings['permissions'], {'allow': ['Bash(ls)']})
        self.assertEqual(settings['hooks']['SessionStart'][0]['hooks'], [self.unrelated])
        for path in (self.claude, self.codex):
            for event in installer.EVENTS:
                self.assertEqual(self.forge_commands(path, event), [f'{self.PYTHON} {REPOSITORY / self.FORGE_SCRIPT}'])
        self.assertEqual(json.loads(self.config.read_text()), {'defaultMode': 'standard'})

        backups = list((self.home / '.config/forge/backups').iterdir())
        self.assertEqual(len(backups), 1)
        self.assertEqual(len(json.loads((backups[0] / 'files.json').read_text())), 5)

    def test_first_edit_check_is_installed_for_edit_tools_on_both_hosts(self):
        self.run_installer(apply=True)
        for path in (self.claude, self.codex):
            groups = json.loads(path.read_text())['hooks']['PreToolUse']
            self.assertEqual([group['matcher'] for group in groups], [installer.EDIT_TOOLS])
            self.assertEqual(self.forge_commands(path, 'PreToolUse'), [f'{self.PYTHON} {REPOSITORY / self.FORGE_SCRIPT}'])

    def test_apply_twice_is_unchanged(self):
        self.run_installer(apply=True)
        self.assertEqual(self.run_installer(apply=True), [])

    def test_reinstall_replaces_an_old_forge_entry_in_place(self):
        self.run_installer(apply=True)
        self.PYTHON = '/opt/homebrew/bin/python3'
        self.run_installer(apply=True)
        self.assertEqual(self.forge_commands(self.claude, 'SessionStart'), [f'{self.PYTHON} {REPOSITORY / self.FORGE_SCRIPT}'])
        self.assertEqual(json.loads(self.claude.read_text())['hooks']['SessionStart'][0]['hooks'], [self.unrelated])

    def test_remove_takes_out_only_forge_hooks(self):
        self.run_installer(apply=True)
        self.run_installer(apply=True, install=False)
        settings = json.loads(self.claude.read_text())
        self.assertEqual(settings['hooks'], {'SessionStart': [{'hooks': [self.unrelated]}]})
        self.assertEqual(json.loads(self.codex.read_text()), {'hooks': {}})

    def test_forge_handler_sharing_a_group_is_moved_out_and_removed_without_losing_others(self):
        shared = {'matcher': 'startup', 'hooks': [self.unrelated, {'type': 'command', 'command': f'python3 {REPOSITORY / self.FORGE_SCRIPT}'}]}
        self.claude.write_text(json.dumps({'hooks': {'SessionStart': [shared]}}))

        self.run_installer(apply=True)
        groups = json.loads(self.claude.read_text())['hooks']['SessionStart']
        self.assertEqual(groups[0], {'matcher': 'startup', 'hooks': [self.unrelated]})
        self.assertEqual(self.forge_commands(self.claude, 'SessionStart'), [f'{self.PYTHON} {REPOSITORY / self.FORGE_SCRIPT}'])
        self.assertEqual(self.run_installer(apply=True), [])

        self.run_installer(apply=True, install=False)
        self.assertEqual(json.loads(self.claude.read_text())['hooks'], {'SessionStart': [{'matcher': 'startup', 'hooks': [self.unrelated]}]})

    def test_one_hook_carries_both_defaults(self):
        self.run_installer(apply=True, default_mode='max', ponytail='lite')
        self.assertEqual(json.loads(self.config.read_text()), {'defaultMode': 'max', 'ponytail': 'lite'})
        for path in (self.claude, self.codex):
            for event in installer.EVENTS:
                self.assertEqual(len(self.forge_commands(path, event)), 1)
        self.assertNotIn('node', self.codex.read_text())

    def test_hooks_from_another_checkout_are_left_alone(self):
        other = {'type': 'command', 'command': f'python3 /opt/vendor/{self.FORGE_SCRIPT}'}
        self.claude.write_text(json.dumps({'hooks': {'SessionStart': [{'hooks': [other]}]}}))

        self.run_installer(apply=True)
        self.run_installer(apply=True, install=False)
        self.assertEqual(json.loads(self.claude.read_text())['hooks']['SessionStart'], [{'hooks': [other]}])

    def test_defaults_must_be_valid(self):
        for options in ({'default_mode': 'full'}, {'ponytail': 'standard'}):
            with self.subTest(options=options), self.assertRaises(ValueError):
                self.run_installer(apply=True, **options)
        self.assertFalse(self.codex.exists())

    def test_malformed_hooks_are_refused_without_writing(self):
        self.claude.write_text(json.dumps({'hooks': {'SessionStart': {}}}))
        with self.assertRaises(ValueError):
            self.run_installer(apply=True)
        self.assertFalse(self.codex.exists())

    def test_cursor_install_reinstall_and_removal_preserve_other_hooks(self):
        script = str(REPOSITORY / self.FORGE_SCRIPT)
        others = [
            {'command': 'echo keep', 'matcher': 'Task'},
            {'command': 'python3 /opt/vendor/hooks/forge-mode.py cursor'},
            {'command': shlex.join(['python3', script, 'cursor', '&&', 'echo', 'keep'])},
            {'command': shlex.join(['echo', script, 'cursor'])},
        ]
        before = {'version': 1, 'hooks': {'preToolUse': others, 'stop': [self.unrelated]}, 'custom': 'keep'}
        self.cursor.parent.mkdir()
        original = json.dumps(before)
        self.cursor.write_text(original)
        self.run_installer(apply=True, hosts=['Cursor'])

        installed = json.loads(self.cursor.read_text())
        self.assertEqual(installed['custom'], 'keep')
        self.assertEqual(installed['hooks']['stop'], [self.unrelated])
        self.assertEqual(installed['hooks']['preToolUse'][:-1], others)
        self.assertEqual(installed['hooks']['preToolUse'][-1]['matcher'], '^(Write|Task|Subagent)$')
        self.assertEqual(installed['hooks']['postToolUse'][0]['matcher'], '^(Read|Shell)$')
        self.assertEqual(shlex.split(installed['hooks']['sessionStart'][0]['command']), [self.PYTHON, script, 'cursor'])
        backup = next((self.home / '.config/forge/backups').iterdir())
        self.assertEqual((backup / '0').read_text(), original)
        self.assertFalse(self.codex.exists())

        self.assertEqual(self.run_installer(apply=True, hosts=['Cursor']), [])
        self.run_installer(apply=True, install=False, hosts=['Cursor'])
        self.assertEqual(json.loads(self.cursor.read_text()), before)

    def test_cursor_invalid_event_shape_is_refused_before_writing(self):
        self.cursor.parent.mkdir()
        before = '{"version": 1, "hooks": {"preToolUse": {}}}'
        self.cursor.write_text(before)
        with self.assertRaisesRegex(ValueError, 'preToolUse'):
            self.run_installer(apply=True)
        self.assertEqual(self.cursor.read_text(), before)
        self.assertFalse(self.codex.exists())

    def test_antigravity_install_reinstall_and_removal_preserve_other_hooks(self):
        script = str(REPOSITORY / self.FORGE_SCRIPT)
        others = {'lint': {'PostToolUse': [{'matcher': 'write_file', 'hooks': [self.unrelated]}]}}
        self.antigravity.parent.mkdir(parents=True)
        self.antigravity.write_text(json.dumps(others))
        self.run_installer(apply=True, hosts=['Antigravity'])

        installed = json.loads(self.antigravity.read_text())
        self.assertEqual(installed['lint'], others['lint'])
        self.assertEqual(shlex.split(installed['forge']['SessionStart'][0]['command']), [self.PYTHON, script, 'antigravity'])
        self.assertEqual(self.run_installer(apply=True, hosts=['Antigravity']), [])

        installed['forge']['enabled'] = False
        self.antigravity.write_text(json.dumps(installed))
        self.PYTHON = '/opt/homebrew/bin/python3'
        self.run_installer(apply=True, hosts=['Antigravity'])
        refreshed = json.loads(self.antigravity.read_text())['forge']
        self.assertIs(refreshed['enabled'], False)
        self.assertEqual(shlex.split(refreshed['PreToolUse'][0]['hooks'][0]['command'])[0], self.PYTHON)

        self.run_installer(apply=True, install=False, hosts=['Antigravity'])
        self.assertEqual(json.loads(self.antigravity.read_text()), others)

    def test_antigravity_install_and_removal_keep_user_handlers_in_the_same_hook(self):
        script = str(REPOSITORY / self.FORGE_SCRIPT)
        lookalikes = [
            {'command': shlex.join(['echo', script, 'antigravity'])},
            {'command': 'python3 /opt/vendor/hooks/forge-mode.py antigravity'},
        ]
        before = {'forge': {'SessionStart': lookalikes, 'Stop': [self.unrelated]}}
        self.antigravity.parent.mkdir(parents=True)
        self.antigravity.write_text(json.dumps(before))
        self.run_installer(apply=True, hosts=['Antigravity'])

        installed = json.loads(self.antigravity.read_text())
        self.assertEqual(installed['forge']['SessionStart'][:-1], lookalikes)
        installed['forge']['PreToolUse'][0]['hooks'].append(self.unrelated)
        self.antigravity.write_text(json.dumps(installed))

        self.run_installer(apply=True, install=False, hosts=['Antigravity'])
        remaining = json.loads(self.antigravity.read_text())['forge']
        self.assertEqual(remaining.pop('PreToolUse')[0]['hooks'], [self.unrelated])
        self.assertEqual({'forge': remaining}, before)

    def test_antigravity_removal_without_our_handler_changes_nothing(self):
        self.antigravity.parent.mkdir(parents=True)
        for forge in ({'enabled': False}, {'SessionStart': [{'command': 'echo keep'}, None]}):
            with self.subTest(forge=forge):
                before = json.dumps({'forge': forge})
                self.antigravity.write_text(before)
                self.assertEqual(self.run_installer(apply=True, install=False, hosts=['Antigravity']), [])
                self.assertEqual(self.antigravity.read_text(), before)

    def test_installed_antigravity_prompt_hook_applies_a_selector(self):
        self.PYTHON = sys.executable
        self.run_installer(apply=True, hosts=['Antigravity'])
        [handler] = json.loads(self.antigravity.read_text())['forge']['PreInvocation']
        payload = {'hookEventName': 'PreInvocation', 'conversationId': 'root', 'invocationNum': 0, 'lastUserInput': '/forge max'}
        result = subprocess.run(shlex.split(handler['command']), input=json.dumps(payload), capture_output=True, text=True,
                                env={**os.environ, 'HOME': str(self.home)}, check=True)
        [step] = json.loads(result.stdout)['injectSteps']
        self.assertIn('Forge mode: Max', step['systemMessage']['systemMessage'])

    def test_antigravity_hook_covers_each_event_and_tool_in_both_scopes(self):
        project = self.home / 'project'
        project.mkdir()
        self.run_installer(apply=True, hosts=['Antigravity'])
        self.run_installer(apply=True, hosts=['Antigravity'], project=project)

        for path in (self.antigravity, project / '.agents/hooks.json'):
            with self.subTest(path=path):
                forge = json.loads(path.read_text())['forge']
                self.assertEqual(set(forge), {'SessionStart', 'PreInvocation', 'PreToolUse', 'PostToolUse'})
                for event, tools in (('PreToolUse', ('write_file', 'edit_file')), ('PostToolUse', ('read_file', 'run_command'))):
                    for tool in tools:
                        self.assertRegex(tool, f"^(?:{forge[event][0]['matcher']})$")


class CursorHookTests(TemporaryHome):
    def call(self, event, session='cursor-session', native=True, **fields):
        payload = {'hook_event_name': event, 'conversation_id': session, 'cursor_version': '2026.11.22-e9042b2',
                   **fields}
        command = [sys.executable, str(HOOK)]
        if native:
            command.append('cursor')
        result = subprocess.run(command, input=json.dumps(payload), capture_output=True, text=True,
                                env={**os.environ, 'HOME': str(self.home)}, check=True)
        return json.loads(result.stdout) if result.stdout else None

    def test_cursor_session_start_includes_the_role_reminder(self):
        config = self.home / '.config/forge/config.json'
        config.parent.mkdir(parents=True)
        config.write_text(json.dumps({'roles': {'research': {'providerInstanceId': 'codex', 'model': 'test-model'}}}))
        context = self.call('sessionStart', workspace_roots=[str(self.home)])['additional_context']
        self.assertIn("Before delegating, run `", context.split('\n\n', 1)[0])

    def test_cursor_start_and_subagent_receive_mode_level_and_rules(self):
        initial = self.call('sessionStart')['additional_context']
        self.assertIn('Forge mode: Standard', initial)
        self.assertIn('Ponytail level: Full', initial)
        self.assertIn('| **full** |', initial)
        for prompt in ('/forge max', '/ponytail lite'):
            self.assertEqual(self.call('beforeSubmitPrompt', prompt=prompt), {'continue': True})

        tool_input = {'prompt': 'Review the patch.', 'subagent_type': 'generalPurpose'}
        for tool in ('Task', 'Subagent'):
            with self.subTest(tool=tool):
                updated = self.call('preToolUse', tool_name=tool, tool_input=tool_input)['updated_input']
                self.assertIn('Forge mode: Max (selected in the parent session)', updated['prompt'])
                self.assertIn('Ponytail level: Lite (selected in the parent session)', updated['prompt'])
                self.assertIn('| **lite** |', updated['prompt'])
                self.assertTrue(updated['prompt'].endswith(tool_input['prompt']))
                self.assertEqual(updated['subagent_type'], tool_input['subagent_type'])
        self.assertIn('Forge mode: Standard', self.call('sessionStart', session='another')['additional_context'])

    def test_cursor_refuses_the_first_write_once(self):
        skill = str(HOOK.parents[1] / 'skills/forge/SKILL.md')
        self.call('preToolUse', tool_name='Read', tool_input={'file_path': skill})
        self.call('postToolUseFailure', tool_name='Read', tool_input={'file_path': skill})
        self.call('postToolUse', tool_name='Shell', tool_input={'command': f'echo {skill}'})
        refusal = self.call('preToolUse', tool_name='Write')
        self.assertEqual(refusal['permission'], 'deny')
        self.assertIn(skill, refusal['agent_message'])
        self.assertEqual(self.call('preToolUse', tool_name='Write'), {})

    def test_cursor_allows_the_first_write_after_reading_or_selecting_forge(self):
        skill = str(HOOK.parents[1] / 'skills/forge/SKILL.md')
        for tool, tool_input in [('Read', {'file_path': skill}), ('Shell', {'command': f'cat {skill}'})]:
            with self.subTest(tool=tool):
                self.call('postToolUse', session=tool, tool_name=tool, tool_input=tool_input)
                self.assertEqual(self.call('preToolUse', session=tool, tool_name='Write'), {})

        self.call('beforeSubmitPrompt', prompt='/forge lite')
        self.assertEqual(self.call('preToolUse', tool_name='Write'), {})

    def test_cursor_refuses_first_test_write_once_until_test_principle_is_read(self):
        principle = str(HOOK.parents[1] / 'skills/forge/references/principles/test-behavior-not-implementation.md')
        self.call('beforeSubmitPrompt', prompt='/forge lite')
        self.assertEqual(self.call('preToolUse', tool_name='Write', tool_input={'path': 'src/app.ts'}), {})

        refusal = self.call('preToolUse', tool_name='Write', tool_input={'path': 'src/app.unit.test.ts'})
        self.assertEqual(refusal['permission'], 'deny')
        self.assertIn(principle, refusal['agent_message'])
        self.assertEqual(self.call('preToolUse', tool_name='Write', tool_input={'path': 'src/app.unit.test.ts'}), {})

        for tool, tool_input in [('Read', {'path': principle}), ('Shell', {'command': f'cat {principle}'})]:
            with self.subTest(tool=tool):
                session = f'cursor-test-{tool}'
                self.call('beforeSubmitPrompt', session=session, prompt='/forge lite')
                self.call('postToolUse', session=session, tool_name=tool, tool_input=tool_input)
                self.assertEqual(
                    self.call('preToolUse', session=session, tool_name='Write', tool_input={'path': 'src/a.test.ts'}),
                    {},
                )

        combined = self.call('preToolUse', session='cursor-both', tool_name='Write', tool_input={'path': 'src/a.test.ts'})
        self.assertEqual(combined['permission'], 'deny')
        self.assertIn('skills/forge/SKILL.md', combined['agent_message'])
        self.assertIn(principle, combined['agent_message'])
        self.assertEqual(
            self.call('preToolUse', session='cursor-both', tool_name='Write', tool_input={'path': 'src/a.test.ts'}),
            {},
        )

    def test_cursor_payloads_do_not_trigger_the_imported_claude_hook(self):
        for event in ('sessionStart', 'SessionStart', 'PreToolUse'):
            with self.subTest(event=event):
                self.assertIsNone(self.call(event, session_id='cursor-session', native=False))


class AntigravityHookTests(TemporaryHome):
    ALLOW = {'decision': 'allow'}
    SKILL = str(HOOK.parents[1] / 'skills/forge/SKILL.md')
    PRINCIPLE = str(HOOK.parents[1] / 'skills/forge/references/principles/test-behavior-not-implementation.md')

    def run_raw(self, text):
        result = subprocess.run([sys.executable, str(HOOK), 'antigravity'], input=text, capture_output=True, text=True,
                                env={**os.environ, 'HOME': str(self.home)}, check=True)
        return json.loads(result.stdout)

    def call(self, event, conversation='root', root=None, **fields):
        return self.run_raw(json.dumps({'hookEventName': event, 'conversationId': conversation,
                                        'rootConversationId': root or conversation, 'cwd': str(self.home), **fields}))

    def injected(self, *args, **fields):
        steps = self.call(*args, **fields).get('injectSteps', [])
        return '\n'.join(step['systemMessage']['systemMessage'] for step in steps)

    def prompt(self, text, conversation='root', invocation=0):
        return self.injected('PreInvocation', conversation, invocationNum=invocation, lastUserInput=text)

    def tool(self, event, name, conversation='root', error='', **args):
        return self.call(event, conversation, toolCall={'name': name, 'args': args}, error=error)

    def test_selections_last_for_the_session_and_reach_subagents(self):
        start = self.injected('SessionStart')
        self.assertIn('Forge mode: Standard', start)
        self.assertIn('| **full** |', start)

        self.assertIn('Forge mode: Max', self.prompt('/forge max fix the bug'))
        self.assertIn('Ponytail level: Lite', self.prompt('/ponytail lite'))
        self.assertEqual(self.prompt('fix the bug'), '')

        subagent = self.injected('SessionStart', 'child', root='root', lastUserInput='')
        self.assertIn('Forge mode: Max (selected in the parent session)', subagent)
        self.assertIn('| **lite** |', subagent)
        self.assertIn('Forge mode: Standard', self.injected('SessionStart', 'another'))

    def test_a_selection_is_reported_once_per_prompt(self):
        self.assertIn('Forge mode: Lite', self.prompt('/forge lite', invocation=0))
        self.assertEqual(self.prompt('/forge lite', invocation=1), '')

    def test_first_write_is_refused_once(self):
        self.tool('PostToolUse', 'read_file', Path=self.SKILL, error='permission denied')
        self.tool('PostToolUse', 'run_command', CommandLine=f'echo {self.SKILL}')
        for conversation, tool in (('root', 'write_file'), ('editor', 'edit_file')):
            with self.subTest(tool=tool):
                refusal = self.tool('PreToolUse', tool, conversation, Path='src/app.ts')
                self.assertEqual(refusal['decision'], 'deny')
                self.assertIn(self.SKILL, refusal['reason'])
                self.assertEqual(self.tool('PreToolUse', tool, conversation, Path='src/app.ts'), self.ALLOW)

    def test_first_write_is_allowed_after_reading_or_selecting_forge(self):
        self.tool('PostToolUse', 'read_file', 'reader', Path=self.SKILL)
        self.tool('PostToolUse', 'run_command', 'shell', CommandLine=f'cat {self.SKILL}')
        self.prompt('/forge fix the bug', 'command')
        for conversation in ('reader', 'shell', 'command'):
            with self.subTest(conversation=conversation):
                self.assertEqual(self.tool('PreToolUse', 'write_file', conversation, Path='src/app.ts'), self.ALLOW)

    def test_first_test_write_is_refused_until_the_test_principle_is_read(self):
        for conversation in ('unread', 'read'):
            self.prompt('/forge fix the bug', conversation)
        refusal = self.tool('PreToolUse', 'write_file', 'unread', Path='src/app.test.ts')
        self.assertEqual(refusal['decision'], 'deny')
        self.assertIn(self.PRINCIPLE, refusal['reason'])

        self.tool('PostToolUse', 'read_file', 'read', Path=self.PRINCIPLE)
        self.assertEqual(self.tool('PreToolUse', 'write_file', 'read', Path='src/app.test.ts'), self.ALLOW)

    def test_other_tools_and_bad_payloads_are_never_blocked(self):
        self.assertEqual(self.tool('PreToolUse', 'run_command', CommandLine='ls'), self.ALLOW)
        for text in ('', 'not json', '[]'):
            with self.subTest(text=text):
                self.assertEqual(self.run_raw(text), self.ALLOW)


if __name__ == '__main__':
    unittest.main()
