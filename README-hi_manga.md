# Comments on the hi-manga data reduction

- Example for project ID (pid):  21B_130 


- grab data from archive, you will likely get a bunch of directories AGBT21B_130_*.raw.vegas 

- put them in the proper hierachy, i.e. AGBT21B_130_01.raw.vegas into a new clean directory $SDFITS_DATA/AGBT21B_130_01

- make a summary file: 

         ../GBT-EDGE-HI/test1.py AGBT21B_130_01 > AGBT21B_130_01/AGBT21B_130_01.summary

- add to the pars file so that edge_hi.py can be run

         ./parse_summary.py ../sdfits/AGBT21B_130_02/AGBT21B_130_02.summary  -s 2 >> 21B_130.pars

- run the pipeline

          ./edge_hi.py --pid 21B_130 --mode 5 --flux --frame lsrk --water 8619-12704

  but note sometimes the last scan is incomplete (e.g. an ON) and needs to be manually removed from the pars file.
  The parse_summary.py should be able to remove them, if there is no matching OFF.   OFF normally comes after the ON.
