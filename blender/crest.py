import sys
sys.stdout.reconfigure(encoding='utf-8')
sys.stderr.reconfigure(encoding='utf-8')
from pathlib import Path
src=(Path(__file__).parent/'livery.py').read_text(encoding='utf-8-sig')
exec(src[:src.index('for s in [-1,1]:side(s)')])
start(384,384,(0,1,0,1),nav)
badge(.5,.52,.99)
save('emblem')
