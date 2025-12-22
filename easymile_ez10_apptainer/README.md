# Easymile Apptainer

This repository contains Dockerfile from which the apptainer image can be recreated.
Install [docker](docs.docker.com/engine/install/ubuntu/) and [apptainer](https://apptainer.org/docs/admin/main/installation.html).

## Usage

```bash
docker build --tag=aula-noetic-focal .
apptainer build aula-noetic-focal.sif docker-daemon://aula-noetic-focal:latest
```

You can find a somewhat recent build in the [Automile](https://code.ovgu.de/cir/aula-ki/AutoMile) repository: [aula-noetic-focal.sif](https://code.ovgu.de/cir/aula-ki/AutoMile/-/blob/cc996a432d606e2ae4b30788682c71900faa8715/lfs/aula-noetic-focal.sif)
