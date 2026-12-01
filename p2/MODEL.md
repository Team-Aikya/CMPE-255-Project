# Optional fish model for crowded side-view tanks

After `make setup`, run this once from the repository root while online:

```sh
.venv/bin/python -m p2.prepare_world_weights
```

This downloads the public `yolov8s-worldv2.pt` checkpoint, sets its single
open-vocabulary class to `fish`, exports an OpenCV-compatible ONNX model to
`p2/weights/fish_world.onnx`, and deletes the temporary build environment.
The resulting file is about 48 MB and is gitignored. Runtime inference needs
only the normal project dependencies; the builder installs its pinned export
dependencies in an isolated temporary environment. Rerun with `--force` to
rebuild. Check `TrackSet.meta["detector"]` or `data/p2/tracking.md` to confirm
`world_fish_onnx` on crowded side-view clips.

The model is selected only for side-view clips with many classical proposals
and no stable temporal-background option. Other clips use the classical or
temporal detector. A missing or unreadable ONNX file falls back to classical
detection, which is less reliable on the busy Mixkit tanks. For reproducible
Mixkit results, every teammate needs the model file or must run the builder.

Source: [Ultralytics YOLO-World documentation](https://docs.ultralytics.com/models/yolo-world/)
and the [official YOLO-World research repository](https://github.com/AILab-CVC/YOLO-World).
The checkpoint is obtained by the pinned Ultralytics package from its public
release assets. The research implementation is GPL-3.0; Ultralytics' package
uses AGPL-3.0. The model is not committed or redistributed by this repository.
Review those upstream terms before distributing an exported model or a
product that uses it. This is a prototype research dependency, and its fish
boxes have not been scored on labeled Mixkit or FHA frames.
