"""Assemble a clean, reproducible app tree for its own unsigned Nightly packager."""
import argparse
from datetime import datetime, timezone
from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess as sp
import tomllib

HERE = Path(__file__).resolve().parent
PINS = json.loads((HERE / 'sources.json').read_text())


def git(folder, *args, **kwargs):
    return sp.check_output(['git', '-C', str(folder), *args], text=True, **kwargs).strip()


def checkout(folder, repo, rev):
    # Only public checkouts, with no GitHub token or persisted authentication.
    folder.mkdir()
    git(folder, 'init', '-q')
    git(folder, 'config', 'core.autocrlf', 'false')
    git(folder, 'config', 'core.longpaths', 'true')
    git(folder, 'fetch', '--quiet', '--depth=1', '--no-tags',
        'https://github.com/' + repo + '.git', rev)
    git(folder, 'checkout', '--quiet', '--detach', 'FETCH_HEAD')
    if git(folder, 'rev-parse', 'HEAD') != rev:
        raise ValueError(f'Unexpected revision for {repo}')


def integrate(folder, app):
    pins = PINS['apps'][app]
    if git(folder, 'rev-parse', 'HEAD') != pins['base'] or git(folder, 'status', '--porcelain'):
        raise ValueError('Expected a fresh checkout of the pinned app')
    patch = HERE / 'patches' / f'{app}.patch'
    if sha256(patch.read_bytes()).hexdigest() != pins['patch_sha256']:
        raise ValueError('Patch checksum mismatch')
    git(folder, 'apply', '--index', '--whitespace=error', str(patch))
    if git(folder, 'write-tree') != pins['tree']:
        raise ValueError('Integrated files differ from the reviewed app tree')
    # The nightly scripts require a clean commit. Keep its identity identical across platforms.
    stamp = git(folder, 'show', '-s', '--format=%cI', 'HEAD')
    env = os.environ.copy()
    for role in ['AUTHOR', 'COMMITTER']:
        env[f'GIT_{role}_NAME'] = 'Local preview build'
        env[f'GIT_{role}_EMAIL'] = 'preview@example.invalid'
        env[f'GIT_{role}_DATE'] = stamp
    git(folder, 'commit', '-q', '-m', f'{app} 3D mouse preview with ' + PINS['library'], env=env)
    if git(folder, 'status', '--porcelain') or git(folder, 'rev-parse', 'HEAD^{tree}') != pins['tree']:
        raise ValueError('Expected a clean, pinned source tree')
    return git(folder, 'rev-parse', 'HEAD')


def identity(folder, app, commit):
    base = tomllib.loads((folder / 'Cargo.toml').read_text())['workspace']['package']['version'].split('-')[0]
    date = datetime.now(timezone.utc).date()
    run = int(os.environ.get('GITHUB_RUN_NUMBER', 1))
    attempt = int(os.environ.get('GITHUB_RUN_ATTEMPT', 1))
    version = f'{base}-nightly.{date:%Y%m%d}.{run}.{attempt}.g{commit[:12]}'
    key = app.upper()
    return {key + '_BUILD_CHANNEL': 'nightly-v1', key + '_BUILD_SHA': commit,
            key + '_BUILD_DATE': date.isoformat(), key + '_VERSION': version}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('app', choices=PINS['apps'])
    app = parser.parse_args().app
    pins = PINS['apps'][app]
    root = Path.cwd()
    source = root / app
    checkout(root / 'craft-libs', 'llealloo/craft-libs', PINS['library'])
    checkout(source, 'storytold/' + app, pins['base'])
    commit = integrate(source, app)
    values = identity(source, app, commit)
    checkout(root / 'craft-fonts', 'storytold/craft-fonts', pins['fonts'])
    values['CRAFT_FONTS_DIR'] = root / 'craft-fonts'
    values['CRAFT_FONTS_REQUIRED'] = '1'
    if 'translations' in pins:
        checkout(root / 'craft-i18n', 'storytold/craft-i18n', pins['translations'])
        values['CRAFT_I18N_DIR'] = root / 'craft-i18n'
        values['CRAFT_I18N_REQUIRED'] = '1'
    with Path(os.environ['GITHUB_ENV']).open('a', encoding='utf-8') as f:
        for k, v in values.items():
            print(f'{k}={v}', file=f)
    print(app, 'source', commit, 'base', pins['base'], 'with craft-libs', PINS['library'])


if __name__ == '__main__':
    main()
