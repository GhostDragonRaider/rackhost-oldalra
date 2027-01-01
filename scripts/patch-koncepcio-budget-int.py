#!/usr/bin/env python3
"""Budget field: integers only + thousands grouped with spaces."""
from pathlib import Path

PATH = Path(__file__).resolve().parents[1] / "public" / "anticode-koncepcio.html"

HTML = [
    (
        'id=\\"budget\\" maxlength=\\"80\\" placeholder=\\"Például 90 000 Ft, vagy még nem tudom\\"',
        'id=\\"budget\\" inputmode=\\"numeric\\" autocomplete=\\"off\\" maxlength=\\"18\\" placeholder=\\"Például 90 000 Ft\\"',
    ),
    (
        'id=\\"budget\\" maxlength=\\"80\\" placeholder=\\"For example 90,000 HUF or undecided\\"',
        'id=\\"budget\\" inputmode=\\"numeric\\" autocomplete=\\"off\\" maxlength=\\"18\\" placeholder=\\"For example 90 000 HUF\\"',
    ),
    (
        'id=\\"budget\\" maxlength=\\"80\\" placeholder=\\"Zum Beispiel 90.000 HUF oder noch offen\\"',
        'id=\\"budget\\" inputmode=\\"numeric\\" autocomplete=\\"off\\" maxlength=\\"18\\" placeholder=\\"Zum Beispiel 90 000 HUF\\"',
    ),
]

PANELS_LINE = (
    "const quote=$('#quote'),request=$('#request'),panels=[...quote.querySelectorAll('.panel')];"
)

BUDGET_BLOCK = r"""
function budgetDigits(el){return el.value.replace(/\s/g,'').replace(/\D/g,'');}
function onBudgetInput(el){
 const compact=el.value.replace(/\s/g,'');
 if(/[.,]/.test(compact)&&/[.,]\d/.test(compact)){el.setCustomValidity('__MSG__');}
 else el.setCustomValidity('');
 const head=compact.split(/[.,]/)[0].replace(/\D/g,'');
 if(!head){el.value='';return;}
 const n=head.replace(/^0+(?=\d)/,'');
 if(!n){el.value='';return;}
 el.value=n.replace(/\B(?=(\d{3})+(?!\d))/g,' ');
}
const budgetInput=$('#budget');if(budgetInput)budgetInput.addEventListener('input',()=>onBudgetInput(budgetInput));
"""

MSGS = {
    "hu": "Csak egész számot adj meg, tizedes nélkül.",
    "en": "Enter a whole number only (no decimals).",
    "de": "Bitte nur eine ganze Zahl (ohne Dezimalstellen).",
}

SUBMIT_OLD = """ else if(f.validity.typeMismatch)f.setCustomValidity('Ellenőrizd az e-mail-címedet.');
 if(!f.reportValidity())return;"""

SUBMIT_PATCHES = [
    (
        SUBMIT_OLD,
        """ else if(f.validity.typeMismatch)f.setCustomValidity('Ellenőrizd az e-mail-címedet.');
 else if(f.id==='budget'&&f.value.trim()){
 const b=compact=budgetDigits(f);
 if(/[.,]\\d/.test(f.value.replace(/\\s/g,'')))f.setCustomValidity('Csak egész számot adj meg, tizedes nélkül.');
 else if(!b||!/^[0-9]+$/.test(b))f.setCustomValidity('Csak egész számot adj meg, tizedes nélkül.');
 }
 if(!f.reportValidity())return;""",
    ),
    (
        """ else if(f.validity.typeMismatch)f.setCustomValidity('Check your email address.');
 if(!f.reportValidity())return;""",
        """ else if(f.validity.typeMismatch)f.setCustomValidity('Check your email address.');
 else if(f.id==='budget'&&f.value.trim()){
 const b=budgetDigits(f);
 if(/[.,]\\d/.test(f.value.replace(/\\s/g,'')))f.setCustomValidity('Enter a whole number only (no decimals).');
 else if(!b||!/^[0-9]+$/.test(b))f.setCustomValidity('Enter a whole number only (no decimals).');
 }
 if(!f.reportValidity())return;""",
    ),
    (
        """ else if(f.validity.typeMismatch)f.setCustomValidity('Bitte prüfe deine E-Mail-Adresse.');
 if(!f.reportValidity())return;""",
        """ else if(f.validity.typeMismatch)f.setCustomValidity('Bitte prüfe deine E-Mail-Adresse.');
 else if(f.id==='budget'&&f.value.trim()){
 const b=budgetDigits(f);
 if(/[.,]\\d/.test(f.value.replace(/\\s/g,'')))f.setCustomValidity('Bitte nur eine ganze Zahl (ohne Dezimalstellen).');
 else if(!b||!/^[0-9]+$/.test(b))f.setCustomValidity('Bitte nur eine ganze Zahl (ohne Dezimalstellen).');
 }
 if(!f.reportValidity())return;""",
    ),
]


def main() -> None:
    text = PATH.read_text(encoding="utf-8")
    if "function onBudgetInput" in text:
        print("already patched")
        return

    for old, new in HTML:
        if old not in text:
            raise SystemExit(f"missing: {old[:50]}")
        text = text.replace(old, new, 1)

    if text.count(PANELS_LINE) != 3:
        raise SystemExit(f"panels line count {text.count(PANELS_LINE)}")

    blocks = [
        BUDGET_BLOCK.replace("__MSG__", MSGS["hu"]),
        BUDGET_BLOCK.replace("__MSG__", MSGS["en"]),
        BUDGET_BLOCK.replace("__MSG__", MSGS["de"]),
    ]
    parts = text.split(PANELS_LINE)
    if len(parts) != 4:
        raise SystemExit("split failed")
    text = parts[0]
    for i in range(3):
        text += PANELS_LINE + blocks[i] + parts[i + 1]

    for old, new in SUBMIT_PATCHES:
        if old not in text:
            raise SystemExit("submit patch missing")
        text = text.replace(old, new, 1)

    # fix typo in HU submit patch - I had compact=budgetDigits
    text = text.replace("const b=compact=budgetDigits", "const b=budgetDigits")

    PATH.write_text(text, encoding="utf-8")
    print("patched", PATH)


if __name__ == "__main__":
    main()