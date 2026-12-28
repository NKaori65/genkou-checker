from copy import deepcopy

from docx.enum.text import WD_COLOR_INDEX
from docx.oxml.ns import qn
from docx.text.run import Run

from genkou_checker.reader import text_elements


def split_runs(paragraph, points):
    for point in points:
        _split_at(paragraph, point)


def runs_between(paragraph, start, end):
    runs = []
    offset = 0
    for element, text in text_elements(paragraph):
        if offset < end and start < offset + len(text):
            run = _outer_run(element, paragraph)
            if run not in runs:
                runs.append(run)
        offset += len(text)
    return [Run(run, paragraph) for run in runs]


def mark_run(run, color):
    for element in run._r.iter(qn("w:t"), qn("w:tab")):
        target = Run(element.getparent(), run._parent)
        if target.font.highlight_color in (None, WD_COLOR_INDEX.AUTO):
            target.font.highlight_color = color


def _outer_run(element, paragraph):
    run = element.getparent()
    for ancestor in element.iterancestors():
        if ancestor is paragraph._p:
            break
        if ancestor.tag == qn("w:r"):
            run = ancestor
    return run


def _split_at(paragraph, point):
    offset = 0
    for element, text in text_elements(paragraph):
        if offset <= point < offset + len(text):
            run = _outer_run(element, paragraph)
            if run is element.getparent():
                _split_run(run, element, point - offset)
            return
        offset += len(text)


def _split_run(run, element, position):
    children = [c for c in run if c.tag != qn("w:rPr")]
    index = children.index(element)
    if index == 0 and position == 0:
        return
    moved = children[index:]
    if position:
        rest = deepcopy(element)
        _set_text(rest, element.text[position:])
        _set_text(element, element.text[:position])
        moved = [rest] + children[index + 1 :]
    new_run = run.makeelement(qn("w:r"))
    if run.find(qn("w:rPr")) is not None:
        new_run.append(deepcopy(run.find(qn("w:rPr"))))
    for child in moved:
        new_run.append(child)
    run.addnext(new_run)


def _set_text(element, text):
    element.text = text
    element.set(qn("xml:space"), "preserve")