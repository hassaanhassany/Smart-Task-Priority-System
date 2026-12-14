# TaskFlow — Smart Task & Priority Management System
Data Structures CCP • HITMS

## Run on Windows
1. Install Python 3.10+ (check Add Python to PATH). No XAMPP required.
2. Download or clone the repository. Double-click `Run_TaskFlow.bat` or run `py -m pip install -r requirements.txt` then `py app.py` in this folder.
3. Optional sample records: `py demo.py` before launching (does not overwrite existing data).
4. Run tests: `py -m unittest -v`.

The interface uses CustomTkinter when installed, with Tkinter/ttk as a fallback. JSON is saved to `data/tasks.json`. Undo history is session-only. Do not publish personal task data; `data/` is ignored by Git. The app uses a local file, not a database server.

## Modules
- `structures.py`: manual dynamic array, linked FIFO queue, singly linked completed list, linked stack.
- `manager.py`: task rules, queue membership, snapshots, JSON persistence.
- `app.py`: dashboard, task editor, queues, completed history and visualizer.
- `test_manager.py`: core data-structure and integration tests.
- `demo.py`: optional sample data.

Priority scheduling is strict High > Medium > Low, FIFO within each. Pending tasks alone enter queues. Starting dequeues a task; completed tasks move to the history list. Editing a pending task without changing priority preserves its queue position. Undo restores the previous state and queue order, using a snapshot on a custom LIFO stack. Snapshot capture/restore is linear in the number of records; stack pointer operations alone are constant time.
