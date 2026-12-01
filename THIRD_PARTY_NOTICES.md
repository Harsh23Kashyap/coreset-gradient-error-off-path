# Third-party notices: study-028

## Unslop (design review method)

The site's visual review followed Unslop by Damir Sokolovsky (https://x.com/heydamir, https://heydamir.design/unslop), licensed under CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/). Version used: commit 620163eedb3529d9cd23a3994ed8d287d06f760d, files `skills/unslop/SKILL.md` and `skills/unslop/references/signs.md`. No Unslop code ships in the site. `website/UNSLOP_REVIEW.md` restates its signs in our own words where it records what was checked and changed.

## Site build tools (development only)

- Vite 7.3.8, MIT license. The built bundle in `website/dist/` contains Vite's small module loading runtime.
- TypeScript 5.9.3, Apache License 2.0. Used for type checks only; nothing from it ships.
- esbuild 0.28.2, MIT license, installed by Vite as its bundler.

## Paper code and data

- The released CRAIG code has no license. It was read in `private/` only; no part of it is copied into this package's public files. The experiments use this package's own numpy reimplementation.
- The ijcnn1 dataset comes from the LIBSVM datasets page (https://www.csie.ntu.edu.tw/~cjlin/libsvmtools/datasets/binary.html). It is used locally from the shared cache and is not redistributed.

## Fonts

The site names system faces (Superclarendon, Athelas, with Rockwell, Iowan Old Style and Georgia as fallbacks). No font files are bundled or redistributed.

## Python packages (installed from `environment/uv.lock`, not redistributed)

numpy 2.5.5, scipy 1.18.1 and scikit-learn 1.9.1 (BSD 3-Clause); pytest 9.2.0 (MIT).
