"""DCW render-only projection for Automated Cues. No injected data enters the store."""
import copy
from pathlib import Path
from fgf_automated_payload import validate_fields

VERSION=1

def attach(app):
    if hasattr(app, '_fgf_live_overlay'): return
    app._fgf_live_overlay = None
    app._fgf_pending_overlay = None
    select = app.select_card
    def select_manual(card_id, *args, **kwargs):
        app._fgf_live_overlay = None
        return select(card_id, *args, **kwargs)
    app.select_card = select_manual
    def project(card):
        overlay=app._fgf_pending_overlay or app._fgf_live_overlay
        if not overlay: return card
        path, ident, fields=overlay
        if app.store.path.resolve()!=path or card.get('id')!=ident:
            if app._fgf_pending_overlay is None: app._fgf_live_overlay=None
            return card
        out=copy.deepcopy(card)
        out.setdefault('fields',{}).update(fields)
        out['qr_empty_behavior']='claim'
        return out
    # Keep the original dual-side redraw pipeline and its geometry projections.
    # Only replace the card passed into the two final paint functions.
    for name in ('draw_qr_data','draw_source_analyzer'):
        original=getattr(app,name)
        def draw(card, *args, _original=original, **kwargs):
            return _original(project(card), *args, **kwargs)
        setattr(app,name,draw)

def apply(app, payload, switch):
    fields=validate_fields(payload.get('automated'))
    path=Path(payload['path']).expanduser().resolve()
    ident=str(payload['card_id'])
    display=payload.get('display','keep')
    if display not in ('keep','qr-data','full-data'): raise ValueError('Invalid display mode')
    # Existing bridge validates saved path, collection type, and exact ID.
    # On repeat highlights in the same template, avoid reloading/re-saving the store.
    app._fgf_pending_overlay=(path,ident,fields)
    try:
        if app.store.path.resolve()!=path or app.store.active_card().get('id')!=ident:
            switch(app,payload)
        card=app.store.active_card()
        if card.get('id')!=ident or card.get('type')!='source_analyzer':
            raise ValueError('Automated template must be a source-analyzer card')
        app._fgf_live_overlay=app._fgf_pending_overlay
        app._fgf_pending_overlay=None
        app.qr_cache_key=None
        app.qr_photo=None
        if display!='keep' and bool(app.live_qr_data_var.get())!=(display=='qr-data'):
            app.set_live_qr_data(display=='qr-data')
        else:
            app.redraw_output()
    except Exception:
        app._fgf_pending_overlay=None
        app._fgf_live_overlay=None
        app.redraw_output()
        raise
    app.status_var.set('FGF Automated Cue · live data only · '+fields['claim'][:65])
