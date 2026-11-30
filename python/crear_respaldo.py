"""Respaldo esencial INVEX con fuentes internas y verificación SHA-256."""
import hashlib,json,re,subprocess,zipfile
from pathlib import Path
from datetime import datetime
ROOT=Path(__file__).resolve().parents[1]

def create(root=ROOT):
    from cobertura_actual import local_now
    from procesar_cobertura import latest
    now=local_now();name='INVEX_Respaldo_'+now.strftime('%Y-%m-%d_%H%M')
    out=root/'respaldos';out.mkdir(exist_ok=True);target=out/(name+'.zip')
    files={}
    def add(path,arc=None):
        path=Path(path)
        if path.is_file() and not path.name.startswith('~$'):files[arc or path.relative_to(root).as_posix()]=path
    def tree(folder):
        for p in (root/folder).rglob('*'):
            if '__pycache__' not in p.parts and p.suffix not in ('.pyc','.tmp'):add(p)
    for folder in ['python','sitio','documentacion','pruebas','.github']:tree(folder)
    for pattern in ['*.bat','requirements*.txt','README.md','.gitignore']:
        for p in root.glob(pattern):add(p)
    add(root/'INVEX Registro Operativo.exe');add(root/'INVEX_ACTUALIZADO.html')
    for filename in ['config.local.json','ajustes_horarios.local.json']:
        add(root/'configuracion'/filename)
    for name_access in ['maat.json','pandape.json']:add(root/'.private'/name_access)
    for folder in ['datos/fuentes','datos/asistencias','datos/historico']:tree(folder)
    for pattern in ['asistencia_maat_*.csv','analisis_actual.json']:
        for p in (root/'datos').glob(pattern):add(p)
    details=sorted((root/'datos').glob('Detalle_promotores_*.xlsx'),key=lambda p:p.stat().st_mtime)
    if details:add(details[-1])
    add(root/'datos/pandape/Reporte_Pandape_actual.xlsx')
    # Solo la última descarga de Records de cada mes, no cientos de ejecuciones.
    records={}
    for p in (root/'datos/descargas/records').rglob('records_report_*.csv'):
        match=re.search(r'records_report_(\d{6})\d{2}_',p.name)
        if match:
            key=match[1]
            if key not in records or p.stat().st_mtime>records[key].stat().st_mtime:records[key]=p
    for p in records.values():add(p);add(p.parent/'Records_corregido.csv')
    for name_log in ['ultimo-proceso.json','publicacion.json','enlace-html.txt']:
        add(root/'registros'/name_log)
    config=json.loads((root/'configuracion/config.local.json').read_text(encoding='utf-8'))
    original=dict(config)
    for key,pattern,arc in [
        ('attendance_folder',config.get('attendance_pattern','ASISTENCIA*.xlsx'),'datos/asistencias'),
        ('base_folder',config.get('base_pattern','*BASE*TIENDAS*.xlsx'),'datos/fuentes/base_tiendas'),
        ('productive_hours_folder',config.get('productive_hours_pattern','*.xlsx'),'datos/fuentes/horas_productivas')]:
        folder=Path(config[key]);folder=folder if folder.is_absolute() else root/folder
        selected=latest(folder,pattern);add(selected,arc+'/'+selected.name);config[key]=arc
    config['base_source_file']='datos/fuentes/base_tiendas/BASE_TIENDAS_ACTUAL.xlsx'
    linked=Path(original.get('base_source_file',''))
    if linked.is_file():add(linked,config['base_source_file'])
    config['html_output_folder']='resultados/html_para_compartir'
    config['publish']=False
    remote=subprocess.check_output(['git','remote','get-url','origin'],cwd=root,text=True).strip()
    from publicar_github import repository_from_remote
    repository_from_remote(remote) # Rechaza URLs que contienen tokens.
    extras={
        'configuracion/config.local.json':json.dumps(config,ensure_ascii=False,indent=2).encode(),
        'configuracion/config.equipo_original.json':json.dumps(original,ensure_ascii=False,indent=2).encode(),
        'REPOSITORIO.txt':(remote+'\n').encode(),
        'LEEME_RESTAURAR.txt':GUIDE.encode('utf-8-sig'),
        'RESTAURAR_RESPALDO.py':RESTORE.encode('utf-8'),
        'RESTAURAR_RESPALDO.bat':LAUNCH.encode('utf-8'),
    }
    compile(RESTORE,'RESTAURAR_RESPALDO.py','exec')
    # Conserva los datos propios del ejecutable, sin perfiles/cachés del navegador.
    from operativo_portable import local_folder
    app=local_folder()
    if app.exists():
        for pattern in ['config.json','ultimo-corte.json','fuentes/*.xlsx','.private/maat.json','.private/pandape.json','datos/asistencia_maat_*.csv','datos/ASISTENCIA_INVEX_*.xlsx','datos/ASISTENCIA_INVEX_*.fuente.json']:
            for p in app.glob(pattern):add(p,'datos_equipo/Registro Operativo/'+p.relative_to(app).as_posix())
    manifest=[];temporary=target.with_suffix('.tmp.zip')
    try:
        with zipfile.ZipFile(temporary,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
            for arc,path in sorted(files.items()):
                if arc in extras:continue
                payload=path.read_bytes()
                info=zipfile.ZipInfo(name+'/'+arc,datetime.fromtimestamp(path.stat().st_mtime).timetuple()[:6])
                info.compress_type=zipfile.ZIP_DEFLATED
                z.writestr(info,payload)
                manifest.append({'archivo':arc,'bytes':len(payload),'sha256':hashlib.sha256(payload).hexdigest()})
            for arc,payload in extras.items():
                z.writestr(name+'/'+arc,payload);manifest.append({'archivo':arc,'bytes':len(payload),'sha256':hashlib.sha256(payload).hexdigest()})
            z.writestr(name+'/MANIFIESTO_SHA256.json',json.dumps({'fecha':now.isoformat(),'archivos':manifest},ensure_ascii=False,indent=2))
        with zipfile.ZipFile(temporary) as z:
            if z.testzip():raise ValueError('El ZIP no pasó la comprobación CRC')
            for item in manifest:
                if hashlib.sha256(z.read(name+'/'+item['archivo'])).hexdigest()!=item['sha256']:raise ValueError('Error de integridad')
        temporary.replace(target)
    finally:temporary.unlink(missing_ok=True)
    print(json.dumps({'respaldo':str(target),'archivos':len(manifest),'megabytes':round(target.stat().st_size/1048576,1),'integridad':'CRC y SHA-256 correctos'},ensure_ascii=False))

GUIDE='''RESPALDO ESENCIAL - CONTROL DE COBERTURA INVEX

1. Copia este ZIP completo a tu memoria. Para usarlo, extraelo a una carpeta
   del disco local, por ejemplo Documentos/INVEX. No ejecutes desde dentro del ZIP.
2. INVEX_ACTUALIZADO.html permite consultar el corte respaldado sin Internet.
3. INVEX Registro Operativo.exe es el ejecutable privado actual para compartir.
   Funciona con Windows 10/11 x64 y Edge; no requiere Python ni Git.
4. Para restaurar el proyecto completo: instala Python 3.10 o posterior, Git y
   Edge; ejecuta CONFIGURAR_EQUIPO.bat (instala dependencias con Internet).
   Luego ejecuta RESTAURAR_RESPALDO.bat y sigue sus indicaciones.
5. Las rutas del respaldo apuntan a las carpetas internas. La publicacion esta
   desactivada inicialmente para evitar ejecutar/publicar por accidente.
   Cuando Git este autorizado, habilita publish en configuracion/config.local.json.
6. Usa ACTUALIZAR_INVEX.bat para el flujo completo; los otros ACTUALIZAR_*.bat
   permiten cargar archivos nuevos. ADMINISTRAR_HORARIOS.bat conserva los ajustes
   locales respaldados. No se modifican los Excel al editar horarios.
7. Para volver a compilar el EXE: instala PyInstaller en .venv y ejecuta:
   .venv\\Scripts\\python.exe -m pip install pyinstaller
   .venv\\Scripts\\python.exe python/construir_operativo.py --dependencias .venv/Lib/site-packages
8. La programacion de Windows no se transfiere automaticamente. Puedes volver
   a crearla con python/programar_actualizacion.ps1 revisando sus parametros.

INCLUIDO: codigo, sitio y cortes historicos disponibles; pruebas; documentos;
lanzadores BAT; EXE actual; configuracion y ajustes; Excel de asistencia/base/
productividad/BPI; ultimos Records por mes; concentrados MAAT; accesos cifrados.
Si existian datos locales del EXE, se incluyen en datos_equipo/Registro Operativo.
El repositorio queda identificado en REPOSITORIO.txt; no incluye su historial Git.
EXCLUIDO: compilaciones, dependencias reinstalables, sesiones de Edge, caches,
descargas repetidas, registros de prueba y otros proyectos de esta carpeta.

ACCESOS: Windows cifra las credenciales para cada usuario. En otra computadora,
el restaurador pedira los accesos de servicio para volver a guardarlos cifrados.
GitHub requiere iniciar sesion con tu cuenta; no se incluye su token.
Pandape puede requerir ingreso manual en Edge. No se transfiere la sesion.
Al cambiar de mes, actualiza periodo, asistencia, base y BPI del mes correspondiente.

Este respaldo contiene datos de personal y un EXE con accesos de servicio.
Guardalo como respaldo privado. MANIFIESTO_SHA256.json permite verificarlo.
'''

LAUNCH='''@echo off
setlocal
cd /d "%~dp0"
if exist ".venv\\Scripts\\python.exe" (
  ".venv\\Scripts\\python.exe" -X utf8 RESTAURAR_RESPALDO.py
) else (
  py -3 -X utf8 RESTAURAR_RESPALDO.py
)
pause
'''

RESTORE='''import sys,json,hashlib,subprocess,getpass,shutil,os
from pathlib import Path
root=Path(__file__).resolve().parent
sys.path[:0]=[str(root/'python'),str(root/'.build-deps')]
from secretos_locales import read_credentials,save_credentials
manifest=json.loads((root/'MANIFIESTO_SHA256.json').read_text(encoding='utf-8'))
print('Comprobando archivos del respaldo...')
for item in manifest['archivos']:
    p=root/item['archivo']
    if not p.exists() or hashlib.sha256(p.read_bytes()).hexdigest()!=item['sha256']:
        raise SystemExit('Archivo modificado o faltante: '+item['archivo']+'. Extrae nuevamente el ZIP original antes de restaurar.')
print('Integridad correcta. No se publicara ni descargara informacion.')
if input('Preparar este respaldo para usarlo en este equipo? [s/N]: ').strip().lower()!='s':raise SystemExit()
for name in ['registros','resultados/horas_productivas','datos/descargas/records','resultados/html_para_compartir']:(root/name).mkdir(parents=True,exist_ok=True)
for system in ['maat','pandape']:
    path=root/'.private'/(system+'.json')
    try:read_credentials(path);print(system+': acceso local disponible')
    except Exception:
        print('Introduce el acceso de '+system+' para este usuario de Windows.')
        user=input('Usuario/correo: ').strip();password=getpass.getpass('Contrasena: ')
        if not user or not password:raise SystemExit('Acceso incompleto; vuelve a restaurar desde el ZIP.')
        save_credentials(path,user,password)
if not (root/'.git').exists():
    subprocess.run(['git','init'],cwd=root,check=True)
    subprocess.run(['git','branch','-M','main'],cwd=root,check=True)
    remote=(root/'REPOSITORIO.txt').read_text().strip()
    subprocess.run(['git','remote','add','origin',remote],cwd=root,check=True)
    subprocess.run(['git','fetch','origin','main'],cwd=root,check=True)
    subprocess.run(['git','reset','--mixed','origin/main'],cwd=root,check=True)
app_source=root/'datos_equipo/Registro Operativo'
if app_source.exists() and input('Restaurar tambien los datos guardados del EXE? [s/N]: ').strip().lower()=='s':
    app=Path(os.environ['LOCALAPPDATA'])/'INVEX/Seguimiento operativo'
    if app.exists():raise SystemExit('Ya existen datos locales del EXE. Se conservan; no se sobrescriben.')
    shutil.copytree(app_source,app)
    (app/'.private').mkdir(exist_ok=True)
    for system in ['maat','pandape']:shutil.copy2(root/'.private'/(system+'.json'),app/'.private'/(system+'.json'))
print('Preparado. Autoriza GitHub y activa publish si deseas publicar. Usa ACTUALIZAR_INVEX.bat.')
'''

if __name__=='__main__':
    import sys,msvcrt
    sys.path.insert(0,str(ROOT/'.build-deps'))
    with (ROOT/'registros/proceso.lock').open('a+b') as lock:
        lock.seek(0);lock.write(b'0');lock.flush();lock.seek(0)
        try:msvcrt.locking(lock.fileno(),msvcrt.LK_NBLCK,1)
        except OSError:raise SystemExit('Hay una actualizacion en curso. Espera a que termine para crear el respaldo.')
        try:create()
        finally:lock.seek(0);msvcrt.locking(lock.fileno(),msvcrt.LK_UNLCK,1)
