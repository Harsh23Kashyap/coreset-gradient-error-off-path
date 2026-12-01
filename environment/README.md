# Environment for study-028

CPU only, no GPU, no network after the downloads.

1. Install uv (0.11.31 was used) and let it fetch CPython 3.12.
2. From this directory:

```
uv sync --frozen --python 3.12
```

This installs exactly what `uv.lock` lists into `environment/.venv`.

3. Download the data into the shared cache (or set `STUDY028_DATA` to another path for the training file):

```
mkdir -p ../../../cache/datasets/study-028
curl -L -o ../../../cache/datasets/study-028/ijcnn1.bz2 https://www.csie.ntu.edu.tw/~cjlin/libsvmtools/datasets/binary/ijcnn1.bz2
shasum -a 256 ../../../cache/datasets/study-028/ijcnn1.bz2
```

The hash must be 450dee8470b168e47b9fae1fc160396b8a809c675737837fce3acd51dcdc0481.

4. The scripts import the professor-research toolkit from `../../toolkit` relative to the package; set `PRT_TOOLKIT` if it lives elsewhere.

5. Check the setup:

```
.venv/bin/python -m pytest -q ../tests
```
