"""Flag live SVG labels crossing detailed marks. Review the flags visually.

Run in a trusted local project only. Uses Chrome via playwright, Pillow and numpy.
"""
from pathlib import Path
import argparse, io, json
from playwright.sync_api import sync_playwright
from PIL import Image
import numpy as np


def inspect(page, path):
    page.goto(path.resolve().as_uri())
    labels = page.evaluate('''async () => {
        const svg=document.documentElement;
        const box=svg.viewBox.baseVal;
        const k=1800/box.width;
        svg.style.width="1800px";
        svg.style.height=(box.height*k)+"px";
        await document.fonts.ready;
        const labels=Array.from(svg.querySelectorAll("text"));
        const out=labels.map(t=>{
            const b=t.getBoundingClientRect();
            return [t.textContent,b.left,b.top,b.right,b.bottom,getComputedStyle(t).fill]
        });
        labels.forEach(t=>t.style.visibility="hidden");
        return out
    }''')
    image=np.array(Image.open(io.BytesIO(page.screenshot(full_page=True))).convert('L'))
    hits=[]
    for text,x,y,X,Y,color in labels:
        h=Y-y
        patch=image[max(0,round(y+h*.16)):round(Y-h*.16),max(0,round(x+1)):round(X-1)]
        if not patch.size or not color.startswith('rgb('):
            continue
        light=sum(map(int,color[4:-1].split(',')))/3>170
        clash=(patch>190) if light else (patch<170)
        area=float(clash.mean())
        if area>.025:
            hits.append(dict(label=text, background=round(area,3),x=round(x),y=round(y)))
    return hits


if __name__ == '__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('svg',type=Path,nargs='+')
    args=parser.parse_args()
    with sync_playwright() as p:
        browser=p.chromium.launch(channel='chrome',headless=True)
        page=browser.new_page(viewport=dict(width=1850,height=1200))
        print(json.dumps({f.name:inspect(page,f) for f in args.svg},ensure_ascii=False,indent=2))
        browser.close()
