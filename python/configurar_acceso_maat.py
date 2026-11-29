"""Entrada local enmascarada; no imprime ni registra credenciales."""
from pathlib import Path
import sys,json
import tkinter as tk
from tkinter import ttk,messagebox
from secretos_locales import read_credentials,save_credentials

ROOT=Path(__file__).resolve().parents[1]

def open_dialog(root=ROOT,parent=None,on_saved=None,marker=None):
    w=tk.Toplevel(parent) if parent else tk.Tk();w.title('INVEX · Actualizar acceso MAAT');w.geometry('520x300');w.resizable(False,False)
    box=ttk.Frame(w,padding=20);box.pack(fill='both',expand=True)
    ttk.Label(box,text='Nuevo acceso MAAT',font=('Calibri',17,'bold')).pack(anchor='w')
    ttk.Label(box,text='La contraseña se guardará cifrada en este equipo. No se mostrará en el chat.',wraplength=470).pack(anchor='w',pady=8)
    user=tk.StringVar();password=tk.StringVar();confirmation=tk.StringVar()
    try:user.set(read_credentials(root/'.private/maat.json')[0])
    except Exception:pass
    for label,var,mask in [('Usuario / correo',user,False),('Nueva contraseña',password,True),('Confirmar contraseña',confirmation,True)]:
        row=ttk.Frame(box);row.pack(fill='x',pady=4)
        ttk.Label(row,text=label,width=22).pack(side='left')
        ttk.Entry(row,textvariable=var,show='*' if mask else '').pack(side='left',fill='x',expand=True)
    def save():
        if not user.get().strip() or not password.get():messagebox.showerror('INVEX','Completa el usuario y la contraseña.',parent=w);return
        if password.get()!=confirmation.get():messagebox.showerror('INVEX','Las contraseñas no coinciden.',parent=w);return
        save_credentials(root/'.private/maat.json',user.get().strip(),password.get())
        config_path=root/'config.json' if (root/'config.json').exists() else root/'configuracion/config.local.json'
        if config_path.exists():
            config=json.loads(config_path.read_text(encoding='utf-8'));config['maat_manual_login']=False
            if config_path.name=='config.json':config['maat_automatic']=True
            tmp=config_path.with_suffix('.tmp');tmp.write_text(json.dumps(config,ensure_ascii=False,indent=2),encoding='utf-8');tmp.replace(config_path)
        if marker:
            (root/'registros').mkdir(exist_ok=True);(root/'registros'/marker).write_text(json.dumps({'saved':True}),encoding='utf-8')
        if on_saved:on_saved()
        password.set('');confirmation.set('');w.destroy()
    ttk.Button(box,text='Guardar acceso cifrado',command=save).pack(pady=12)
    if not parent:w.mainloop()
    return w

def main():open_dialog(marker=sys.argv[1] if len(sys.argv)>1 else None)

if __name__=='__main__':main()
