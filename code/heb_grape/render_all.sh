#!/bin/bash
cd /home/user/heb/grape3d
python3 shot_hero.py -- out/hero all 760 16 > log_hero.txt 2>&1
python3 shot_air.py -- out/air all 760 16 > log_air.txt 2>&1
python3 shot_cut.py -- out/cut all 760 16 > log_cut.txt 2>&1
python3 shot_cut.py -- out/tomato all 760 16 > log_tomato.txt 2>&1
echo DONE > render_done.txt
