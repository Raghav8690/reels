import ctypes as c
r=c.CDLL('librsvg-2.so.2')
a=c.CDLL('libcairo.so.2')
ptr=c.c_void_p
for lib,fn in [(r,'rsvg_handle_new_from_data'),(a,'cairo_image_surface_create'),(a,'cairo_create')]:
    getattr(lib,fn).restype=ptr
for file in ('openai','claude-color','gemini-color'):
    data=open('assets/'+file+'.svg','rb').read().replace(b'1em',b'320').replace(b'currentColor',b'#ffffff')
    h=ptr(r.rsvg_handle_new_from_data(data,len(data),None))
    surf=ptr(a.cairo_image_surface_create(0,320,320))
    cr=ptr(a.cairo_create(surf))
    assert r.rsvg_handle_render_cairo(h,cr)
    a.cairo_surface_write_to_png(surf,('assets/'+file+'.png').encode())
