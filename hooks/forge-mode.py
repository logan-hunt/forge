#!/usr/bin/env python3
"""Report the active Forge mode and Ponytail level to Claude Code, Codex, Cursor and Antigravity.

Reads one hook payload on stdin and returns host-specific JSON with a
`Forge mode:` line and, unless Ponytail is off, a `Ponytail level:` line followed by
the Ponytail rules for that level. A mode selected with /forge lite|standard|max,
/forge-lite or /forge-max, and a level selected with /ponytail lite|full|ultra|off,
last for the rest of that session.

Also refuses the first file edit of a session that has not opened Forge's SKILL.md,
and the first test-file edit of a session that has not opened Forge's test principle,
once each, so the retry goes through.
"""
import contextlib
import io
import json
from pathlib import Path
import re
import shlex
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from forge_config import PONYTAIL_LEVELS, config_path, load_config, project_root, update_config

PACKAGE = Path(__file__).resolve().parents[1]
MODES = ('lite', 'standard', 'max')
FALLBACK_SETTINGS = {'defaultMode': 'standard', 'ponytail': 'full'}
SELECTOR = re.compile(r'[/$](?:forge:)?forge(?: (lite|standard|max)|-(lite|max))(?=\s|$)')
FORGE_COMMAND = re.compile(r'[/$](?:forge:)?forge(?:-lite|-max|-plan)?(?=\s|$)')
FORGE_SKILL = 'skills/forge/SKILL.md'
TEST_PRINCIPLE = 'skills/forge/references/principles/test-behavior-not-implementation.md'
TEST_PRINCIPLE_NAME = 'test-behavior-not-implementation.md'
# A command that prints the file, not one that only names its path (realpath, wc, a delegate's brief).
SHELL_READ_VERB = r'\b(?:cat|sed|head|tail|nl|less|bat|awk)\b[^|;&\n]*'
SHELL_READ = {
    FORGE_SKILL: re.compile(SHELL_READ_VERB + re.escape(FORGE_SKILL)),
    TEST_PRINCIPLE_NAME: re.compile(SHELL_READ_VERB + re.escape(TEST_PRINCIPLE_NAME)),
}
READ_FORGE_FIRST = (
    f'Read {PACKAGE / FORGE_SKILL} before editing: it routes the task and sets the plan-approval step. '
    'This check runs once per session; retry the edit if Forge does not apply to this work.'
)
READ_TEST_PRINCIPLE_FIRST = (
    f'Read {PACKAGE / TEST_PRINCIPLE} before writing or changing tests. '
    'It defines which seams to test, which mocks to avoid, and which tests to skip. '
    'This check runs once per session. Retry the edit if the guidance does not apply.'
)
NON_CODE_EXT = re.compile(r'\.(?:md|mdx|txt|json|jsonc|ya?ml|toml|snap|sh|bash|zsh|sql|csv|html?|css|xml|svg|png|jpe?g|gif|pdf|lock)$', re.I)
TEST_FILE = re.compile(
    r'(?:^|/)__tests__/'
    r'|(?:^|/)(?:test_[^/]+\.py|[^/]+(?:\.(?:test|spec|cy)|-spec)\.[^/.]+|[^/]+_test\.(?:go|py|rs|rb|ex|exs|dart|c|cc|cpp)|[^/]+_spec\.[^/.]+|[A-Z][^/]*Tests?\.(?:java|kt|kts|swift|cs))$'
)
PATCH_FILE = re.compile(r'^\*\*\* (?:Add File|Update File|Move to):\s*(.+?)\s*$', re.M)
SESSION_ID = re.compile(r'[A-Za-z0-9_.-]{1,200}')
SWITCH_HINT = 'Switch with /forge lite, /forge standard or /forge max.'
PRECEDENCE = 'A mode named in a delegating brief or requested explicitly in conversation takes precedence.'

PONYTAIL_SKILL = PACKAGE / 'skills/ponytail/SKILL.md'
# /ponytail-review is a separate one-shot skill, so the command must end at whitespace or the prompt's end.
PONYTAIL_COMMAND = re.compile(r'[/$@](?:forge:)?ponytail(?=\s|$)(.*)', re.S)
PONYTAIL_OFF_PHRASES = ('stop ponytail', 'normal mode')
PONYTAIL_HINT = 'Switch with /ponytail lite, /ponytail full, /ponytail ultra or /ponytail off.'
# The level table rows and worked examples are the only level-specific lines in the Ponytail skill.
LEVEL_TABLE_ROW = re.compile(r'^\|\s*\*\*(.+?)\*\*\s*\|')
LEVEL_EXAMPLE = re.compile(r'^-\s*([^:]+):\s*"')


def defaults(home, cwd=None):
    try:
        return load_config(home, project_root(cwd or Path.cwd()))
    except (OSError, ValueError, AttributeError):
        return FALLBACK_SETTINGS


def default_mode(home, cwd=None):
    return defaults(home, cwd)['defaultMode']


def default_ponytail(home, cwd=None):
    return defaults(home, cwd)['ponytail']


def state_file(home, session_id, folder='modes'):
    if not isinstance(session_id, str) or not SESSION_ID.fullmatch(session_id) or session_id.strip('.') == '':
        return None
    return home / '.local/state/forge' / folder / session_id


def settle_check(home, session_id, folder):
    """Record that this session's one-time check is settled; return whether it already was."""
    path = state_file(home, session_id, folder)
    if not path:
        return True
    path.parent.mkdir(parents=True, exist_ok=True)
    try:
        # Exclusive creation lets only one of several parallel edits see the check as unsettled.
        path.touch(exist_ok=False)
    except FileExistsError:
        return True
    return False


def is_test_file(path):
    normalized = str(path).replace('\\', '/')
    return not NON_CODE_EXT.search(normalized) and bool(TEST_FILE.search(normalized))


def edited_paths(tool, tool_input):
    if not isinstance(tool_input, dict):
        return []
    if tool == 'apply_patch':
        command = tool_input.get('command')
        return PATCH_FILE.findall(command) if isinstance(command, str) else []
    return [str(tool_input[key]) for key in ('file_path', 'path', 'notebook_path') if tool_input.get(key)]


def edits_test_file(tool, tool_input):
    return any(is_test_file(path) for path in edited_paths(tool, tool_input))


def reads_file(tool, tool_input, target, skills=()):
    if tool == 'Read':
        return str(tool_input.get('file_path') or tool_input.get('path') or '').endswith(target)
    if tool == 'Skill':
        return bool(skills) and tool_input.get('skill') in skills
    return tool in ('Bash', 'Shell') and bool(SHELL_READ[target].search(str(tool_input.get('command'))))


def opens_file(line, target, skills=()):
    """Whether a transcript line holds a tool call that reads target: a Claude Code tool_use or a Codex *_call item."""
    if target not in line and not any(skill in line for skill in skills):
        return False
    try:
        entry = json.loads(line)
    except ValueError:
        return False

    payload = entry.get('payload')
    if entry.get('type') == 'response_item' and isinstance(payload, dict) and str(payload.get('type')).endswith('_call'):
        return bool(SHELL_READ[target].search(str(payload.get('input') or payload.get('arguments'))))
    if entry.get('type') != 'assistant':
        return False
    content = (entry.get('message') or {}).get('content') or []
    return any(reads_file(block.get('name'), block.get('input') or {}, target, skills)
               for block in content if isinstance(block, dict) and block.get('type') == 'tool_use')


def has_opened_file(transcript_path, target, skills=()):
    try:
        with open(transcript_path, errors='replace') as transcript:
            return any(opens_file(line, target, skills) for line in transcript)
    except (OSError, TypeError):
        # An unreadable transcript cannot show a skipped read, so do not refuse.
        return True


def saved_value(home, session_id, folder, allowed):
    path = state_file(home, session_id, folder)
    try:
        value = path.read_text().strip() if path else None
    except OSError:
        return None
    return value if value in allowed else None


def save_value(home, session_id, folder, value):
    path = state_file(home, session_id, folder)
    if not path:
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(value + '\n')


def saved_mode(home, session_id):
    return saved_value(home, session_id, 'modes', MODES)


def save_mode(home, session_id, mode):
    save_value(home, session_id, 'modes', mode)


def saved_ponytail(home, session_id):
    return saved_value(home, session_id, 'ponytail', PONYTAIL_LEVELS)


def ponytail_rules(level):
    """The Ponytail skill body without frontmatter, keeping only this level's table row and examples."""
    try:
        text = PONYTAIL_SKILL.read_text()
    except OSError:
        return f'Read {PONYTAIL_SKILL} and apply it at this level.'

    def keep(line):
        label = LEVEL_TABLE_ROW.match(line) or LEVEL_EXAMPLE.match(line)
        name = label.group(1).strip().lower() if label else None
        return name not in PONYTAIL_LEVELS or name == level

    body = re.sub(r'^---\n.*?\n---\s*', '', text, count=1, flags=re.S)
    return '\n'.join(line for line in body.splitlines() if keep(line)).strip()


def ponytail_report(level, origin):
    if level == 'off':
        return f'Ponytail level: Off ({origin}). Turn it on with /ponytail lite, /ponytail full or /ponytail ultra.'
    return f'Ponytail level: {level.capitalize()} ({origin}). {PONYTAIL_HINT}\n\n{ponytail_rules(level)}'


def session_ponytail(payload, home, saved_origin, default_origin):
    level = saved_ponytail(home, payload.get('session_id'))
    if level:
        return ponytail_report(level, saved_origin)
    return ponytail_report(default_ponytail(home, payload.get('cwd')), default_origin)


def ponytail_prompt(payload, home):
    """Apply a Ponytail command in the prompt and describe the result, or return None for ordinary prompts."""
    text = str(payload.get('prompt') or '').strip().lower()
    session_id = payload.get('session_id')
    command = PONYTAIL_COMMAND.match(text)

    if text.rstrip('.!? ') in PONYTAIL_OFF_PHRASES:
        words = ['off']
    elif command:
        words = command.group(1).split()
    else:
        return None

    if not words:
        current = saved_ponytail(home, session_id)
        if current and current != 'off':
            return ponytail_report(current, 'unchanged')
        default = default_ponytail(home, payload.get('cwd'))
        words = ['full' if default == 'off' else default]

    if words[0] == 'default' and len(words) > 1 and words[1] in PONYTAIL_LEVELS:
        with contextlib.redirect_stdout(io.StringIO()):
            update_config(config_path('user', home, None), {'ponytail': words[1]}, home, apply=True)
        return f'Ponytail default: {words[1].capitalize()}. New sessions start at this level; this session is unchanged.'

    level = words[0]
    if level not in PONYTAIL_LEVELS:
        return f'Ponytail: "{level}" is not a level. {PONYTAIL_HINT}'
    save_value(home, session_id, 'ponytail', level)
    return ponytail_report(level, 'selected by this prompt; it lasts for the rest of this session')


def selected_mode(prompt):
    match = SELECTOR.match(prompt.strip().lower())
    if not match:
        return None
    return match.group(1) or match.group(2)


def on_session_start(payload, home):
    settings = defaults(home, payload.get('cwd'))
    mode = saved_mode(home, payload.get('session_id'))
    if mode:
        origin = 'selected earlier in this session'
    else:
        mode = settings['defaultMode']
        origin = 'configured default; no mode selected in this session'

    settings_notice = ''
    if settings is FALLBACK_SETTINGS:
        settings_notice = '\nForge could not load saved settings. Package defaults apply unless this session has an override. Run /forge-setup before delegating.'
    elif any(target is not None for target in settings['roles'].values()):
        command = shlex.join(['python3', str(PACKAGE / 'scripts/forge_config.py'), '--project',
                              str(project_root(payload.get('cwd') or Path.cwd()))])
        settings_notice = f"\nBefore delegating, run `{command}` and use the role's provider, model and options."

    ponytail = session_ponytail(payload, home, 'selected earlier in this session',
                                'configured default; no level selected in this session')
    return f'Forge mode: {mode.capitalize()} ({origin}). {SWITCH_HINT} {PRECEDENCE}{settings_notice}\n\n{ponytail}'


def on_user_prompt(payload, home):
    prompt = str(payload.get('prompt') or '')
    if FORGE_COMMAND.match(prompt.strip().lower()):
        settle_check(home, payload.get('session_id'), 'edit-checks')

    reports = []
    mode = selected_mode(prompt)
    if mode:
        save_mode(home, payload.get('session_id'), mode)
        reports.append(f'Forge mode: {mode.capitalize()} (selected by this prompt; it lasts for the rest of this session).')
    ponytail = ponytail_prompt(payload, home)
    if ponytail:
        reports.append(ponytail)
    return '\n\n'.join(reports) or None


def on_subagent_start(payload, home):
    mode = saved_mode(home, payload.get('session_id'))
    if mode:
        origin = 'selected in the parent session'
    else:
        mode = default_mode(home, payload.get('cwd'))
        origin = 'configured default; the parent session has not selected a mode'
    ponytail = session_ponytail(payload, home, 'selected in the parent session',
                                'configured default; the parent session has not selected a level')
    return f'Forge mode: {mode.capitalize()} ({origin}). A mode named in your brief takes precedence.\n\n{ponytail}'


def on_first_edit(payload, home):
    session_id = payload.get('session_id')
    transcript = payload.get('transcript_path')
    reasons = []
    if not settle_check(home, session_id, 'edit-checks') and not has_opened_file(transcript, FORGE_SKILL, ('forge', 'forge:forge')):
        reasons.append(READ_FORGE_FIRST)
    if edits_test_file(payload.get('tool_name'), payload.get('tool_input')):
        if not settle_check(home, session_id, 'test-checks') and not has_opened_file(transcript, TEST_PRINCIPLE_NAME):
            reasons.append(READ_TEST_PRINCIPLE_FIRST)
    if reasons:
        return {'permissionDecision': 'deny', 'permissionDecisionReason': '\n\n'.join(reasons)}
    return None


HANDLERS = {
    'SessionStart': on_session_start,
    'UserPromptSubmit': on_user_prompt,
    'SubagentStart': on_subagent_start,
    'PreToolUse': on_first_edit,
}


def settle_read_checks(home, session_id, tool, tool_input):
    if reads_file(tool, tool_input, FORGE_SKILL, ('forge', 'forge:forge')):
        settle_check(home, session_id, 'edit-checks')
    if reads_file(tool, tool_input, TEST_PRINCIPLE_NAME):
        settle_check(home, session_id, 'test-checks')


def first_write_reminders(home, session_id, tool, tool_input):
    reasons = []
    if not settle_check(home, session_id, 'edit-checks'):
        reasons.append(READ_FORGE_FIRST)
    if edits_test_file(tool, tool_input) and not settle_check(home, session_id, 'test-checks'):
        reasons.append(READ_TEST_PRINCIPLE_FIRST)
    return '\n\n'.join(reasons)


def cursor_output(payload, home):
    event = payload.get('hook_event_name')
    session_id = payload.get('conversation_id')
    roots = payload.get('workspace_roots') or []
    payload = {**payload, 'session_id': session_id, 'cwd': roots[0] if roots else payload.get('cwd')}

    if event == 'sessionStart':
        report = on_session_start(payload, home)
        return {'additional_context': (
            f'{report}\n\nIn Cursor, follow any later Forge mode or Ponytail level selected in the user prompt '
            f'for the rest of the session. When the user changes Ponytail to an active level, read {PONYTAIL_SKILL} '
            'and apply the rules for that level.'
        )}
    if event == 'beforeSubmitPrompt':
        on_user_prompt(payload, home)
        return {'continue': True}

    tool = payload.get('tool_name')
    tool_input = payload.get('tool_input')
    if not isinstance(tool_input, dict):
        tool_input = {}
    if event == 'postToolUse':
        settle_read_checks(home, session_id, tool, tool_input)
    if event == 'preToolUse':
        if tool == 'Write':
            reminders = first_write_reminders(home, session_id, tool, tool_input)
            if reminders:
                return {'permission': 'deny', 'agent_message': reminders}
        if tool in ('Task', 'Subagent') and isinstance(tool_input.get('prompt'), str):
            report = on_subagent_start(payload, home)
            return {'updated_input': {**tool_input, 'prompt': f"{report}\n\n{tool_input['prompt']}"}}
    return {}


ANTIGRAVITY_TOOLS = {'read_file': 'Read', 'run_command': 'Shell', 'write_file': 'Write', 'edit_file': 'Write'}
# Antigravity CLI 1.5.27 blocks the tool call when a PreToolUse hook returns no decision.
ANTIGRAVITY_ALLOW = {'decision': 'allow'}


def antigravity_output(payload, home):
    event = payload.get('hookEventName')
    conversation = payload.get('conversationId')
    # Subagents get their own conversation; the root one holds the selections they inherit.
    session_id = payload.get('rootConversationId') or conversation
    is_subagent = session_id != conversation
    workspaces = payload.get('workspacePaths') or []
    session = {'session_id': session_id, 'cwd': payload.get('cwd') or (workspaces[0] if workspaces else None),
               'prompt': payload.get('lastUserInput')}

    if event in ('SessionStart', 'PreInvocation'):
        report = None
        if event == 'SessionStart':
            report = on_subagent_start(session, home) if is_subagent else on_session_start(session, home)
        elif payload.get('invocationNum') == 0 and not is_subagent:
            report = on_user_prompt(session, home)
        return {'injectSteps': [{'systemMessage': {'systemMessage': report}}]} if report else {}

    call = payload.get('toolCall') or {}
    arguments = call.get('args') or {}
    tool = ANTIGRAVITY_TOOLS.get(call.get('name'))
    tool_input = {'file_path': arguments.get('Path'), 'command': arguments.get('CommandLine')}
    if event == 'PostToolUse' and not payload.get('error'):
        settle_read_checks(home, session_id, tool, tool_input)
    if event == 'PreToolUse':
        reminders = first_write_reminders(home, session_id, tool, tool_input) if tool == 'Write' else ''
        return {'decision': 'deny', 'reason': reminders} if reminders else ANTIGRAVITY_ALLOW
    return {}


def run_antigravity():
    try:
        output = antigravity_output(json.loads(sys.stdin.read()), Path.home())
    except Exception:
        output = ANTIGRAVITY_ALLOW
    sys.stdout.write(json.dumps(output))


def main():
    if sys.argv[1:] == ['antigravity']:
        run_antigravity()
        return
    try:
        payload = json.loads(sys.stdin.read().lstrip('﻿') or '{}')
        # Cursor can also load the Claude Code installation through third-party imports.
        if sys.argv[1:] == ['cursor']:
            sys.stdout.write(json.dumps(cursor_output(payload, Path.home())))
            return
        if payload.get('cursor_version'):
            return
        event = payload.get('hook_event_name')
        handler = HANDLERS.get(event)
        result = handler(payload, Path.home()) if handler else None
    except Exception:
        return

    if result:
        fields = {'additionalContext': result} if isinstance(result, str) else result
        sys.stdout.write(json.dumps({'hookSpecificOutput': {'hookEventName': event, **fields}}))


if __name__ == '__main__':
    main()
