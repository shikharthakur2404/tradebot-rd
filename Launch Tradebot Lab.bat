@echo off
cd /d "%~dp0"
set PYTHONPATH=src
python -c "import numpy, scipy" 2>nul || (
  echo Python with numpy and scipy is needed. Both are free: python -m pip install numpy scipy
  pause
  exit /b 1
)
echo === Tradebot R^&D Lab [PAPER ONLY]: logging today's signals, then opening the dashboard ===
python -m tradebot_rd.cli paper-step
python -m tradebot_rd.cli dashboard
pause
