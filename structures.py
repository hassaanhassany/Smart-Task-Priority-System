"""Manual data structures used by the task scheduler."""
class TaskArray:
    def __init__(self):
        self.capacity, self.size = 4, 0
        self.data = [None] * self.capacity
    def append(self, item):
        if self.size == self.capacity:
            self.capacity *= 2
            new = [None] * self.capacity
            for i in range(self.size):
                new[i] = self.data[i]
            self.data = new
        self.data[self.size] = item
        self.size += 1
    def __len__(self): return self.size
    def __getitem__(self, i):
        if not 0 <= i < self.size: raise IndexError(i)
        return self.data[i]
    def __iter__(self):
        for i in range(self.size): yield self.data[i]
    def find(self, task_id):
        for i in range(self.size):
            if self.data[i].id == task_id: return i
        return -1
    def remove_at(self, i):
        item = self[i]
        for j in range(i, self.size-1): self.data[j] = self.data[j+1]
        self.size -= 1
        self.data[self.size] = None
        return item

class Node:
    def __init__(self, value): self.value, self.next = value, None

class FIFOQueue:
    def __init__(self): self.front = self.rear = None; self.size = 0
    def enqueue(self, value):
        node = Node(value)
        if self.rear: self.rear.next = node
        else: self.front = node
        self.rear = node; self.size += 1
    def peek(self): return self.front.value if self.front else None
    def dequeue(self):
        if not self.front: return None
        value = self.front.value; self.front = self.front.next; self.size -= 1
        if not self.front: self.rear = None
        return value
    def remove(self, value):
        prev, node = None, self.front
        while node:
            if node.value == value:
                if prev: prev.next = node.next
                else: self.front = node.next
                if node is self.rear: self.rear = prev
                self.size -= 1; return True
            prev, node = node, node.next
        return False
    def __iter__(self):
        node = self.front
        while node: yield node.value; node = node.next

class CompletedList:
    def __init__(self): self.head = self.tail = None; self.size = 0
    def append(self, task):
        node = Node(task)
        if self.tail: self.tail.next = node
        else: self.head = node
        self.tail = node; self.size += 1
    def __iter__(self):
        node = self.head
        while node: yield node.value; node = node.next
    def search(self, query):
        q = query.casefold()
        return [t for t in self if q in t.title.casefold() or q == str(t.id)]

class UndoStack:
    def __init__(self): self.top = None; self.size = 0
    def push(self, value):
        node = Node(value); node.next = self.top; self.top = node; self.size += 1
    def peek(self): return self.top.value if self.top else None
    def pop(self):
        if not self.top: return None
        value = self.top.value; self.top = self.top.next; self.size -= 1
        return value
    def __iter__(self):
        node = self.top
        while node: yield node.value; node = node.next
