"""Check native packaging output and put review materials beside the intact archive."""
from hashlib import sha256
import json
import os
from pathlib import Path, PurePosixPath
import shutil
import sys
import tarfile
import zipfile

HERE = Path(__file__).resolve().parent
APPS = {
    'materialcraft': ('MaterialCraft', 'Arc Tiles.mcraft',
        'Pan the graph, zoom the flat image, orbit the cube, then lift over Library.'),
    'vectorcraft': ('VectorCraft', 'Shared Navigation.vectorcraft',
        'Pan and twist the drawing, then lift over Layers or Preferences.'),
    'photocraft': ('PhotoCraft', 'Pan Check.png',
        'Pan gently, pull firmly to zoom, twist, then lift over a long panel.'),
    'texturecraft': ('TextureCraft', 'Orbit Balance.tcraft',
        'Orbit the ball and twist the UV view. Hold a lift while crossing the right-hand lists.'),
    'cadcraft': ('CADCraft', 'Orbit Study.dxf',
        'Pan the plan, enter 3DORBIT and turn the model. Press Escape and lift over Tool Sets.'),
}


def inspect(path, app, platform):
    title = APPS[app][0]
    if platform == 'linux-x86_64':
        with tarfile.open(path, 'r:gz') as tar:
            entries = [f.name.removeprefix('./') for f in tar if f.isfile()]
        gui = app
    elif platform in ('windows-x86_64', 'macos-aarch64'):
        with zipfile.ZipFile(path) as z:
            entries = [s.replace(chr(92), '/') for s in z.namelist()]
            if z.testzip() is not None:
                raise ValueError('Corrupt ZIP')
        gui = app + '.exe' if platform.startswith('windows') else f'{title} Nightly.app/Contents/MacOS/{title}'
    else:
        raise ValueError(platform)
    names = {PurePosixPath(s).name for s in entries}
    if entries.count(gui) != 1 or not {'LICENSE-APACHE', 'LICENSE-MIT', 'NOTICE'} <= names:
        raise ValueError('Missing GUI or licensing notices')
    if names & {app + '-cli', app + '-cli.exe', 'portable.txt'}:
        raise ValueError('Unexpected CLI or portable profile')
    return gui


def launch(app, platform, gui, archive, sample):
    if platform.startswith('windows'):
        return (f'From PowerShell in the extracted download folder, run these two commands.\n\n'
                f'Expand-Archive -LiteralPath "{archive}" -DestinationPath "preview"\n'
                f'& ".\\preview\\{gui}" --launch-profile nightly-v1 --profile-root '
                f'"$env:LOCALAPPDATA\\CraftInputPreview\\{app}" -- "$PWD\\{sample}"')
    if platform.startswith('macos'):
        unpack = f'ditto -x -k "{archive}" preview'
        profile = f'$HOME/Library/Application Support/CraftInputPreview/{app}'
    else:
        unpack = f'mkdir preview && tar -xzf "{archive}" -C preview'
        profile = f'$HOME/.local/share/CraftInputPreview/{app}'
    return (f'In a terminal in the extracted download folder, run these two commands.\n\n'
            f'{unpack}\n"./preview/{gui}" --launch-profile nightly-v1 --profile-root '
            f'"{profile}" -- "$PWD/{sample}"')


def main(app, platform):
    title, sample, directions = APPS[app]
    pins = json.loads((HERE / 'sources.json').read_text())
    version = os.environ[app.upper() + '_VERSION']
    suffix = {'windows-x86_64': '.unsigned.zip', 'linux-x86_64': '.tar.gz', 'macos-aarch64': '.zip'}[platform]
    name = f'{app}-{version}-{platform}-nightly{suffix}'
    archive = Path(os.environ['RUNNER_TEMP']) / 'packages' / name
    gui = inspect(archive, app, platform)
    bundle = Path('bundle')
    bundle.mkdir()
    shutil.copyfile(archive, bundle / name)
    shutil.copyfile(HERE / 'samples' / sample, bundle / sample)
    shutil.copyfile(HERE / 'samples' / 'ORIGINS.md', bundle / 'ORIGINS.md')
    service = 'Start with the distribution’s spacenavd service running.' if platform.startswith('linux') else 'Leave the 3D mouse driver running.'
    lead, commands = launch(app, platform, gui, name, sample).split('\n\n', 1)
    info = f"""# Try 3D mouse navigation in {title}

**Powered by craft-libs · [Open PR #13119](https://github.com/storytold/craft-libs/pull/13119)**

{directions}

> [!IMPORTANT]
> **Preview only · Unofficial unsigned nightly for {platform}**
>
> This build includes changes ahead of the current release, beyond 3D mouse support.
> Its version number may differ and some release fixes may be absent.
> Keep your usual installation and test with samples or copies of your work.

Use a fresh folder and the supplied sample. The commands use a separate preview profile.
If the system blocks this unsigned build, keep the system protections in place.

{service}

{lead}

~~~
{commands}
~~~

Slide or lift the cap to pan, and pull toward you to zoom in. Release to stop.
While the pointer is over a scrollable panel, lifting should move only that panel.

## Build information

- Version `{version}`
- Upstream {title} commit `{pins['apps'][app]['base']}`
- Preview source tree `{pins['apps'][app]['tree']}`
- Shared library commit `{pins['library']}`
- Workflow revision `{os.environ['GITHUB_SHA']}`
"""
    (bundle / 'TRY-ME.md').write_text(info, encoding='utf-8')
    with (bundle / 'SHA256SUMS').open('w', encoding='utf-8', newline='\n') as f:
        for file in sorted(bundle.iterdir()):
            if file.name != 'SHA256SUMS':
                with file.open('rb') as source:
                    digest = sha256()
                    for block in iter(lambda: source.read(1048576), b''):
                        digest.update(block)
                print(digest.hexdigest() + '  ' + file.name, file=f)


if __name__ == '__main__':
    main(*sys.argv[1:])
