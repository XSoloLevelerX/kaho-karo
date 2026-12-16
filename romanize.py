"""Make romanized (Latin-script) copies of Expand rows, the way people type Hindi on a phone.

Expand returns native script, but ~60% of Kaho-Bench is romanized ("kal Gaya se Patna ki train book karo").
This adds a Latin copy of a share of the Devanagari (hi, mr) and Bengali (bn) rows. Free, runs locally.
Tamil and the other scripts are left alone: the library's output for them is not usable.

  python romanize.py --expanded data/expand_full.csv --frac 0.5 --out data/expand_full_latn.csv
  python romanize.py --demo
"""
import argparse, re

import pandas as pd
from indic_transliteration import sanscript

SCRIPTS = {"hi": sanscript.DEVANAGARI, "mr": sanscript.DEVANAGARI, "bn": sanscript.BENGALI}
VIRAMA = {sanscript.DEVANAGARI: "्", sanscript.BENGALI: "্"}
CONS = {sanscript.DEVANAGARI: "[क-हक़-य़]", sanscript.BENGALI: "[ক-হড়-য়]"}
# a sign after a consonant that means it does not carry the inherent "a"
SIGN = {sanscript.DEVANAGARI: "[ा-्ँ-ः़]", sanscript.BENGALI: "[া-্ঁ-ঃ়]"}


def drop_schwa(word, script):
    """Colloquial schwa deletion: word-final always, and the middle one in C-a C V endings (patana -> patna)."""
    c, sign, v = CONS[script], SIGN[script], VIRAMA[script]
    aks = re.findall(f"{c}{sign}*|.", word)
    if len(aks) < 2:
        return word
    bare = lambda a: re.fullmatch(c, a) is not None
    if bare(aks[-1]):
        aks[-1] += v
    elif (len(aks) >= 3 and bare(aks[-2]) and re.fullmatch(c, aks[-1][:1])
          and re.match(c, aks[-3]) and not aks[-3].endswith(v)):
        aks[-2] += v
    return "".join(aks)


def romanize_word(word, lang):
    script = SCRIPTS[lang]
    word = word.replace("\u0965", ".").replace("\u0964", ".")  # danda / double danda -> full stop, not "|"
    word = drop_schwa(word, script)
    # anusvara reads "m" only before p/ph/b/bh/m, else "n" (hain, mangao): swap it for chandrabindu (-> "n")
    word = re.sub("\u0902(?![\u092a-\u092e])", "\u0901", word)
    word = word.replace("\u0982", "@")  # Bengali anusvara is "ng" (rong)
    word = word.replace("\u0949", "\u094b").replace("\u0911", "\u0913")  # candra o (English "o") -> o
    out = sanscript.transliterate(word, script, sanscript.ITRANS).lower()
    out = out.replace("~n", "n").replace(".n", "n").replace(".h", "").replace("^", "")
    if lang == "bn":
        out = out.replace("v", "b").replace("@", "ng")
    return re.sub(r"(?<=[a-z])\.(?=[a-z])", "", out)


def romanize(text, lang):
    """Only words with Indic letters change; Latin words (BSNL, Dolo), digits and symbols stay as typed."""
    return re.sub(r"\S*[\u0900-\u09ff]\S*", lambda m: romanize_word(m.group(), lang), text)


def main(a):
    exp = pd.read_csv(a.expanded, dtype=str)
    exp = exp[exp["target_language_code"].isin(SCRIPTS)].dropna(subset=["query"])
    pick = exp.sample(frac=a.frac, random_state=0)
    pick = pick.assign(query=[romanize(q, l) for q, l in zip(pick["query"], pick["target_language_code"])],
                       target_language_code=pick["target_language_code"] + "-Latn")
    pick[["row_id", "target_language_code", "query"]].to_csv(a.out, index=False)
    print(f"{len(pick)} romanized rows -> {a.out}", pick["target_language_code"].value_counts().to_dict())


DEMO = [("hi", "कल गया से पटना की ट्रेन बुक करो, दो लोग"), ("hi", "मेरा बिजली का बिल ₹१,२६० भर दो"),
        ("mr", "उद्या पुण्याहून मुंबईला बस तिकीट बुक कर"), ("bn", "আগামীকাল কলকাতা থেকে টিকিট বুক করো")]

if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--expanded")
    p.add_argument("--frac", type=float, default=0.5)
    p.add_argument("--out", default="data/expand_full_latn.csv")
    p.add_argument("--demo", action="store_true")
    a = p.parse_args()
    if a.demo:
        for lang, t in DEMO:
            print(lang, "|", t, "->", romanize(t, lang))
    else:
        main(a)
