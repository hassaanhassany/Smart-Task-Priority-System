import unittest
from tempfile import TemporaryDirectory
from pathlib import Path
from structures import TaskArray, FIFOQueue, CompletedList, UndoStack
from manager import TaskManager
D='2027-01-01'
class StructuresTest(unittest.TestCase):
    def test_array_resize_remove(self):
        a=TaskArray()
        for i in range(10): a.append(i)
        self.assertEqual(a.capacity,16); self.assertEqual(a.remove_at(2),2); self.assertEqual(list(a),[0,1,3,4,5,6,7,8,9])
    def test_queue_fifo(self):
        q=FIFOQueue(); self.assertIsNone(q.dequeue()); q.enqueue(1); q.enqueue(2); q.enqueue(3)
        self.assertEqual(q.peek(),1); self.assertTrue(q.remove(2)); self.assertEqual(q.dequeue(),1); self.assertEqual(q.dequeue(),3); self.assertIsNone(q.rear)
    def test_linked_list(self):
        l=CompletedList(); l.append('a'); l.append('b'); self.assertEqual(list(l),['a','b']); self.assertEqual(l.tail.value,'b')
    def test_stack_lifo(self):
        s=UndoStack(); s.push(1); s.push(2); self.assertEqual(s.peek(),2); self.assertEqual(s.pop(),2); self.assertEqual(s.pop(),1); self.assertIsNone(s.pop())
class IntegrationTest(unittest.TestCase):
    def setUp(self): self.m=TaskManager()
    def add(self, p='High', title='Test'): return self.m.add(title,'',p,D)
    def test_priority_fifo(self):
        a=self.add('Low'); b=self.add(); c=self.add(); d=self.add('Medium')
        self.assertEqual([self.m.start_next().id for _ in range(4)],[b.id,c.id,d.id,a.id]); self.assertIsNone(self.m.start_next())
    def test_edit_same_priority(self):
        a=self.add(); b=self.add(); self.m.edit(a.id,'Changed','','High',D,'Pending'); self.assertEqual(list(self.m.queues['High']),[a.id,b.id])
    def test_change_priority_and_requeue(self):
        a=self.add(); b=self.add('Low'); self.m.edit(a.id,'Changed','','Low',D,'Pending'); self.assertEqual(list(self.m.queues['High']),[]); self.assertEqual(list(self.m.queues['Low']),[b.id,a.id]); self.m.start_next(); self.m.edit(b.id,'Test','','Low',D,'Pending'); self.assertEqual(list(self.m.queues['Low']),[a.id,b.id])
    def test_complete_and_search(self):
        a=self.add(title='First'); b=self.add(title='Second'); self.m.complete(b.id); self.m.complete(a.id); self.assertEqual([t.id for t in self.m.history],[b.id,a.id]); self.assertEqual(self.m.history.search('first')[0].id,a.id); self.assertEqual(len(self.m.active),0)
    def test_undo_all_changes(self):
        a=self.add(); b=self.add(); self.m.edit(a.id,'New','','Low',D,'Pending'); self.m.delete(b.id); self.m.start_next(); self.m.complete(a.id)
        for label in ('Complete','Start','Delete','Edit'):
            self.assertTrue(self.m.undo().startswith(label))
        self.assertEqual(list(self.m.queues['High']),[a.id,b.id]); self.assertEqual(self.m.get(a.id).title,'Test'); self.m.undo(); self.m.undo(); self.assertEqual(len(self.m.active),0); self.assertIsNone(self.m.undo()); self.assertGreater(self.add().id,b.id)
    def test_search_filter(self):
        a=self.add(title='Read chapter'); self.add('Low','Write report'); self.assertEqual([t.id for t in self.m.search('READ','High','Pending')],[a.id]); self.assertEqual(self.m.search(str(a.id))[0].id,a.id)
    def test_validation(self):
        for title,p,d in [('', 'High',D),('x','Urgent',D),('x','High','2027-02-30')]:
            with self.assertRaises(ValueError): self.m.add(title,'',p,d)
        self.assertEqual(self.m.undo_stack.size,0)
    def test_persistence(self):
        with TemporaryDirectory() as folder:
            p=Path(folder)/'tasks.json'; m=TaskManager(p); a=m.add('A','','High',D); b=m.add('B','','High',D); c=m.add('C','','Low',D); m.start_next(); m.complete(c.id); n=TaskManager(p)
            self.assertEqual(n.get(a.id).status,'In Progress'); self.assertEqual(n.peek_next().id,b.id); self.assertEqual(n.history.head.value.id,c.id); self.assertEqual(n.undo_stack.size,0); self.assertEqual(n.next_id,4)
    def test_save_failure_rolls_back(self):
        def fail(): raise OSError('disk failure')
        self.m.save=fail
        with self.assertRaises(OSError): self.add()
        self.assertEqual(len(self.m.active),0); self.assertEqual(self.m.undo_stack.size,0)
if __name__=='__main__': unittest.main()
