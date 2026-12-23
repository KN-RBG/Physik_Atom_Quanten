import tkinter as tk,runpy
from pathlib import Path
orig=tk.Tk;opened=[]
def make(*args,**kw):
 root=orig(*args,**kw)
 def check():
  assert root.winfo_viewable() and 'Schrödinger' in root.title();opened.append(True);root.destroy()
 root.after(2000,check);return root
tk.Tk=make;runpy.run_path(str(Path(__file__).resolve().parents[1]/'wasserstoff_schroedinger.py'),run_name='__main__');assert opened==[True]
print('OK actual direct __main__ with visible Tk window')
