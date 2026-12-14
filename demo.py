"""Create a separate demonstration data file, without overwriting your live tasks."""
from pathlib import Path
from datetime import date,timedelta
from manager import TaskManager
p=Path(__file__).parent/'data'/'tasks.json'
if p.exists(): print('Existing data was not overwritten.'); raise SystemExit(0)
m=TaskManager(p)
for title,desc,priority,days in [('Data Structures assignment','Review FIFO and LIFO','High',1),('Prepare CCP slides','Summarize implementation','High',3),('Read chapter 5','Review linked lists','Medium',4),('Organize notes','Sort lecture notes','Low',6),('Install Python','Set up development environment','Medium',0)]:
    m.add(title,desc,priority,(date.today()+timedelta(days=days)).isoformat())
m.complete(5); m.start_next(); print('Sample tasks created.')
