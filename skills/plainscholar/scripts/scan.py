#!/usr/bin/env python3
"""Scan academic and technical prose for surface signs of AI writing.

usage: scan.py FILE [FILE ...]     use - to read stdin
       scan.py --paper FILE         papers, theses, proposals (always on for .tex)
       scan.py --docs FILE          READMEs, guides, API docs, engineering reports
       scan.py --json FILE

FIX    breaks a rule; change it
CHECK  has honest uses; read the sentence and decide

Skips code, URLs, YAML front matter and block quotes. In LaTeX it also skips the
preamble, math, tables, drawings and the bibliography. Phrases that run over a
line break are found too.
Matches inside "double quotes" are reported as CHECK, since they may be quotations.
Exit code is 1 when there is at least one FIX.
"""
import json
import re
import statistics
import sys

I = re.I
FIX, CHECK = "FIX", "CHECK"

RULES = [
    # punctuation and formatting
    (FIX, "em dash", r"\u2014|(?<=\w) -- (?=\w)", 0),
    (FIX, "spaced dash used as em dash", r"(?<=[A-Za-z,)]) [\u2013-] (?=[A-Za-z(])", 0),
    (FIX, "curly quote", r"[\u201c\u201d\u2018\u2019]", 0),
    (FIX, "bold label bullet", r"^\s*(?:[-*+\u2022]|\d+[.)])\s+(?:\*\*|__)[^*_\n]{1,80}(?:\*\*|__)", re.M),
    (FIX, "emoji", r"[\U0001F300-\U0001FAFF\u2600-\u27BF\u2B50\u2B06\u2B07]", 0),
    (FIX, "box-drawing character", r"[\u2500-\u257F]", 0),
    (CHECK, "arrow in prose", r"[\u2192\u21D2\u27F6]", 0),
    (FIX, "symbol bullet", r"^\s*[\u2192\u25B8\u25BA\u279C\u27A4]\s", re.M),
    (FIX, "divider line", r"^\s*(?:-{3,}|\*{3,}|_{3,})\s*$", re.M),
    (CHECK, "bold in text", r"(?<!\*)\*\*[^*\n]+\*\*", 0),
    (CHECK, "italics in text", r"(?<![*\w])\*(?=[^\s*])[^*\n]{1,60}(?<=[^\s*])\*(?![*\w])|(?<![_\w])_(?=[^\s_])[^_\n]{1,60}(?<=[^\s_])_(?![_\w])", 0),

    # vocabulary
    (FIX, "AI word", r"\b(?:additionally|bolster(?:s|ed|ing)?|crucial(?:ly)?|deep dives?|delv(?:e|es|ed|ing)|"
                     r"garner(?:s|ed|ing)?|interplay|intricate(?:ly)?|intricac(?:y|ies)|meticulous(?:ly)?|multifaceted|"
                     r"pivotal|showcas(?:e|es|ed|ing)|tapestry|testament|vibrant|leverag(?:e|es|ed|ing)|"
                     r"foster(?:s|ed|ing)?|underscor(?:es|ed|ing)|align(?:s|ed|ing)? with|emphasi[sz](?:e|es|ed|ing)|"
                     r"enhanc(?:e|es|ed|ing)|highlight(?:s|ed|ing) (?:the|how|that|its|their|a|an|our)|enduring)\b", I),
    (CHECK, "possible AI word", r"\b(?:robust(?:ly|ness)?|landscapes?|valuable|key|dependable|prioriti[sz](?:e|es|ed|ing)|"
                                r"resonat(?:e|es|ed|ing) with|highlights?|comprehensive|notably|consequently|moreover|furthermore)\b", I),
    (FIX, "ad copy", r"\b(?:groundbreaking|game[- ]chang(?:er|ing)|cutting[- ]edge|seamless(?:ly)?|nestled|in the heart of|"
                     r"renowned|breathtaking|boasts|diverse array|rich (?:history|heritage|tapestry|culture)|"
                     r"commitment to|passionate about|actionable insights?|valuable insights?|unlock(?:s|ing)? the)\b", I),
    (FIX, "AI word", r"\b(?:unveil(?:s|ed|ing)?|unravel(?:s|ed|ing)?|unparalleled|commendable|elucidat(?:e|es|ed|ing)|"
                     r"encapsulat(?:es|ing)|harness(?:es|ed|ing)? the|revolutioni[sz](?:e|es|ed|ing)|transformative|invaluable|"
                     r"burgeoning|grappl(?:e|es|ing) with|underexplored|uncharted|surmount(?:s|ed|ing)?|amidst|juxtaposed|"
                     r"realms?|noteworthy|palpable|camaraderie|cacophony)\b", I),
    (CHECK, "possible AI word", r"\b(?:encompass(?:es|ed|ing)?|nuanced?s?|streamlin(?:e|es|ed|ing)|empower(?:s|ed|ing)?|"
                                r"exhibit(?:s|ed|ing)?|remarkabl[ey]|promising|pioneering|impactful|surpass(?:es|ed|ing)?|"
                                r"comprehend(?:s|ed|ing)?|advancements|paramount|transcend(?:s|ed|ing)?|tailored to)\b", I),
    (CHECK, "stiff word", r"\b(?:utili[sz](?:e|es|ed|ing)|authored|facilitat(?:e|es|ed|ing)|commenc(?:e|es|ed)|"
                          r"endeavou?r(?:s|ed)?|relocated|passed away)\b", I),

    # content moves
    (FIX, "inflated importance", r"\b(?:stands? as|serv(?:es|ed|ing) as a (?:testament|reminder)|turning point|"
                                 r"set(?:s|ting)? the stage for|evolving landscape|indelible mark|deeply rooted|"
                                 r"play(?:s|ed|ing)? an? (?:\w+ )?(?:key|vital|significant|important|central|major|critical|pivotal|crucial) role|"
                                 r"in today's (?:\w+ )*world|reflects? (?:a )?broader|marks? a (?:\w+ )?(?:shift|milestone|moment)|"
                                 r"(?:is|was|remains|serves as) a (?:\w+ )?reminder (?:of|that)|focal point|"
                                 r"(?:the|this) (?:distinction|difference) (?:matters|is (?:important|significant)))\b", I),
    (FIX, "shaped discussions", r"\b(?:shap|prompt|spark|generat|rais)(?:e|es|ed|ing) (?:\w+ )?"
                                r"(?:discussions?|debates?|conversations?|reflection)\b", I),
    (FIX, "-ing tail", r",\s+(?:thereby |thus |further |while )?(?:highlighting|underscoring|emphasi[sz]ing|ensuring|reflecting|"
                       r"symboli[sz]ing|contributing to|fostering|cultivating|showcasing|demonstrating|enhancing|"
                       r"solidifying|reinforcing|paving|underlining|cementing|encompassing)\b", I),
    (CHECK, "possible -ing tail", r",\s+(?:thereby |thus |further )?(?:making|enabling|allowing|providing|offering|"
                                  r"creating|helping|giving|marking|driving|facilitating|achieving|outperforming|surpassing|"
                                  r"leading to|resulting in|suggesting|indicating|revealing)\b", I),
    (FIX, "vague authority", r"\b(?:experts (?:argue|agree|say|believe|suggest)|observers (?:have )?(?:noted?|cited?|say)|"
                             r"industry reports|(?:many|some) (?:critics|scholars|researchers) (?:argue|believe|say)|"
                             r"studies (?:have )?shown?|research (?:has )?shown?|it is widely)\b", I),
    (CHECK, "vague link", r"\b(?:associated with|in connection (?:with|to)|in association with|connected (?:with|to)|"
                          r"began (?:his|her|their|its) career as|ventured into)\b", I),
    (CHECK, "source narration", r"\b(?:records?|databases?|listings?|filings?|registr(?:y|ies)|directory|profile|website) "
                                r"(?:identif(?:y|ies)|lists?|describes?) (?:\w+ ){1,5}as\b|"
                                r"\b(?:is|are|was|were) (?:identified|listed|described) (?:by|in) (?:the )?(?:\w+ ){1,5}as\b", I),
    # tells measured against human articles by Graphite (2026)
    (FIX, "flagging importance", r"\bmatters because\b|\b(?:this|that) matters\b", I),
    (CHECK, "flagging importance", r"\bwhy (?:\w+ ){1,3}matters\b|\bmatters (?:most|more than)\b|\bjust as important\b|"
                                   r"\babsolutely (?:essential|critical|vital)\b", I),
    (CHECK, "rating word", r"\b(?:genuine(?:ly)?|meaningful(?:ly)?|profound(?:ly)?|immense(?:ly)?|incredibl[ey]|thoughtful(?:ly)?)\b", I),
    (CHECK, "free-lunch claim", r"\bwithout (?:sacrificing|compromising|losing|requiring)\b", I),
    (CHECK, "stock transition", r"\b(?:adds? (?:another|a new|an extra) layer|another dimension|looking ahead|what comes next|"
                                r"together,? these)\b", I),
    (CHECK, "stock superlative", r"\b(?:the single most|perhaps the most|one of the best)\b", I),
    (FIX, "notability claim", r"\b(?:independent coverage|media outlets|(?:social media|digital|online) presence)\b", I),
    (FIX, "challenges formula", r"\b(?:despite (?:these|its|their|this) (?:\w+ )?(?:challenges?|limitations?|success|obstacles)|"
                                r"faces? (?:several|many|numerous|significant|new) challenges|future (?:outlook|prospects))\b", I),
    (FIX, "lecturing or disclaimer", r"\b(?:it(?:'s| is) (?:also )?(?:important|crucial|worth|essential|vital) (?:to )?"
                                     r"(?:not(?:e|ing)|remember(?:ing)?|mention(?:ing)?|differentiate)|"
                                     r"based on (?:the )?available information|"
                                     r"does not (?:by itself |necessarily )?establish that|"
                                     r"should be (?:treated|interpreted|viewed|understood|seen|read|presented) as|"
                                     r"(?:the )?(?:available|provided) (?:information|sources|evidence|search results) (?:does|do) not "
                                     r"(?:by (?:itself|themselves) )?(?:establish|confirm|show)|"
                                     r"in the (?:provided|available) (?:sources|search results|text)|"
                                     r"not widely (?:available|documented|disclosed|reported)|"
                                     r"(?:while |although )?specific details (?:are|remain) (?:limited|scarce)|"
                                     r"maintains a low profile|keeps (?:his|her|their) personal (?:life|details) private|"
                                     r"(?:there(?:'s| is) )?no one-size-fits-all)\b", I),
    (CHECK, "corrective framing", r"\bshould not be confused with\b", I),
    (FIX, "pointing at the source", r"(?:^|(?<=[.!?]\s))(?:Based on|According to) the (?:provided )?(?:text|document|passage|article|information)\b", re.M | I),
    (FIX, "recap or announcement", r"(?:^|(?<=[.!?]\s))(?:In summary|In conclusion|To summari[sz]e|To sum up|Overall|Ultimately|"
                                   r"In essence|Here's the thing|Let's dive in|At its core)\b", re.M),

    # grammar
    (CHECK, "dodging is/has", r"\b(?:serv(?:es|ed) as|functions? as|acts? as|represents|holds the distinction|"
                              r"features (?:an?|the|several|many|\d+)|offers|refers to|operates as|maintains an?)\b", I),
    (FIX, "not only/just X but Y", r"\bnot (?:only|just|merely|simply)\b[^.!?\n]{1,160}?(?:\bbut\b|;|[,\u2014]\s*(?:it|they|this|that)(?:'s|'re| is| are)\b)", I),
    (FIX, "not X, it's Y", r"\b(?:is|are|was|were)(?:n't| not)\b[^.!?\n]{1,90}[,;.]\s+(?:it|they|this|that)(?:'s|'re| is| are| was| were)\b", I),
    (FIX, "no X, no Y", r"\bno \w+(?: \w+)?, no \w+", I),
    (FIX, "less X, more Y", r"\bless like (?:an? |the )?(?:\w+ ){1,3}(?:and|but) more like\b|\brather than (?:merely|simply|just)\b|"
                            r"\bis more than (?:just )?an? (?:\w+ ){1,3}(?:it|they)(?:'s| is| are)\b", I),
    (CHECK, "possible not X but Y", r"\bnot (?:an? |the )?[\w'-]+(?: [\w'-]+){0,5},? but\b", I),
    (CHECK, "rather than", r"\brather than\b", I),

    # chatbot and letter phrases
    (FIX, "chatbot phrase", r"\b(?:certainly!|of course!|absolutely!|great question|you're absolutely right|"
                            r"(?:i )?hope this helps|let me know if|would you like me to|feel free to|sure! here(?:'s| is)|"
                            r"(?:i'm|i am|i'd be|i would be|i will be) (?:more than )?happy to|"
                            r"as an ai (?:language )?(?:model|assistant)|as a large language model|as of my last)(?!\w)", I),
    (FIX, "letter phrase", r"\b(?:hope this (?:message|email|e-mail|letter)? ?finds you|i am writing to|i'm writing to|"
                           r"thank you for your time and consideration|(?:do not|don't) hesitate to|"
                           r"i respectfully|i understand (?:your concern|the importance)|"
                           r"i am committed to|i have carefully reviewed|apologi[sz]e for any|i have taken the time to|"
                           r"if (?:there are|you have) (?:any )?specific (?:issues|concerns|areas|examples|passages|sections)|"
                           r"(?:i|we) (?:would )?(?:appreciate|welcome) any (?:further |additional )?(?:feedback|guidance|input|suggestions)|"
                           r"my (?:intention|intent|aim|goal) (?:is|was) not to)\b", I),
    (CHECK, "letter phrase", r"\b(?:to clarify|concrete (?:evidence|examples?)|(?:my|our) (?:goal|aim|intention) is to|"
                             r"(?:going|moving) forward)\b", I),
    (FIX, "self-praising change note", r"\b(?:improv|enhanc|refin)\w* (?:the )?(?:clarity|flow|readability)\b|"
                                       r"\bwhile (?:preserving|retaining|maintaining)\b|\bwhile keeping (?:the |its |their |all )?(?:original|existing)\b|"
                                       r"\bensur\w* (?:that )?(?:\w+ ){0,4}(?:adheres?|complies|conforms?) (?:to|with)\b|"
                                       r"\badded (?:verified|reliable|independent|sourced) (?:information|content|details|sources)\b", I),
    (FIX, "placeholder", r"\[(?:your|insert|add|describe|name|date|link|company|recipient)\b[^\]]*\](?!\()|\b\d{4}-XX-XX\b|"
                         r"(?:INSERT|PASTE|REPLACE)_\w+", I),
]

# papers, theses and proposals
PAPER_RULES = [
    # phrases that grew 4 to 10 times in ML abstracts after 2022 (Jang et al., 2026)
    (FIX, "stock paper phrase", r"\b(?:recent (?:advancements|advances) in|address(?:es|ed|ing)? (?:this|these|the) (?:\w+ )?gaps?|"
                                r"it is evident that|valuable insights? into|(?:a )?growing body of (?:literature|research|work|evidence)|"
                                r"has (?:gained|attracted|received|garnered) (?:\w+ )?(?:attention|traction|popularity))\b", I),
    (CHECK, "needs a citation or a number", r"\b(?:existing (?:methods|approaches|studies|works?) (?:often|typically|usually|generally)|"
                                            r"address(?:es|ed|ing)? (?:this|these) (?:limitations?|challenges?)|extensive experiments?|(?:our |the )?analysis reveals? that|building on this)\b", I),
    (CHECK, "stacked hedge", r"\b(?:(?:may|might|could) (?:potentially|possibly|perhaps|conceivably)|"
                             r"(?:seems?|appears?) to (?:possibly|potentially|suggest)|suggests? that \w+(?: \w+){0,4} (?:may|might|could) (?:possibly|potentially))\b", I),
    (CHECK, "longer word", r"\b(?:subsequently|aforementioned|thereby|wherein|a (?:plethora|myriad) of|in order to ensure|with respect to)\b", I),
    (FIX, "stock paper phrase", r"\b(?:bridg(?:e|es|ing) (?:this|the|that) gap|fill(?:s|ing)? (?:this|the) gap|paradigm shift|"
                                r"pav(?:e|es|ing) the way|stepping stone|sheds? (?:new )?light on|opens? up (?:\w+ )?(?:avenues|possibilities)|"
                                r"(?:exciting|new|promising) avenues|in recent years|with the (?:rapid|recent) (?:development|advancement|growth)s? of|"
                                r"(?:significant|considerable|increasing|growing) (?:research )?attention|(?:has|have) been extensively studied|"
                                r"has emerged as|have emerged as|widespread adoption|remarkable (?:performance|results|success)|"
                                r"the backbone of|holds? (?:great|significant|immense) (?:promise|potential))\b", I),
    (CHECK, "claim to support", r"\b(?:novel|comprehensive(?:ly)?|extensive(?:ly)?|rigorous(?:ly)?|state-of-the-art|superior|"
                                r"to the best of (?:our|my) knowledge|effectiveness|generali[sz]ability|efficient(?:ly)?)\b", I),
    (CHECK, "significant without a test?", r"\bsignificant(?:ly)?\b", I),
    (CHECK, "action hidden in a noun", r"\b(?:the (?:utili[sz]ation|reduction|implementation|application|integration|"
                                       r"optimi[sz]ation|improvement|identification|investigation) of|"
                                       r"(?:perform|conduct|carr(?:y|ied) out|provid|present|undertak)\w* (?:an?|the) (?:\w+ )?"
                                       r"(?:analysis|comparison|evaluation|investigation|assessment|examination|overview) of)\b", I),
    (FIX, "contraction", r"\b(?:(?:do|does|did|is|are|was|were|has|have|had|ca|wo|would|could|should)n['\u2019]t|"
                         r"(?:it|that|there|we|they|let|you|i)['\u2019](?:s|re|ve|ll|d|m))\b", I),
]

# documentation and engineering reports
DOCS_RULES = [
    (FIX, "guide about the guide", r"\b(?:this|the following) (?:\w+ )?(?:guide|tutorial|document|documentation|article|section|readme) "
                                   r"(?:will (?:help|walk|guide|provide|teach|equip|cover)|aims to|is designed to|is intended to|provides (?:an? )?(?:comprehensive|detailed|complete))\b|"
                                   r"\bcomprehensive (?:guide|overview|documentation|solution)\b|\bwhether you(?:'re| are)\b|\blook no further\b", I),
    (FIX, "promise of ease", r"\b(?:effortless(?:ly)?|hassle-free|with ease|painless(?:ly)?|blazing(?:ly)?[- ]fast|lightning[- ]fast|"
                             r"it(?:'s| is) (?:that )?(?:easy|simple)|supercharge\w*|take \w+ \w+ to the next level)\b", I),
    (CHECK, "promise of ease", r"\b(?:simply|easily|quickly|just (?:run|add|use|click|install|type|open|set))\b", I),
    (CHECK, "claim to support", r"\b(?:powerful|scalable|production-ready|enterprise-grade|battle-tested|user-friendly|intuitive|"
                                r"high-performance|reliable|flexible|lightweight|efficient(?:ly)?|modern|out of the box)\b", I),
    (CHECK, "word that goes out of date", r"\b(?:currently|latest|soon|as of (?:this writing|now)|at (?:present|this time)|presently|"
                                          r"eventually|does(?: not|n't) yet|in the (?:near )?future|upcoming)\b", I),
    (FIX, "filler", r"\bplease (?:note|be aware|ensure|make sure|refer)\b|\bkeep in mind that\b", I),
    (CHECK, "filler", r"\b(?:please|as (?:mentioned|noted|described) (?:above|earlier|below))\b", I),
]

# the common style words with the largest jump in 2024 abstracts (Kobak et al., 2025)
ABSTRACT_WORDS = ("across additionally comprehensive crucial enhancing exhibited insights notably particularly within").split()

# checked on the raw text, because these live inside URLs and markup
RAW_RULES = [
    (FIX, "chatbot citation debris", r"oaicite|contentReference|turn\d+search\d+|\[cite: ?\d|grok_card|"
                                     r"utm_source=(?:chatgpt|openai|copilot)|referrer=grok|oai_citation|\[(?:attached_file|web):\d+\]|"
                                     r"ppl-ai-file-upload|:::writing\{", I),
    (FIX, "private-use character (chatbot citation marker?)", r"[\uE000-\uF8FF]", 0),
    (FIX, "pasted chat log", r"^(?:You said|ChatGPT said|Claude said|Gemini said|Copilot said):", re.M | I),
]


def blank(match):
    """Replace with spaces, keeping newlines so that line numbers hold."""
    return re.sub(r"[^\n]", " ", match.group(0))


def mask(text):
    text = re.sub(r"\A---\n.*?\n---[ \t]*(?=\n|\Z)", blank, text, flags=re.S)
    text = re.sub(r"^[ \t]*(```|~~~).*?^[ \t]*\1[^\n]*$", blank, text, flags=re.S | re.M)
    text = re.sub(r"<!--.*?-->", blank, text, flags=re.S)
    text = re.sub(r"`[^`\n]+`", blank, text)
    text = re.sub(r"(?<=\]\()[^)\s]+(?=\))", blank, text)
    text = re.sub(r"https?://\S+", blank, text)
    text = re.sub(r"^[ \t]*>.*$", blank, text, flags=re.M)
    text = re.sub(r"^[ \t]*\|?[ \t]*:?-{3,}:?[ \t]*\|.*$", blank, text, flags=re.M)
    return text


def mask_tex(text):
    start = text.find("\\begin{document}")
    if start > 0:
        text = re.sub(r"[^\n]", " ", text[:start]) + text[start:]
    text = re.sub(r"(?<!\\)%.*", blank, text)
    text = re.sub(r"\\begin\{(equation|align|gather|multline|eqnarray|displaymath|math|tabular|tabularx|array|tikzpicture|"
                  r"lstlisting|verbatim|minted|algorithmic|thebibliography|IEEEbiography)(\*?)\}.*?\\end\{\1\2\}",
                  blank, text, flags=re.S)
    text = re.sub(r"\$\$.*?\$\$|\\\[.*?\\\]|(?<!\\)\$[^$]*?(?<!\\)\$", blank, text, flags=re.S)
    # quotations keep their marks so that their content counts as quoted
    text = text.replace("``", ' "').replace("''", '" ')
    text = re.sub(r"\\(?:cite\w*|ref|label|input|includegraphics|usepackage|bibitem|url)\*?(?:\[[^\]]*\])?\{[^}]*\}", blank, text)
    text = re.sub(r"(?<!-)---(?!-)", "\u2014  ", text)
    return text


def mask_references(text):
    """Blank everything after a line that only says References."""
    m = re.search(r"^[ \t]*(?:#+[ \t]*)?(?:R\s?EFERENCES|References|Bibliography)[ \t]*$", text, re.M)
    return text[:m.end()] + re.sub(r"[^\n]", " ", text[m.end():]) if m else text


def unwrap(text):
    """Join lines of the same paragraph. Returns the text and each character's old position."""
    out, where, i = [], [], 0
    block = re.compile(r"[ \t]*(?:$|[-*+\u2022#>|]|\d+[.)]\s|\\(?:item|section|subsection|subsubsection|begin|end|caption|label)\b)")
    starts_block = re.compile(r"[ \t]*(?:#|\||\\(?:section|subsection|subsubsection|begin|end|label)\b)")
    line_start = 0
    while i < len(text):
        if text[i] == "\n":
            end = text.find("\n", i + 1)
            following = text[i + 1:end if end != -1 else len(text)]
            current = text[line_start:i]
            line_start = i + 1
            if current.strip() and not block.match(following) and not starts_block.match(current):
                if re.search(r"[a-z]-$", current) and re.match(r"[a-z]", following):
                    out.pop(), where.pop()
                else:
                    out.append(" "), where.append(i)
                i += 1
                continue
        out.append(text[i]), where.append(i)
        i += 1
    where.append(len(text))
    return "".join(out), where


def quoted_spans(text):
    return [m.span() for m in re.finditer(r'"[^"\n]{2,400}"|\u201c[^\u201d\n]{2,400}\u201d', text)]


def title_case(text):
    small = {"a", "an", "the", "and", "or", "of", "in", "on", "for", "to", "with", "by", "vs", "at", "from", "is"}
    for m in re.finditer(r"^#{2,6}[ \t]+(.+?)[ \t]*#*$", text, re.M):
        words = [w for w in re.findall(r"[A-Za-z][\w'-]*", m.group(1)) if w.lower() not in small]
        rest = words[1:]
        if rest and all(w[0].isupper() for w in rest) and any(w[1:].islower() for w in rest):
            yield m.start(1), m.group(1)


def rhythm(text):
    """Return notes about the text as a whole."""
    prose = re.sub(r"^\s*(?:#|\||[-*+]\s|\d+[.)]\s).*$", "", text, flags=re.M)
    prose = re.sub(r"\s+", " ", prose)
    sentences = [s for s in re.split(r"(?<=[.!?])\s+(?=[A-Z\"'(])", prose) if len(s.split()) > 1]
    if len(sentences) < 8:
        return []
    notes = []
    lengths = [len(s.split()) for s in sentences]
    mean, spread = statistics.mean(lengths), statistics.pstdev(lengths)
    if spread < 4.5:
        notes.append(f"sentences are all about the same length (average {mean:.0f} words, spread {spread:.1f})")
    if len(sentences) >= 12 and not re.search(r"[;:()]", prose):
        notes.append("only full stops and commas in the whole text; a colon, semicolon or parentheses may fit somewhere")
    triads = re.findall(r"\b[\w'-]+(?: [\w'-]+)?, [\w'-]+(?: [\w'-]+)?,? and [\w'-]+", prose)
    if len(triads) >= 3 and len(prose.split()) / len(triads) < 60:
        notes.append(f"{len(triads)} groups of three in a short text; check that each is a real list: {triads[0]}")
    run = 1
    for a, b in zip(sentences, sentences[1:]):
        run = run + 1 if a.split()[0].lower() == b.split()[0].lower() else 1
        if run == 3:
            notes.append(f'three sentences in a row start with "{b.split()[0]}"')
            break
    return notes


CITATION = re.compile(r"\\[a-zA-Z]*cite[a-zA-Z]*|\[\d+(?:\s*[,\u2013-]\s*\[?\d+\]?)*\]|\[@[\w:-]+|\([^()]*\b(?:19|20)\d\d[a-z]?[^()]*\)")


def cited(text, start):
    """True when the sentence around this position has a citation."""
    ends = [m.end() for m in re.finditer(r"(?<!al)[.!?]\s+(?=[A-Z\\])|\n\n", text)]
    left = max([e for e in ends if e <= start], default=0)
    right = min([e for e in ends if e > start], default=len(text))
    return bool(CITATION.search(text, left, right))


def paper_notes(prose):
    notes = []
    sentences = re.split(r"(?<!al)(?<!\b[A-Z])[.!?]\s+(?=[A-Z])|\n\s*\n", prose)
    opens = [bool(re.match(r"\s*[A-Z][\w'-]+(?: et al\.?|(?: and| &) [A-Z][\w'-]+)? \((?:19|20)\d\d|\s*(?:The authors of|In) \[\d", s)) for s in sentences]
    if any(all(opens[i:i + 3]) for i in range(len(opens) - 2)):
        notes.append("three sentences in a row open with a cited author; group the sources by what they found")
    words = len(prose.split())
    if words > 1500 and not re.search(r"\b(?:may|might|could|suggests?|likely|appears?|possibl[ey]|probabl[ey])\b", prose, I):
        notes.append(f"no hedge in {words} words; check that uncertain claims still say so")
    return notes


def scan(raw, tex=False, paper=False, docs=False):
    paper = paper or tex
    text = mask_tex(raw) if tex else mask(raw)
    if paper:
        text = mask_references(text)
        # IEEE and others print these run-in headings with an em dash
        text = re.sub(r"(?<=Abstract)\u2014|(?<=Index Terms)\u2014|(?<=Keywords)\u2014", " ", text)
    text, where = unwrap(text)
    quotes = quoted_spans(text)
    hits, taken = [], []

    def add(level, name, start, end, found, place):
        line = raw.count("\n", 0, place) + 1
        hits.append({"line": line, "level": level, "pattern": name, "text": " ".join(found.split())[:90]})
        taken.append((start, end, name))

    for level, name, pattern, flags in RAW_RULES:
        for m in re.finditer(pattern, raw, flags):
            add(level, name, -1, -1, m.group(0), m.start())

    # in a typeset paper these are correct or required
    skip = {"curly quote", "title case heading"} if paper else set()
    if paper:
        skip.add("vague link")  # "associated with" is a statistical term
    if docs:
        skip.add("bold in text")  # interface labels are bold by convention
    if tex:
        skip |= {"divider line", "bold in text"}
        for m in re.finditer(r"\\item\s*(?:\[[^\]]*\]\s*)?\\(?:textbf|emph|textit)\{[^}]{1,80}\}\s*:?|\\item\s*\\textbf\{[^}]*:\}", text):
            if ":" in m.group(0):
                add(FIX, "bold label bullet", m.start(), m.end(), m.group(0), where[m.start()])

    for level, name, pattern, flags in RULES + (PAPER_RULES if paper else []) + (DOCS_RULES if docs else []):
        if name in skip:
            continue
        for m in re.finditer(pattern, text, flags):
            start, end = m.span()
            # a second name for something already reported adds nothing
            if any(s < end and start < e and (level == CHECK or n == name) for s, e, n in taken):
                continue
            if name == "contraction" and re.match(r"don.t[ -]care", text[start:start + 12], I):
                continue
            if paper and level == FIX and re.match(r"enhanc|align", m.group(0), I):
                # often technical: contrast-enhanced, aligned with the atlas
                add(CHECK, "possible AI word", start, end, m.group(0), where[start])
                continue
            if paper and name == "vague authority" and cited(text, start):
                continue
            if (paper and name == "lecturing or disclaimer" and m.group(0).lower().startswith("should be")) or (
                    (paper or docs) and name == "self-praising change note" and m.group(0).lower().startswith("while")):
                add(CHECK, name, start, end, m.group(0), where[start])
                continue
            inside = any(s <= start and end <= e for s, e in quotes)
            if inside and name != "curly quote":
                add(CHECK, name + " (in quotes)", start, end, m.group(0), where[start])
            else:
                add(level, name, start, end, m.group(0), where[start])
    if not tex and "title case heading" not in skip:
        for start, heading in title_case(text):
            add(CHECK, "title case heading", start, start + len(heading), heading, where[start])
    hits.sort(key=lambda h: (h["line"], h["level"] != FIX))

    prose = re.sub(r"\\(?:sub)*section\*?\{[^}]*\}|\\(?:begin|end)\{[^}]*\}(?:\[[^\]]*\])?|\\[a-zA-Z]+\*?|[{}~]", " ", text) if tex else text
    notes = rhythm(prose)
    if paper:
        words = re.findall(r"[a-z]+", prose.lower())
        notes += paper_notes(prose)
        used = [w for w in words if w in ABSTRACT_WORDS]
        if len(used) >= 4 and len(words) / len(used) < 120:
            notes.append(f"{len(used)} uses of words that jumped in 2024 abstracts: {', '.join(sorted(set(used)))}")
    return {"hits": hits, "notes": notes}


def main(argv):
    as_json, paper = "--json" in argv, "--paper" in argv
    docs = "--docs" in argv
    paths = [a for a in argv if a not in ("--json", "--paper", "--docs")]
    if not paths or paths[0] in ("-h", "--help"):
        print(__doc__)
        return 0 if paths else 2
    results, fixes = {}, 0
    for path in paths:
        if path == "-":
            raw = sys.stdin.read()
        else:
            with open(path, encoding="utf-8", errors="replace") as fh:
                raw = fh.read()
        results[path] = scan(raw, tex=path.endswith(".tex"), paper=paper, docs=docs)
        fixes += sum(h["level"] == FIX for h in results[path]["hits"])
    if as_json:
        print(json.dumps(results, indent=2, ensure_ascii=False))
    else:
        for path, result in results.items():
            n_fix = sum(h["level"] == FIX for h in result["hits"])
            print(f"{path}: {n_fix} to fix, {len(result['hits']) - n_fix} to check")
            for h in result["hits"]:
                print(f"  {h['level']:5} line {h['line']}: {h['pattern']}: {h['text']}")
            for note in result["notes"]:
                print(f"  NOTE  {note}")
    return 1 if fixes else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
