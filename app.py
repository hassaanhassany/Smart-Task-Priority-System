"""Smart Task & Priority Management System - desktop GUI."""
import tkinter as tk
from tkinter import ttk, messagebox
from pathlib import Path
from datetime import date, timedelta
from manager import TaskManager, PRIORITIES, STATUSES
try:
    import customtkinter as ctk
except ImportError:
    ctk = None

BG='#f3f5fa'; NAV='#18233b'; INK='#18233b'; MUTED='#58677c'; ACCENT='#3459ca'; WHITE='#ffffff'
COLORS={'High':'#a82b42','Medium':'#956300','Low':'#18734f'}

class App:
    def __init__(self, root, manager):
        self.root, self.m = root, manager
        root.title('TaskFlow | Smart Task & Priority Management')
        root.geometry('1120x720'); root.minsize(900,600)
        self.page='Dashboard'; self.query=tk.StringVar(); self.priority=tk.StringVar(value='All'); self.status=tk.StringVar(value='All')
        self.style=ttk.Style(); self.style.theme_use('clam')
        self.style.configure('Treeview',rowheight=32,font=('Segoe UI',10),background=WHITE,fieldbackground=WHITE,foreground=INK)
        self.style.configure('Treeview.Heading',font=('Segoe UI',10,'bold'),background='#e9edf7',foreground=INK,relief='flat')
        self.style.map('Treeview',background=[('selected','#c9d9ff')],foreground=[('selected',INK)])
        self.style.configure('TCombobox',padding=6)
        self.shell=tk.Frame(root,bg=BG); self.shell.pack(fill='both',expand=True)
        self.nav=tk.Frame(self.shell,bg=NAV,width=218); self.nav.pack(side='left',fill='y'); self.nav.pack_propagate(False)
        tk.Label(self.nav,text='TaskFlow',font=('Segoe UI',25,'bold'),bg=NAV,fg=WHITE).pack(anchor='w',padx=20,pady=(27,0))
        tk.Label(self.nav,text='DATA STRUCTURES LAB',font=('Segoe UI',9),bg=NAV,fg='#aab8d4').pack(anchor='w',padx=20,pady=(4,28))
        self.navbuttons={}
        for p in ['Dashboard','Task Management','Priority Queue','Completed History','Visualizer']:
            self.navbuttons[p]=self.button(self.nav,p,lambda v=p:self.show(v),nav=True); self.navbuttons[p].pack(fill='x',padx=12,pady=4)
        self.button(self.nav,'Undo last action',self.undo,nav=True).pack(side='bottom',fill='x',padx=12,pady=14)
        tk.Label(self.nav,text='HITMS  /  CCP',bg=NAV,fg='#aab8d4',font=('Segoe UI',10)).pack(side='bottom',pady=10)
        self.main=tk.Frame(self.shell,bg=BG); self.main.pack(side='left',fill='both',expand=True)
        self.show('Dashboard')
    def button(self,parent,text,cmd,nav=False,secondary=False):
        color=NAV if nav else ('#e5eaf8' if secondary else ACCENT); fg=WHITE if nav or not secondary else INK
        if ctk:
            return ctk.CTkButton(parent,text=text,command=cmd,fg_color=color,hover_color='#4869cf',text_color=fg,corner_radius=7,height=36,font=('Segoe UI',12))
        return tk.Button(parent,text=text,command=cmd,bg=color,fg=fg,activebackground='#cbd8ff',activeforeground=INK,relief='flat',bd=0,padx=12,pady=8,font=('Segoe UI',10,'bold'),cursor='hand2')
    def label(self,parent,text,size=11,bold=False,bg=BG,fg=INK,**kw):
        return tk.Label(parent,text=text,font=('Segoe UI',size,'bold' if bold else 'normal'),bg=bg,fg=fg,**kw)
    def show(self,page):
        self.page=page
        for w in self.main.winfo_children(): w.destroy()
        for p,b in self.navbuttons.items():
            if ctk: b.configure(fg_color='#3459ca' if p==page else NAV)
            else: b.configure(bg='#3459ca' if p==page else NAV)
        head=tk.Frame(self.main,bg=BG); head.pack(fill='x',padx=25,pady=(22,8))
        self.label(head,page,24,True).pack(side='left')
        self.button(head,'+ New task',self.form).pack(side='right')
        self.body=tk.Frame(self.main,bg=BG); self.body.pack(fill='both',expand=True,padx=25,pady=(6,12))
        self.label(self.main,self.m.last_event,10,fg=MUTED).pack(anchor='w',padx=25,pady=(0,12))
        {'Dashboard':self.dashboard,'Task Management':self.tasks,'Priority Queue':self.queue,'Completed History':self.history,'Visualizer':self.visualizer}[page]()
    def table(self,parent,columns,rows):
        frame=tk.Frame(parent,bg=WHITE); frame.pack(fill='both',expand=True,pady=8)
        tree=ttk.Treeview(frame,columns=[x[0] for x in columns],show='headings',selectmode='browse')
        for key,width in columns: tree.heading(key,text=key); tree.column(key,width=width,minwidth=40,stretch=True,anchor='w')
        for p,c in COLORS.items(): tree.tag_configure(p,foreground=c)
        for row in rows:
            tags=tuple(p for p in PRIORITIES if p in row)
            tree.insert('','end',values=row,tags=tags)
        scroll=ttk.Scrollbar(frame,orient='vertical',command=tree.yview); tree.configure(yscrollcommand=scroll.set)
        scroll.pack(side='right',fill='y'); tree.pack(side='left',fill='both',expand=True)
        return tree
    def dashboard(self):
        tasks=list(self.m.active); counts=[('Total',len(tasks)+self.m.history.size),('Pending',sum(t.status=='Pending' for t in tasks)),('In progress',sum(t.status=='In Progress' for t in tasks)),('Completed',self.m.history.size)]
        row=tk.Frame(self.body,bg=BG); row.pack(fill='x')
        for name,value in counts:
            card=tk.Frame(row,bg=WHITE,highlightbackground='#e1e6ef',highlightthickness=1); card.pack(side='left',fill='both',expand=True,padx=(0,8),ipady=8)
            self.label(card,name,11,bg=WHITE,fg=MUTED).pack(anchor='w',padx=14,pady=(8,0)); self.label(card,str(value),28,True,bg=WHITE).pack(anchor='w',padx=14)
        upcoming=sorted(tasks,key=lambda t:t.due)
        self.label(self.body,'Upcoming deadlines',15,True).pack(anchor='w',pady=(20,3))
        self.table(self.body,[('ID',55),('Task',230),('Priority',90),('Due date',110),('Status',105)],[(t.id,t.title,t.priority,t.due,t.status) for t in upcoming])
        nxt=self.m.peek_next(); self.label(self.body,'Next scheduled: '+(nxt.title if nxt else 'No pending tasks'),12,True,fg=ACCENT,wraplength=700,justify='left').pack(anchor='w',pady=5)
        self.button(self.body,'Start next task',self.start).pack(anchor='w',pady=4)
    def tasks(self):
        bar=tk.Frame(self.body,bg=BG); bar.pack(fill='x')
        tk.Entry(bar,textvariable=self.query,font=('Segoe UI',12),width=23).pack(side='left',ipady=6,padx=(0,8))
        for var,vals in [(self.priority,('All',)+PRIORITIES),(self.status,('All',)+STATUSES)]:
            ttk.Combobox(bar,textvariable=var,values=vals,width=11,state='readonly').pack(side='left',padx=(0,8))
        self.button(bar,'Search / Filter',lambda:self.show('Task Management')).pack(side='left')
        self.button(bar,'Reset',self.reset,secondary=True).pack(side='left',padx=5)
        rows=[(t.id,t.title,t.priority,t.due,t.status) for t in self.m.search(self.query.get(),self.priority.get(),self.status.get())]
        self.tree=self.table(self.body,[('ID',55),('Task',250),('Priority',95),('Due date',115),('Status',105)],rows)
        self.tree.bind('<Double-1>',lambda e:self.selected(self.form))
        actions=tk.Frame(self.body,bg=BG); actions.pack(fill='x')
        for text,fn in [('Edit selected',self.form),('Complete selected',self.m.complete),('Delete selected',self.delete)]:
            self.button(actions,text,lambda f=fn:self.selected(f),secondary=text!='Complete selected').pack(side='left',padx=(0,8))
    def reset(self): self.query.set(''); self.priority.set('All'); self.status.set('All'); self.show('Task Management')
    def selected(self,fn):
        sel=self.tree.selection()
        if not sel: messagebox.showinfo('Select task','Choose a task from the table.'); return
        tid=int(self.tree.item(sel[0],'values')[0]); self.perform(lambda:fn(tid),refresh=fn!=self.form)
    def delete(self,tid):
        if messagebox.askyesno('Delete task',f'Delete task #{tid}? You can undo this action.'): self.m.delete(tid)
    def perform(self,fn,refresh=True):
        try: fn()
        except (ValueError,OSError) as e: messagebox.showerror('TaskFlow',str(e)); return
        if refresh: self.show(self.page)
    def start(self):
        def action():
            if self.m.start_next() is None: messagebox.showinfo('Queue empty','No pending task to start.')
        self.perform(action)
    def undo(self):
        def action():
            if self.m.undo() is None: messagebox.showinfo('Undo','No actions to undo in this session.')
        self.perform(action)
    def queue(self):
        self.label(self.body,'FIFO within each priority. High is selected before Medium, then Low.',11,fg=MUTED).pack(anchor='w')
        rows=[]
        for p in PRIORITIES:
            ids=list(self.m.queues[p]);
            for i,tid in enumerate(ids):
                t=self.m.get(tid); position='Front / Rear' if len(ids)==1 else ('Front' if i==0 else ('Rear' if i==len(ids)-1 else str(i+1)))
                rows.append((p,position,t.id,t.title,t.due))
        self.table(self.body,[('Priority',95),('Position',110),('ID',55),('Task',230),('Due date',110)],rows)
        self.button(self.body,'Dequeue & start next',self.start).pack(anchor='w')
    def history(self):
        q=tk.StringVar(); row=tk.Frame(self.body,bg=BG); row.pack(fill='x')
        tk.Entry(row,textvariable=q,font=('Segoe UI',12)).pack(side='left',ipady=6)
        columns=[('ID',50),('Task',235),('Priority',90),('Completed at',170)]
        tree=self.table(self.body,columns,[(t.id,t.title,t.priority,t.completed.replace('T',' ')) for t in self.m.history])
        def filter_history():
            tree.delete(*tree.get_children())
            for t in self.m.history.search(q.get()): tree.insert('','end',values=(t.id,t.title,t.priority,t.completed.replace('T',' ')))
        self.button(row,'Search history',filter_history).pack(side='left',padx=8)
        self.label(self.body,'Traversal: head to tail in completion order.',11,fg=MUTED).pack(anchor='w')
    def visualizer(self):
        c=tk.Canvas(self.body,bg=WHITE,highlightthickness=0); yscroll=ttk.Scrollbar(self.body,orient='vertical',command=c.yview); xscroll=ttk.Scrollbar(self.body,orient='horizontal',command=c.xview)
        c.configure(yscrollcommand=yscroll.set,xscrollcommand=xscroll.set); yscroll.pack(side='right',fill='y'); xscroll.pack(side='bottom',fill='x'); c.pack(fill='both',expand=True)
        rows=[('ARRAY  |  size '+str(len(self.m.active))+' / capacity '+str(self.m.active.capacity),[f'{i}: #{t.id}' for i,t in enumerate(self.m.active)],'#3459ca')]
        rows += [(p.upper()+' QUEUE  |  front to rear',[f'#{i}' for i in self.m.queues[p]],COLORS[p]) for p in PRIORITIES]
        rows += [('LINKED LIST  |  head to tail',[f'#{t.id}' for t in self.m.history],'#18734f'),('UNDO STACK  |  top to bottom',[label for label,_ in self.m.undo_stack],'#7555a2')]
        maxw=700
        for i,(name,values,color) in enumerate(rows):
            y=18+i*89; c.create_text(18,y,anchor='nw',text=name,fill=INK,font=('Segoe UI',12,'bold'))
            for j,val in enumerate(values or ['Empty']):
                x=18+j*132; c.create_rectangle(x,y+28,x+111,y+62,fill=color,outline=''); c.create_text(x+55,y+45,text=val,fill=WHITE,font=('Segoe UI',10));
                if j<len(values)-1: c.create_line(x+112,y+45,x+130,y+45,arrow='last',fill=MUTED,width=2)
                maxw=max(maxw,x+140)
        c.configure(scrollregion=(0,0,maxw,565))
    def form(self,tid=None):
        t=self.m.get(tid) if tid is not None else None
        win=tk.Toplevel(self.root); win.title('Edit task' if t else 'New task'); win.geometry('480x500'); win.configure(bg=BG); win.transient(self.root); win.grab_set()
        fields=tk.Frame(win,bg=BG); fields.pack(fill='both',expand=True,padx=24,pady=16)
        title=tk.StringVar(value=t.title if t else ''); priority=tk.StringVar(value=t.priority if t else 'Medium'); due=tk.StringVar(value=t.due if t else (date.today()+timedelta(days=1)).isoformat()); status=tk.StringVar(value=t.status if t else 'Pending')
        for label,var,values in [('Title',title,None),('Priority',priority,PRIORITIES),('Due date (YYYY-MM-DD)',due,None),('Status',status,STATUSES if t else ('Pending',))]:
            self.label(fields,label,11,True).pack(anchor='w',pady=(6,3))
            if values: ttk.Combobox(fields,textvariable=var,values=values,state='readonly').pack(fill='x')
            else: tk.Entry(fields,textvariable=var,font=('Segoe UI',12)).pack(fill='x',ipady=5)
        self.label(fields,'Description',11,True).pack(anchor='w',pady=(9,3)); desc=tk.Text(fields,height=4,font=('Segoe UI',11)); desc.pack(fill='x'); desc.insert('1.0',t.description if t else '')
        def save():
            args=(title.get(),desc.get('1.0','end-1c'),priority.get(),due.get())
            try:
                if t: self.m.edit(tid,*args,status.get())
                else: self.m.add(*args)
            except (ValueError,OSError) as e: messagebox.showerror('Invalid task',str(e),parent=win); return
            win.destroy(); self.show(self.page)
        self.button(fields,'Save task',save).pack(anchor='e',pady=14)

def main():
    if ctk: ctk.set_appearance_mode('light'); root=ctk.CTk()
    else: root=tk.Tk()
    try: manager=TaskManager(Path(__file__).resolve().parent/'data'/'tasks.json')
    except (ValueError,OSError,KeyError,TypeError) as e:
        root.withdraw(); messagebox.showerror('Storage error',f'Could not load tasks. Existing file was not changed.\n{e}'); root.destroy(); return
    App(root,manager); root.mainloop()

if __name__=='__main__': main()
