from pathlib import Path
import tempfile
exec(compile(Path('scripts/replay.py').read_text().split('with tempfile.TemporaryDirectory()')[0], 'scripts/replay.py','exec'))
with tempfile.TemporaryDirectory() as tmp:
    p=Path(tmp)/'tmlr'
    with zipfile.ZipFile(release/'selectivestream-first-return-v9-tmlr.zip') as z:
        z.extractall(p)
    for script in ['population','decisions','optimal_rule','check','adaptation','figure','figure_optimal']:
        run(p/'analysis',script+'.py')
    run(p/'study','figure_sensitivity.py')
    for f in [*(src/'analysis').glob('*.json'),*(src/'paper').glob('*.pdf')]:
        if f.name!='manuscript.pdf': check(sha(f)==sha(p/f.relative_to(src)),f.name)
    job=subprocess.run([Path.home()/'AppData/Local/Programs/tectonic/tectonic.exe','--only-cached','manuscript.tex'],cwd=p/'paper',capture_output=True)
    (ev/'tectonic.log').write_bytes(str(job.returncode).encode()+job.stdout+job.stderr)
    job.check_returncode()
    run(p/'paper',src/'review/pdf_export.py','manuscript.pdf')
    check(sha(p/'paper/manuscript.pdf')==sha(src/'paper/manuscript.pdf'),'PDF parity')
check(snapshot()==expected,'original files unchanged')
