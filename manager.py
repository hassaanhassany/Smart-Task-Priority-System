"""Application rules, persistence and integration of all four structures."""
from dataclasses import dataclass, asdict
from datetime import date, datetime
from pathlib import Path
import json
from structures import TaskArray, FIFOQueue, CompletedList, UndoStack

PRIORITIES = ('High', 'Medium', 'Low')
STATUSES = ('Pending', 'In Progress')
@dataclass
class Task:
    id: int
    title: str
    description: str
    priority: str
    due: str
    created: str
    status: str = 'Pending'
    completed: str = ''

class TaskManager:
    def __init__(self, path=None):
        self.path = Path(path) if path else None
        self.undo_stack = UndoStack(); self.last_event = 'No operations yet'
        self._restore({'active': [], 'completed': [], 'queues': {p: [] for p in PRIORITIES}, 'next_id': 1})
        if self.path and self.path.exists():
            self._restore(json.loads(self.path.read_text(encoding='utf-8')))
    def _snapshot(self):
        return {'active':[asdict(t) for t in self.active], 'completed':[asdict(t) for t in self.history],
                'queues':{p:list(self.queues[p]) for p in PRIORITIES}, 'next_id':self.next_id}
    def _restore(self, state):
        self.active = TaskArray(); self.history = CompletedList(); self.queues = {p:FIFOQueue() for p in PRIORITIES}
        for row in state['active']: self.active.append(Task(**row))
        for row in state['completed']: self.history.append(Task(**row))
        for p in PRIORITIES:
            for tid in state['queues'][p]: self.queues[p].enqueue(tid)
        self.next_id = state['next_id']
        self.assert_consistent()
    def assert_consistent(self):
        tasks = {t.id:t for t in self.active}; ids = [t.id for t in self.active] + [t.id for t in self.history]
        if len(ids) != len(set(ids)) or self.next_id <= max(ids, default=0): raise ValueError('Invalid task IDs in storage')
        queued = [tid for p in PRIORITIES for tid in self.queues[p]]
        if len(queued) != len(set(queued)) or set(queued) != {t.id for t in self.active if t.status=='Pending'}: raise ValueError('Queue membership inconsistent')
        if any(tasks[tid].priority != p for p in PRIORITIES for tid in self.queues[p]): raise ValueError('Queue priority inconsistent')
        if any(t.status not in STATUSES or t.priority not in PRIORITIES for t in self.active) or any(t.status != 'Completed' for t in self.history): raise ValueError('Invalid task status')
    def save(self):
        if self.path:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            tmp = self.path.with_suffix('.tmp')
            tmp.write_text(json.dumps(self._snapshot(), indent=2, ensure_ascii=False), encoding='utf-8'); tmp.replace(self.path)
    def _commit(self, label, before):
        try: self.assert_consistent(); self.save()
        except Exception: self._restore(before); raise
        self.undo_stack.push((label,before)); self.last_event = 'PUSH: '+label
    @staticmethod
    def _validate(title, priority, due, status='Pending'):
        if not title.strip(): raise ValueError('Enter a task title.')
        if priority not in PRIORITIES or status not in STATUSES: raise ValueError('Invalid priority or status.')
        try:
            if date.fromisoformat(due).isoformat() != due: raise ValueError()
        except ValueError: raise ValueError('Use a valid due date in YYYY-MM-DD format.') from None
    def get(self, tid):
        i = self.active.find(tid)
        if i < 0: raise ValueError('Select an active task first.')
        return self.active[i]
    def add(self, title, description, priority, due):
        self._validate(title,priority,due); before=self._snapshot()
        t=Task(self.next_id,title.strip(),description.strip(),priority,due,datetime.now().isoformat(timespec='seconds'))
        self.next_id+=1; self.active.append(t); self.queues[priority].enqueue(t.id)
        self._commit(f'Add #{t.id}',before); return t
    def edit(self, tid, title, description, priority, due, status):
        self._validate(title,priority,due,status); t=self.get(tid); before=self._snapshot()
        if t.status=='Pending' and (priority!=t.priority or status!='Pending'): self.queues[t.priority].remove(tid)
        if status=='Pending' and (t.status!='Pending' or priority!=t.priority): self.queues[priority].enqueue(tid)
        t.title,t.description,t.priority,t.due,t.status=title.strip(),description.strip(),priority,due,status
        self._commit(f'Edit #{tid}',before)
    def delete(self, tid):
        t=self.get(tid); before=self._snapshot()
        if t.status=='Pending': self.queues[t.priority].remove(tid)
        self.active.remove_at(self.active.find(tid)); self._commit(f'Delete #{tid}',before)
    def complete(self, tid):
        t=self.get(tid); before=self._snapshot()
        if t.status=='Pending': self.queues[t.priority].remove(tid)
        self.active.remove_at(self.active.find(tid)); t.status='Completed'; t.completed=datetime.now().isoformat(timespec='seconds'); self.history.append(t)
        self._commit(f'Complete #{tid}',before)
    def peek_next(self):
        for p in PRIORITIES:
            tid=self.queues[p].peek()
            if tid is not None: return self.get(tid)
        return None
    def start_next(self):
        for p in PRIORITIES:
            tid=self.queues[p].peek()
            if tid is not None:
                before=self._snapshot(); self.queues[p].dequeue(); t=self.get(tid); t.status='In Progress'; self._commit(f'Start #{tid}',before); return t
        return None
    def undo(self):
        record=self.undo_stack.peek()
        if record is None: return None
        label,state=record; current=self._snapshot(); state=dict(state,next_id=max(state['next_id'],self.next_id))
        try: self._restore(state); self.save()
        except Exception: self._restore(current); raise
        self.undo_stack.pop(); self.last_event='POP: '+label; return label
    def search(self, query='', priority='All', status='All'):
        q=query.strip().casefold()
        return [t for t in self.active if (not q or q in t.title.casefold() or q==str(t.id)) and (priority=='All' or t.priority==priority) and (status=='All' or t.status==status)]
