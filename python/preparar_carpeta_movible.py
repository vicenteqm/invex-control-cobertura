"""Crea una carpeta lista para mover en el mismo equipo, sin cachés ni historial pesado."""
import json,shutil,subprocess,sys,zipfile,os,importlib.metadata as metadata
from datetime import datetime
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'.build-deps'))

def main():
    from crear_respaldo import create
    create(ROOT)
    archive=max((ROOT/'respaldos').glob('INVEX_Respaldo_*.zip'),key=lambda p:p.stat().st_mtime)
    destination=ROOT/'entrega/INVEX_Control_Cobertura'
    if destination.exists():raise ValueError('Ya existe la carpeta de entrega. No se sobrescribe para proteger tus datos.')
    destination.mkdir(parents=True)
    with zipfile.ZipFile(archive) as z:
        for item in z.infolist():
            relative=Path(*Path(item.filename).parts[1:]);target=destination/relative
            if not target.resolve().is_relative_to(destination.resolve()):raise ValueError('Ruta inválida en respaldo')
            if item.is_dir():target.mkdir(parents=True,exist_ok=True);continue
            target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(z.read(item))
            stamp=datetime(*item.date_time).timestamp();os.utime(target,(stamp,stamp))
    config_path=destination/'configuracion/config.local.json'
    config=json.loads(config_path.read_text(encoding='utf-8'));original=json.loads((ROOT/'configuracion/config.local.json').read_text(encoding='utf-8'))
    config['publish']=original.get('publish',True);config['maat_manual_login']=False
    config_path.write_text(json.dumps(config,ensure_ascii=False,indent=2),encoding='utf-8')
    # Bibliotecas que no vienen en el runtime instalado de este equipo.
    required={'requests','selenium','xlrd','urllib3','certifi','charset-normalizer','idna','trio','trio-websocket','websocket-client','attrs','outcome','sniffio','sortedcontainers','pysocks','typing-extensions','h11','wsproto','cffi','pycparser'}
    dep_root=(ROOT/'.build-deps').resolve();copied=0
    for distribution in metadata.distributions(path=[str(dep_root)]):
        name=distribution.metadata['Name'].lower().replace('_','-')
        if name not in required:continue
        for relative in distribution.files or []:
            source=Path(distribution.locate_file(relative)).resolve()
            if not source.is_relative_to(dep_root) or not source.is_file() or '__pycache__' in source.parts:continue
            target=destination/'.build-deps'/source.relative_to(dep_root);target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(source,target);copied+=1
    # Conserva el parentesco Git para poder publicar; solo un commit, sin 2.7 GB de historial.
    def git(*args):return subprocess.run(['git',*args],cwd=destination,check=True,capture_output=True,text=True)
    remote=subprocess.check_output(['git','remote','get-url','origin'],cwd=ROOT,text=True).strip()
    git('init');git('remote','add','origin',remote)
    git('fetch','--depth=1',ROOT.as_uri(),'main')
    git('branch','-M','main');git('reset','--mixed','FETCH_HEAD');git('config','branch.main.remote','origin');git('config','branch.main.merge','refs/heads/main')
    for key in ['user.name','user.email']:
        value=subprocess.run(['git','config',key],cwd=ROOT,capture_output=True,text=True).stdout.strip()
        if value:git('config',key,value)
    (destination/'LEEME_PRIMERO.txt').write_text(GUIDE,encoding='utf-8-sig')
    report={'carpeta':str(destination),'archivos':sum(1 for p in destination.rglob('*') if p.is_file()),
        'MB':round(sum(p.stat().st_size for p in destination.rglob('*') if p.is_file())/1048576,1),'dependencias_copiadas':copied}
    print(json.dumps(report,ensure_ascii=False))

GUIDE='''INVEX - CARPETA LISTA PARA MOVER

Mueve o copia TODA esta carpeta. Conserva juntos sus archivos y subcarpetas.
En esta misma computadora y usuario no necesitas recrear las rutas de Vicente.

USO:
1. CAMBIAR_CLAVE_MAAT.bat: cambia usuario/contraseña MAAT del proceso general.
   El acceso se guarda cifrado por Windows y lo usan asistencia MAAT y Records.
2. ACTUALIZAR_INVEX.bat: proceso completo y publicación GitHub.
   MAAT y Records ingresan automáticamente; Pandape conserva ingreso manual.
3. ACTUALIZAR_ASISTENCIAS.bat, ACTUALIZAR_BASE_TIENDAS.bat y
   ACTUALIZAR_HORAS_PRODUCTIVAS.bat: elegir una fuente nueva y publicar.
4. ADMINISTRAR_HORARIOS.bat: editar horarios y metas, guardar y publicar.
5. INVEX Registro Operativo.exe: misma aplicación, versión 2.1.
   Incluye Cargar nueva asistencia y Cambiar acceso MAAT. Cambiar su contraseña
   actualiza ese equipo. Para distribuir una clave nueva preconfigurada, vuelve
   a compilar el EXE desde este proyecto y comparte el archivo resultante.

FUENTES:
- datos/asistencias: Excel mensual de asistencias.
- datos/fuentes/base_tiendas: BASE_TIENDAS_ACTUAL.xlsx.
- datos/fuentes/bpi: colocar la BPI más reciente.
- datos/fuentes/horas_productivas: fuente de productividad.
- resultados/html_para_compartir: copias HTML generadas para compartir.

No borres .private (accesos cifrados), .git (publicación), .build-deps
(bibliotecas pequeñas), configuracion, python ni sitio.
Los ajustes de horarios están en configuracion/ajustes_horarios.local.json.
No se copian perfiles Edge, cachés ni compilaciones antiguas.

AL MOVER:
Cierra los procesos antes de mover la carpeta. Abre los BAT desde la ruta nueva.
Si hay una tarea programada, cambia su ruta al ACTUALIZAR_INVEX.bat nuevo.
Usa una sola copia como proyecto de trabajo para evitar actualizaciones duplicadas.
El EXE guarda sus datos en LOCALAPPDATA/INVEX/Seguimiento operativo y los conserva.

OTRA COMPUTADORA:
Instala Python, Git y Edge. Ejecuta CONFIGURAR_EQUIPO.bat, configura MAAT con
CAMBIAR_CLAVE_MAAT.bat y autoriza tu cuenta GitHub. Los accesos cifrados de otro
usuario Windows no se pueden reutilizar directamente. La contraseña no está
en texto plano; el EXE dificulta verla casualmente, no el análisis técnico.
Al cambiar de mes actualiza periodo y fuentes mensuales (asistencia/base/BPI).
El manifiesto del respaldo describe la copia original; esta carpeta se preparó
después con Git y configuración activa, por lo que no uses RESTAURAR_RESPALDO
para su funcionamiento habitual.
'''

if __name__=='__main__':main()
