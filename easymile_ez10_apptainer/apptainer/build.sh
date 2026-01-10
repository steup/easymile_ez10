#!/bin/sh

exec apptainer build $@ ../../../../../lfs/aula-ki.sif apptainer.def
