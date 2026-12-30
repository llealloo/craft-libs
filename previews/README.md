# Try a 3D mouse in five Craft apps

This is an independent development preview of [craft-libs #13119](https://github.com/storytold/craft-libs/pull/13119). Start with **MaterialCraft**. Its sample gives you a graph, flat image, model and scrollable library in one window.

## Pick a build

Open the [preview workflow](https://github.com/llealloo/craft-libs/actions/workflows/desktop-3d-mouse-preview.yml), choose a successful run, and download the artifact for one app and platform. Sign in to GitHub to download it. Each artifact expires after seven days. Extract the outer download and follow the two commands in **TRY-ME.md** to unpack the app and open its sample with separate preview settings.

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

The [workflow](../.github/workflows/desktop-3d-mouse-preview.yml) runs on a push to the preview branch of this fork. It has read-only repository access and no release, signing or update-feed job.

1. [Source pins](sources.json) select the app, shared library, fonts and translations. [Preparation](prepare.py) applies a [patch](patches/) to a clean app checkout, verifies the resulting Git tree and records a local commit for the app’s version check. The patches include the dependency updates needed to test the shared reader before it merges.
2. Cargo resolves the locked app graph and runs the shared reader tests. The Linux jobs also run the apps’ packaging tests. Each app’s own packaging script builds the unsigned nightly archive.
3. [Collection](collect.py) checks the executable and notices, then puts the original archive beside a [sample](samples/ORIGINS.md), instructions and SHA-256 checksums. A successful job establishes packaging and automated checks. It does not establish physical device behavior or production signing.
