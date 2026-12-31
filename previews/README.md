# One 3D mouse. Five Craft apps.

**Pan a drawing, orbit a model, then scroll a panel without lifting your hand.** The shared 3D mouse reader in **craft-libs** follows your pointer across canvases, 3D views and dialogs.

> [!TIP]
> **[Explore the open craft-libs PR #13119 →](https://github.com/storytold/craft-libs/pull/13119)**
>
> See how the shared reader handles six-axis input on macOS, Windows and Linux. These five app integrations let you try it while the library is under review.

> [!IMPORTANT]
> **Preview only · Unofficial unsigned nightly builds**
>
> These builds include development changes ahead of the current releases, beyond 3D mouse support. Version numbers can differ and some release fixes may be absent. Use the included samples or copies of your work and keep your regular installation.

**Start with MaterialCraft.** Open *Arc Tiles*, pan the node graph, then point at the patterned cube and twist to orbit. The teal point marks the center of rotation. Move over Library and lift the cap to scroll.

## Pick a build

Sign in to GitHub and open the [preview downloads](https://github.com/llealloo/craft-libs/actions?query=branch%3Apreview%2Fdesktop-3d-mouse). Choose the successful **Try 3D mouse support in five apps** run and download the ZIP for your app and platform under **Artifacts**. These review copies are available for 30 days from upload. Extract the outer ZIP and follow the two commands in **TRY-ME.md** to unpack the app and open its sample with separate preview settings.

| App | Sample | Try this |
|---|---|---|
| MaterialCraft | Arc Tiles | Move between the graph, image and cube. Lift over Library. |
| VectorCraft | Shared Navigation | Pan, zoom and twist the drawing. Scroll Preferences. |
| PhotoCraft | Pan Check | Try a light pan and a fast pull. Scroll a panel. |
| TextureCraft | Orbit Balance | Orbit the ball. Twist the flat texture and scroll across two lists. |
| CADCraft | Orbit Study | Navigate in plan view. Enter `3DORBIT` to turn the model. |

The builds target Windows x64, Linux x86-64 and Apple silicon macOS. Keep the normal driver running on Windows or macOS. Linux uses the distribution’s SpaceNav service. Release the cap to stop. A panel under the pointer should scroll while the canvas stays still.

These development packages are unsigned. The macOS adapter is experimental. macOS or Windows may block downloaded builds. Keep your system protections in place. The packages include no driver or SDK.

## How each build is made

The [build workflow](../.github/workflows/desktop-3d-mouse-preview.yml) runs when preview inputs change on this fork’s preview branch. It has read-only repository access and no release, signing or update-feed job.

1. [Source pins](sources.json) select the app, shared library, fonts and translations. [Preparation](prepare.py) applies a [patch](patches/) to a clean app checkout, verifies the resulting Git tree and records a local commit for the app’s version check. The patches include the dependency updates needed to test the shared reader before it merges.
2. Cargo resolves the locked app graph and runs the shared reader tests. The Linux jobs also run the apps’ packaging tests. Each app’s own packaging script builds the unsigned nightly archive.
3. [Collection](collect.py) checks the executable and notices, then puts the original archive beside a [sample](samples/ORIGINS.md), instructions and SHA-256 checksums. A successful job establishes packaging and automated checks. It does not establish physical device behavior or production signing.
4. The [review workflow](../.github/workflows/desktop-3d-mouse-review.yml) copies the ZIPs from the [original seven-day build](https://github.com/llealloo/craft-libs/actions/runs/52830753701) after checking each SHA-256 digest. The app binaries and samples stay unchanged.
