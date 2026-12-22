X=/content/p4r/frozen_step2b; cp /content/clew/sim/lab/people_v4_level.py $X/sim/lab/; mkdir -p $X/results; cd $X; ls -ld results; ls -la results/people_check; export VILLA=G501 FLOOR=0 HARD=1 NOPEOPLE=1 T=60 PYTHONPATH=$X/sim:$X/sim/lab P4ROOT=/content/p4s3 OMP_NUM_THREADS=2 CUDA_VISIBLE_DEVICES=
python3 -W ignore sim/lab/people_v4_level.py 2>&1 | tail -12; echo END
