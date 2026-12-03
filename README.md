# Lumbar spine MRI exploration

Explore the lumbar spine MRI images, segmentation masks, and published measurements in `notebooks/explore_dataset.ipynb`. Choose either path below and run its commands from the repository root.

The [SPIDER](https://zenodo.org/records/10159290) 3D lumbar MRI dataset is explored in `notebooks/explore_spider.ipynb`; the steps below also download it to `data/spider/`.

## Path 1 · Docker Compose

Use Docker Engine with the Compose plugin or Docker Desktop in Linux container mode.

```sh
docker compose up --build
```

On startup, the container downloads and verifies version 2 of the dataset, extracts it to `data/k3b363f3vz-2/extracted/`, and starts JupyterLab. Subsequent starts reuse valid local files.

Before JupyterLab starts, the container also downloads the SPIDER tables and masks (~60 MB) to `data/spider/`.

1. Click or copy the **full JupyterLab link** printed in the terminal. It looks like `http://127.0.0.1:8888/lab?token=…` and signs you in automatically.
2. Open `explore_dataset.ipynb` and select **Run → Run All Cells** to preview the MRI images, masks, and measurements.
3. Open `explore_spider.ipynb` and select **Run → Run All Cells** to explore the SPIDER series, masks, and metadata.

If you land on a token prompt, reopen the full link, including `?token=…`. If the service is running in the background, find the link with `docker compose logs --tail=30 notebook`.

Use `Ctrl+C` to stop the container. Notebook edits and downloaded data stay on the host.

### Docker options

If port 8888 is in use, set `JUPYTER_PORT=8889` in a local `.env` file and restart Compose. The startup link will use port 8889. On Linux, if the repository is owned by a user other than UID/GID 1000, set `LOCAL_UID` and `LOCAL_GID` in that file using the values from `id -u` and `id -g`.

If the Docker CLI connects to a daemon on a different filesystem, set
`PROJECT_DIR` in `.env` to the absolute path the daemon uses for this checkout.
A Docker daemon needs access to that checkout to bind-mount it.

To also download the SPIDER MRI volumes (~3.7 GB), set `SPIDER_IMAGES=1` in `.env`. Without them `explore_spider.ipynb` shows masks only.

To download or verify the dataset without starting JupyterLab:

```sh
docker compose run --build --rm notebook python scripts/download_dataset.py
docker compose run --build --rm notebook python scripts/download_spider.py
```

## Path 2 · Local Python

Use Python 3.11 or newer. On Debian or Ubuntu, install `python3-venv` if Python reports that `ensurepip` is unavailable.

### Linux or macOS

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python scripts/download_dataset.py
.venv/bin/python scripts/download_spider.py # SPIDER tables + masks; add --images for MRI volumes (~3.7 GB)
.venv/bin/python -m jupyterlab notebooks/explore_dataset.ipynb
```

### Windows (PowerShell)

```powershell
py -3 -m venv .venv-windows
.\.venv-windows\Scripts\python.exe -m pip install -r requirements.txt
.\.venv-windows\Scripts\python.exe scripts\download_dataset.py
.\.venv-windows\Scripts\python.exe scripts\download_spider.py # SPIDER tables + masks; add --images for MRI volumes (~3.7 GB)
.\.venv-windows\Scripts\python.exe -m jupyterlab notebooks\explore_dataset.ipynb
```

JupyterLab opens the notebook in your browser. If the browser does not open, use the full URL printed in the terminal, including `?token=…`. Select **Run → Run All Cells**.

To open the SPIDER notebook, replace `explore_dataset.ipynb` with `explore_spider.ipynb` in the last command.

For local editing in VS Code, install the Python and Jupyter extensions, complete the setup and download commands above, and open `notebooks/explore_dataset.ipynb`. Use **Select Kernel** to choose the environment you created, then select **Run All**.

## Dataset source

Both paths use the same local `data/` directory and reuse valid files. Keep notebook outputs cleared before committing to avoid embedding dataset images in Git.

[Composite Dataset of Lumbar Spine Mid-Sagittal Images with Annotations and Clinically Relevant Spinal Measurements, version 2](https://data.mendeley.com/datasets/k3b363f3vz/2) is published on Mendeley Data under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). DOI: `10.17632/k3b363f3vz.2`.

[SPIDER](https://zenodo.org/records/10159290) (van der Graaf et al., *Scientific Data* 2024) is published on Zenodo under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). DOI: `10.5281/zenodo.10159290`. It contains 447 sagittal MRI series (T1, T2, T2 SPACE) from 218 patients with masks of vertebrae, intervertebral discs, and the spinal canal.
