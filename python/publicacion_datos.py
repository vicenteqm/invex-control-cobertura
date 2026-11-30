"""Publica agregados sobre el último remoto, sin alterar el índice del usuario."""
import json,subprocess,tempfile
from pathlib import Path
from datetime import datetime,timezone

ALLOWED={'sitio/data.js','sitio/operacion-data.js','INVEX_ACTUALIZADO.html','INVEX_ACTUALIZADO.zip'}

def version(payload):
    data=json.loads(payload.decode('utf-8-sig').split('=',1)[1].strip().removesuffix(';'))
    times=[]
    for key in ('updatedAt','scheduleAdjustedAt'):
        if data.get(key):
            stamp=datetime.fromisoformat(data[key].replace('Z','+00:00'))
            times.append(stamp.replace(tzinfo=timezone.utc) if stamp.tzinfo is None else stamp.astimezone(timezone.utc))
    return data.get('period',''),max(times,default=datetime.min.replace(tzinfo=timezone.utc))

def publish_files(root,files):
    root=Path(root).resolve()
    if not set(files)<=ALLOWED:raise ValueError('Archivo fuera de la lista de datos públicos')
    snapshot={name:(root/name).read_bytes() for name in files}
    def git(*args,cwd=root,check=True):
        result=subprocess.run(['git',*args],cwd=cwd,capture_output=True,text=True,encoding='utf-8',errors='replace')
        if check and result.returncode:raise RuntimeError('Git no completó '+args[0]+': '+result.stderr.strip())
        return result
    logs=root/'registros';logs.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='publicacion_',dir=logs) as temporary:
        stage=Path(temporary).resolve()/'checkout'
        if not stage.is_relative_to(logs.resolve()):raise ValueError('Ruta temporal fuera de registros')
        added=False
        try:
            for attempt in range(3):
                git('fetch','origin','main')
                parent=git('rev-parse','origin/main').stdout.strip()
                if not added:
                    git('worktree','add','--detach',str(stage),parent);added=True
                else:git('reset','--hard',parent,cwd=stage) # Solo el checkout temporal creado arriba.
                if 'sitio/data.js' in snapshot and (stage/'sitio/data.js').exists():
                    if version((stage/'sitio/data.js').read_bytes())>version(snapshot['sitio/data.js']):
                        raise ValueError('GitHub ya tiene un corte más reciente. Vuelve a recalcular para evitar publicar datos anteriores.')
                for name,payload in snapshot.items():
                    path=stage/name;path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(payload)
                git('add','--',*files,cwd=stage)
                diff=git('diff','--cached','--quiet',cwd=stage,check=False)
                if diff.returncode==0:return parent
                if diff.returncode!=1:raise RuntimeError('No se pudo comprobar el paquete de publicación')
                git('commit','-m','Actualizar cobertura INVEX','--only','--',*files,cwd=stage)
                commit=git('rev-parse','HEAD',cwd=stage).stdout.strip()
                pushed=git('push','origin','HEAD:main',cwd=stage,check=False)
                if pushed.returncode==0:
                    print('Datos publicados en GitHub: '+commit[:8],flush=True);return commit
                error=(pushed.stderr+pushed.stdout).lower()
                if not any(word in error for word in ('[rejected]','fetch first','non-fast-forward')):
                    raise RuntimeError('GitHub no aceptó la publicación: '+pushed.stderr.strip())
            raise RuntimeError('GitHub cambió durante tres intentos; los datos locales se conservan. Reintenta publicar.')
        finally:
            if added:git('worktree','remove','--force',str(stage),check=False)
