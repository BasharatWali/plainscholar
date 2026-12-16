#!/usr/bin/env python3
"""Compare a rewrite with its original and report facts that were lost or changed.

usage: compare.py BEFORE AFTER

LOST   in the original but nowhere in the rewrite
NEW    in the rewrite but nowhere in the original
NOTE   may be fine; read both versions and decide

Checks numbers, citations, quotations, links and code. For .tex files it also
checks the preamble, title, labels, references, math, tables, drawings and the
bibliography. The notes point at claims that may have grown: lost hedges, results
moved to the present tense, new recommendations, lost quantities and lost "we".
It can't tell whether a sentence still means the same thing.
Exit code is 1 when something is LOST or NEW.
"""
import re
import sys
from collections import Counter

HEDGES = r"\b(?:may|might|could|perhaps|possibl[ey]|probabl[ey]|likely|suggest\w*|appear\w*|seem\w*|about|approximately|only)\b"
CAUSAL = r"\b(?:caus(?:e|es|ed|ing)|prov(?:e|es|ed)|because of|leads? to|led to|due to|results? in|resulted in)\b"
ADVICE = r"\b(?:should|must|recommend\w*|needs? to|ought to)\b"
LIMITS = r"\b(?:some|(?<!the )most|many|few|in (?:our|this|the) (?:sample|study|data|dataset|cohort|case)|on average|under (?:these|this)|for these)\b"
PERSON = r"\b(?:[Ww]e|[Oo]urs?|[Uu]s|I|[Mm]y)\b"
RESULT_VERBS = r"increas|reduc|improv|decreas|achiev|outperform|caus|affect|predict|reach|produc|provid|requir|lower|rais"
AUTHOR_YEAR = r"([A-Z][\w'-]+)(?: et al\.?|(?:,? (?:and|&) [A-Z][\w'-]+)+)?,? \(?((?:19|20)\d\d[a-z]?)\b\)?"
BRACKET = r"\[(\d+(?:\s*[,\u2013-]\s*\d+)*)\](?!\()"
DRAWN = r"tikzpicture|tabularx?|array|lstlisting|verbatim|minted|algorithmic"
MATH = r"equation|align|gather|multline|eqnarray|displaymath"


def squash(text):
    return " ".join(text.split())


def short(text):
    text = squash(text)
    return text if len(text) <= 100 else text[:97] + "..."


def environments(text, names):
    pattern = r"\\begin\{((?:" + names + r")\*?)\}(.*?)\\end\{\1\}"
    return [squash(m.group(0)) for m in re.finditer(pattern, text, re.S)]


def command(text, names):
    return [squash(a) for a in re.findall(r"\\(?:" + names + r")\*?(?:\[[^\]]*\])*\{([^}]*)\}", text)]


def keys(values):
    return [k.strip() for v in values for k in v.split(",")]


def numbers(text):
    text = re.sub(r"\b\dD\b", " ", text)  # 2D and 3D are words here
    found = re.findall(r"(?<![\w.])\d[\d,]*(?:\.\d+)?%?|(?<![\w.])\.\d+%?", text.replace("\\%", "%").replace("{,}", ","))
    return [n.rstrip(",").replace(",", "") for n in found]


def parts_tex(text):
    text = re.sub(r"(?<!\\)%.*", "", text)
    head, _, body = text.partition("\\begin{document}")
    parts = {
        "preamble": [squash(head)] if body else [],
        "title and authors": [squash(m) for m in re.findall(r"\\title\{.*?(?=\\maketitle)", text, re.S)],
        "citation": keys(command(body or text, r"[a-zA-Z]*cite[a-zA-Z]*")),
        "label": command(text, "label"),
        "cross-reference": keys(command(text, "ref|eqref|autoref|cref|Cref|pageref")),
        "table or drawing": environments(text, DRAWN),
        "display math": environments(text, MATH) + [squash(m) for m in re.findall(r"\\\[.*?\\\]|\$\$.*?\$\$", text, re.S)],
        "graphic": command(text, "includegraphics|input|include"),
        "bibliography": [squash(m) for m in re.findall(r"\\bibitem.*?(?=\\bibitem|\\end\{thebibliography\})", text, re.S)]
        + command(text, "bibliography|addbibresource"),
        "quotation": [squash(m) for m in re.findall(r"``(.*?)''", re.sub(r"\\begin\{thebibliography\}.*", "", text, flags=re.S), re.S)],
    }
    prose = re.sub(r"\\begin\{thebibliography\}.*", "", body or text, flags=re.S)
    prose = re.sub(r"\\begin\{((?:" + DRAWN + "|" + MATH + r")\*?)\}.*?\\end\{\1\}|\$\$.*?\$\$|\\\[.*?\\\]", " ", prose, flags=re.S)
    parts["inline math"] = [re.sub(r"\s", "", m) for m in re.findall(r"(?<!\\)\$([^$]+)(?<!\\)\$", prose)]
    prose = re.sub(r"\\(?:[a-zA-Z]*cite[a-zA-Z]*|ref|eqref|label|includegraphics|input)\*?(?:\[[^\]]*\])*\{[^}]*\}", " ", prose)
    prose = re.sub(r"\[[^\]]*\](?=\s*\\centering)|\\begin\{[^}]*\}(?:\[[^\]]*\])?", " ", prose)
    parts["number"] = numbers(prose.replace("~", " "))
    headings = command(text, "section|subsection|subsubsection")
    return parts, headings, prose


def parts_text(text):
    parts = {"code block": [squash(m.group(0)) for m in re.finditer(r"^[ \t]*(```|~~~).*?^[ \t]*\1", text, re.S | re.M)]}
    prose = re.sub(r"^[ \t]*(```|~~~).*?^[ \t]*\1[^\n]*$", " ", text, flags=re.S | re.M)
    parts["inline code"] = re.findall(r"`([^`\n]+)`", prose)
    parts["link"] = [u.rstrip(".,;") for u in re.findall(r"https?://[^\s)>\]]+", prose)]
    prose = re.sub(r"`[^`\n]+`|https?://[^\s)>\]]+", " ", prose)
    parts["citation"] = [f"{a} {y}" for a, y in re.findall(AUTHOR_YEAR, prose)]
    parts["citation"] += [k for group in re.findall(BRACKET, prose) for k in re.split(r"\s*,\s*", group)]
    parts["citation"] += re.findall(r"@[\w:-]+(?=[\];,])", prose)
    straight = prose.replace("\u201c", '"').replace("\u201d", '"')
    parts["quotation"] = [squash(q) for q in re.findall(r'"([^"\n]{12,400})"', straight)]
    plain = re.sub(AUTHOR_YEAR + "|" + BRACKET, " ", prose)
    parts["number"] = numbers(re.sub(r"^\s*\d+[.)]\s", "", plain, flags=re.M))
    headings = re.findall(r"^#{1,6}[ \t]+(.+)$", prose, re.M)
    return parts, headings, prose


def hedged_citations(text):
    """For each citation: is every sentence that uses it hedged?"""
    text = re.sub(r"\\begin\{thebibliography\}.*", "", text, flags=re.S)
    found = {}
    for sentence in re.split(r"(?<!al)(?<!Fig)(?<!\b[A-Z])\.\s+(?=[A-Z\\])|\n\s*\n", text):
        used = keys(re.findall(r"\\[a-zA-Z]*cite[a-zA-Z]*(?:\[[^\]]*\])*\{([^}]*)\}", sentence))
        used += [f"{a} {y}" for a, y in re.findall(AUTHOR_YEAR, sentence)]
        used += keys(re.findall(BRACKET, sentence))
        for key in used:
            found.setdefault(key, []).append(bool(re.search(HEDGES, sentence, re.I)))
    return {k: all(v) for k, v in found.items()}


def tense(text):
    past = len(re.findall(r"\b(?:" + RESULT_VERBS + r")e?d\b", text, re.I))
    present = len(re.findall(r"\b(?:" + RESULT_VERBS + r")e?s\b", text, re.I))
    return past, present


def compare(before, after, tex=False):
    split = parts_tex if tex else parts_text
    old, old_headings, old_prose = split(before)
    new, new_headings, new_prose = split(after)
    report = []
    for name in old:
        a, b = Counter(old[name]), Counter(new[name])
        report += [("LOST", name, short(x)) for x in a if x not in b]
        known = set(numbers(" ".join(old["table or drawing"]))) if tex and name == "number" else set()
        report += [("NOTE", name, f"{x} now appears in the text; it was only in a table or drawing") if x in known
                   else ("NEW", name, short(x)) for x in b if x not in a]
        if name in ("citation", "label", "table or drawing", "display math"):
            report += [("NOTE", name, f"{short(x)}: used {a[x]}x before, {b[x]}x now") for x in a if x in b and a[x] != b[x]]
    if old_headings != new_headings:
        changed = [h for h in old_headings if h not in new_headings] + [h for h in new_headings if h not in old_headings]
        report.append(("NOTE", "headings", short("changed: " + "; ".join(changed)) if changed else "order changed"))
    old_hedged, new_hedged = hedged_citations(before), hedged_citations(after)
    report += [("NOTE", "hedge gone", f"every sentence citing {k} was cautious, and now one isn't")
               for k in old_hedged if old_hedged[k] and new_hedged.get(k) is False]
    (old_past, old_now), (new_past, new_now) = tense(old_prose), tense(new_prose)
    if new_past < old_past and new_now > old_now:
        report.append(("NOTE", "tense", f"{old_past - new_past} fewer past-tense result verbs, {new_now - old_now} more in the "
                                        "present; past tense reports this study, present tense claims a general truth"))
    a, b = (len(re.findall(PERSON, p)) for p in (old_prose, new_prose))
    if a >= 4 and b < a / 2:
        report.append(("NOTE", "first person", f"{a} uses before, {b} now; keep the author's own voice"))
    for name, pattern, worry in (("hedges", HEDGES, "fewer"), ("causal words", CAUSAL, "more"),
                                 ("recommendations", ADVICE, "more"), ("limits on a claim", LIMITS, "fewer")):
        a, b = (len(re.findall(pattern, p, re.I)) for p in (old_prose, new_prose))
        if (worry == "fewer" and b < a) or (worry == "more" and b > a):
            report.append(("NOTE", name, f"{a} before, {b} now; check that no claim got stronger"))
    return report


def main(argv):
    if len(argv) != 2:
        print(__doc__)
        return 2
    texts = []
    for path in argv:
        with open(path, encoding="utf-8", errors="replace") as fh:
            texts.append(fh.read())
    report = compare(*texts, tex=argv[0].endswith(".tex"))
    serious = sum(level != "NOTE" for level, _, _ in report)
    print(f"{argv[1]}: {serious} lost or new, {len(report) - serious} to read")
    for level, name, text in sorted(report, key=lambda r: ("LOST", "NEW", "NOTE").index(r[0])):
        print(f"  {level:4} {name}: {text}")
    return 1 if serious else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
