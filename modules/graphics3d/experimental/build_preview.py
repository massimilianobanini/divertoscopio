"""Build an optional offline preview from a fixed public source list.
No external dependencies. Output must be outside the tracked source tree.
The portable file contains bytes up front; execution remains opt-in.
"""
from pathlib import Path
import argparse,json
HERE=Path(__file__).resolve().parent
SOURCES=['../src/state.js','../assets/3d/library.js','../src/renderer.js','../src/software.js','examples.js','hex57.js','anatomy.js','morph.js','rig.js','indexed.js','garments.js','materials.js','wardrobe54.js','quadruped.js','combat.js','terrain45.js','terrain_lab45.js','locomotion.js','supports53.js','support_lab53.js','animation55.js','cache56.js','gpu56.js','cache_lab56.js','vegetation.js','vegetation_lab.js','architecture.js','architecture_lab.js']
def build():
    html=(HERE/'index.html').read_text(encoding='utf-8');css=(HERE/'preview.css').read_text(encoding='utf-8');js=(HERE/'preview.js').read_text(encoding='utf-8')
    if '</script' in js.lower() or '</style' in css.lower():raise ValueError('Unsafe markup boundary')
    sources={p:(HERE/p).read_text(encoding='utf-8') for p in SOURCES}
    packed=json.dumps(sources,ensure_ascii=True,separators=(',',':')).replace('<','\\u003c')
    html=html.replace("script-src 'self'; style-src 'self'", "script-src 'unsafe-inline'; style-src 'unsafe-inline'")
    html=html.replace('<link rel="stylesheet" href="preview.css"><script defer src="preview.js"></script>', '<style>'+css+'</style>')
    html=html.replace('</body>', '<script>Object.defineProperty(window,"PreviewBundledSources",{value:Object.freeze('+packed+'),writable:false});\n'+js+'\n</script></body>')
    return html
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('output',type=Path);args=p.parse_args();out=args.output.resolve()
    if HERE.parents[2] in out.parents:raise SystemExit('Choose an output outside the repository')
    out.write_text(build(),encoding='utf-8');print(out,out.stat().st_size)
