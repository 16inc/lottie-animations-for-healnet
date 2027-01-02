"""arabic words as outlines: shaped by harfbuzz with SF Arabic (any weight), one svg path per letter, so every letter can move on its own"""
import sys,json; sys.path.insert(0,'/tmp/claude-0/s/795634908458/scratchpad/ar/py')
import uharfbuzz as hb
F='/tmp/claude-0/s/795634908458/scratchpad/ar/fonts/SF-Arabic.ttf'; blob=hb.Blob.from_file_path(F); face=hb.Face(blob)
def shape(text,wght=700,feat=None):
    f=hb.Font(face); f.set_variations({'wght':wght}); b=hb.Buffer(); b.add_str(text); b.guess_segment_properties(); b.direction='rtl' if any('\u0600'<=c<='\u06ff' for c in text) else 'ltr'; hb.shape(f,b,feat or {})
    x=0; out=[]
    for i,p in zip(b.glyph_infos,b.glyph_positions):
        s=[]
        fn=hb.DrawFuncs(); fn.set_move_to_func(lambda a,c,u:s.append(f'M{a:.1f} {-c:.1f}')); fn.set_line_to_func(lambda a,c,u:s.append(f'L{a:.1f} {-c:.1f}')); fn.set_quadratic_to_func(lambda a,c,d,e,u:s.append(f'Q{a:.1f} {-c:.1f} {d:.1f} {-e:.1f}')); fn.set_cubic_to_func(lambda a,c,d,e,g,h,u:s.append(f'C{a:.1f} {-c:.1f} {d:.1f} {-e:.1f} {g:.1f} {-h:.1f}')); fn.set_close_path_func(lambda u:s.append('Z'))
        f.draw_glyph(i.codepoint,fn,None); out.append(dict(g=f.glyph_to_string(i.codepoint),c=i.cluster,x=x+p.x_offset,y=-p.y_offset,d=''.join(s),w=p.x_advance)); x+=p.x_advance
    return dict(text=text,w=x,upm=face.upem,glyphs=out)
if __name__=='__main__':
    for w in ('حرب','جرّب','ألم','أمل','عمل','نقطة','٣','٢','١'): r=shape(w); print(w,r['w'],[(g['g'],g['c'],round(g['x']),round(g['y'])) for g in r['glyphs']])
