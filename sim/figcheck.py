"""Overlap guard for figures: call check(fig) before saving. Returns a list of problems:
text touching text (with a gap of PAD pixels), a drawn line running through a label, or text off the page.
A figure with any problem must not be saved (user, 10 Dec 2026: no crushed elements)."""
import numpy as np
import matplotlib.text as mtext
import matplotlib.lines as mlines

PAD = 3          # pixels of clear space required around every label


def _texts(fig):
    hidden = set()                                   # tick labels beyond the axis limits are never drawn
    for ax in fig.axes:
        for axis, lim in ((ax.xaxis, ax.get_xlim()), (ax.yaxis, ax.get_ylim())):
            lo, hi = min(lim), max(lim)
            for tk, loc in zip(axis.get_major_ticks(), axis.get_majorticklocs()):
                if not (lo - 1e-9 <= loc <= hi + 1e-9):
                    hidden.update((tk.label1, tk.label2))
    return [t for t in fig.findobj(mtext.Text)
            if t not in hidden and t.get_visible() and t.get_text().strip() and t.get_alpha() != 0]


def check(fig):
    fig.canvas.draw()
    r = fig.canvas.get_renderer()
    texts = _texts(fig)
    boxes = [t.get_window_extent(r) for t in texts]
    W, H = fig.bbox.width, fig.bbox.height
    probs = []
    for t, b in zip(texts, boxes):
        if b.x0 < 0 or b.y0 < 0 or b.x1 > W or b.y1 > H:
            probs.append(f"off the page: {t.get_text()!r}")
    for i in range(len(boxes)):
        for j in range(i + 1, len(boxes)):
            if boxes[i].padded(PAD / 2).overlaps(boxes[j].padded(PAD / 2)):
                probs.append(f"text touches text: {texts[i].get_text()!r} / {texts[j].get_text()!r}")
    ticks = set()
    for ax in fig.axes:
        ticks.update(ax.xaxis.get_ticklines(minor=True) + ax.xaxis.get_ticklines())
        ticks.update(ax.yaxis.get_ticklines(minor=True) + ax.yaxis.get_ticklines())
    for ln in fig.findobj(mlines.Line2D):
        if ln in ticks or not ln.get_visible() or ln.get_linestyle() in ("None", "none", "") and ln.get_marker() in ("None", "none", "", None):
            continue
        xy = np.asarray(ln.get_xydata(), float)
        if len(xy) == 0 or not np.isfinite(xy).any():
            continue
        pts = ln.get_transform().transform(xy)
        if len(pts) > 1:                                  # densify segments so a line crossing a label is caught
            k = np.linspace(0, 1, 12)[:, None, None]
            pts = (pts[:-1][None] * (1 - k) + pts[1:][None] * k).reshape(-1, 2)
        pts = pts[np.isfinite(pts).all(1)]
        ax = ln.axes
        if ax is not None and ln.get_clip_on() and len(pts):
            b = ax.bbox
            pts = pts[(pts[:, 0] >= b.x0) & (pts[:, 0] <= b.x1) & (pts[:, 1] >= b.y0) & (pts[:, 1] <= b.y1)]
        cp = ln.get_clip_path()
        if cp is not None and len(pts):
            pts = pts[cp.get_fully_transformed_path().contains_points(pts)]
        for t, b in zip(texts, boxes):
            if len(pts) and b.shrunk(0.98, 0.9).count_contains(pts) > 0:
                probs.append(f"line runs through label {t.get_text()!r}")
    return sorted(set(probs))


if __name__ == "__main__":                                # self-check on a known-bad and a known-good figure
    import matplotlib; matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(); ax.plot([0, 1], [0, 1]); ax.text(0.5, 0.5, "on the line"); ax.text(0.5, 0.52, "on top")
    bad = check(fig); assert any("text touches" in p for p in bad) and any("line runs" in p for p in bad), bad
    fig, ax = plt.subplots(); ax.plot([0, 1], [0, 0]); ax.text(0.1, 0.8, "clear label", transform=ax.transAxes)
    good = check(fig); assert not good, good
    print("figcheck self-check ok")
