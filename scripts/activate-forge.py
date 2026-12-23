"""Preview, expose or remove local Forge skill links without replacing instructions or installing hooks."""
import argparse
import os
from pathlib import Path

from forge_config import project_root

HOSTS = ('agents', 'claude', 'cursor')


def planned_links(source, root, hosts=HOSTS):
    return [(root / f'.{host}/skills' / skill.name, skill)
            for skill in sorted((source / 'skills').iterdir()) if (skill / 'SKILL.md').is_file()
            for host in hosts]


def points_directly_to(link, target):
    if not link.is_symlink():
        return False
    return link.readlink() in (target, Path(os.path.relpath(target, link.parent)))


def is_stale_link(link, target):
    return points_directly_to(link, target) and not (target / 'SKILL.md').is_file()


def resolves_to(link, target):
    return link.is_symlink() and link.resolve() == target.resolve()


def inspect_links(links, root, remove=False):
    changes = []
    for link, target in links:
        for parent in link.parents:
            if parent == root:
                break
            if parent.is_symlink() or (parent.exists() and not parent.is_dir()):
                raise ValueError(f'Preserve existing parent; not an owned directory: {parent}')
        if remove:
            if resolves_to(link, target):
                changes.append((link, target))
        elif not resolves_to(link, target):
            if link.exists() or link.is_symlink():
                raise ValueError(f'Collision; preserve existing asset: {link}')
            changes.append((link, target))
    return changes


def activate(source, root, apply=False, remove=False, hosts=HOSTS):
    source, root = source.resolve(), root.resolve()
    if not (source / 'skills/forge/SKILL.md').is_file():
        raise ValueError('Source must be the Forge package root')
    links = planned_links(source, root, hosts)
    claude = root / '.claude/skills'
    bundle = (claude / 'forge-plugin', source)
    legacy = []
    if 'claude' in hosts and (source / '.claude-plugin/plugin.json').is_file():
        other_roots = [(root / f'.{host}/skills').resolve() for host in ('agents', 'cursor')]
        if remove:
            links.append(bundle)
        elif claude.resolve() not in other_roots:
            legacy = [entry for entry in links if entry[0].parent == claude]
            inspect_links([(link, target) for link, target in legacy if link.is_symlink()], root)
            links = [entry for entry in links if entry[0].parent != claude]
            links.append(bundle)

    removals = inspect_links(links if remove else legacy, root, remove=True)
    additions = [] if remove else inspect_links(links, root)

    retirements = []
    for host in hosts:
        directory = root / f'.{host}/skills'
        if directory.is_dir():
            for link in sorted(directory.iterdir()):
                target = source / 'skills' / link.name
                if is_stale_link(link, target):
                    retirements.append((link, target))

    for link, target in additions:
        print(f'LINK{"" if apply else " (preview)"} {link} -> {target}')
        if apply:
            link.parent.mkdir(parents=True, exist_ok=True)
            link.symlink_to(os.path.relpath(target, link.parent))

    for changes, matches in ((retirements, is_stale_link), (removals, resolves_to)):
        for link, target in changes:
            print(f'REMOVE{"" if apply else " (preview)"} {link} -> {target}')
            if apply and matches(link, target):
                link.unlink()
    return retirements + removals + additions


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--apply', action='store_true')
    parser.add_argument('--remove', action='store_true')
    parser.add_argument('--scope', choices=('user', 'project'), default='user')
    parser.add_argument('--home', type=Path, default=Path.home())
    parser.add_argument('--project', type=Path, default=Path.cwd())
    parser.add_argument('--host', action='append', choices=HOSTS, help='repeat to select discovery roots; default: all')
    parser.add_argument('--source', type=Path, default=Path(__file__).resolve().parents[1])
    args = parser.parse_args()
    try:
        root = args.home if args.scope == 'user' else project_root(args.project)
        hosts = args.host or HOSTS
        source = args.source.resolve()
        activate(source, root.resolve(), args.apply, args.remove, hosts)
    except (OSError, ValueError) as error:
        parser.exit(1, f'{error}\n')


if __name__ == '__main__':
    main()
