#!/bin/sh

rm ../../../../../lfs/overlays/aula-ki.img
apptainer overlay create --fakeroot --sparse --size 1000 ../../../../../lfs/overlays/aula-ki.img
apptainer build $@ ../../../../../lfs/aula-ki.sif apptainer.def
