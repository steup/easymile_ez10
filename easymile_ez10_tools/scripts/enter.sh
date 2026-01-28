#!/bin/sh

exec apptainer exec $1 --overlay ../lfs/overlays/aula-ki.img:ro ../lfs/aula-ki.sif bash src/easymile_ez10/easymile_ez10_tools/scripts/start.sh
