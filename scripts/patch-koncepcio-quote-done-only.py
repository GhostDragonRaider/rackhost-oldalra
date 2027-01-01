#!/usr/bin/env python3
"""Quote popup: send button + confirmation-only success view."""
from pathlib import Path

PATH = Path(__file__).resolve().parents[1] / "public" / "anticode-koncepcio.html"

DONE_BLOCK = {
    "hu": (
        '<button type=\\"button\\" id=\\"mail\\" class=\\"btn\\" hidden>Küldés<\\/button><\\/div>\\n<\\/form>'
        '<div id=\\"quoteDone\\" hidden><h2 id=\\"quoteDoneTitle\\" tabindex=\\"-1\\">Ajánlatkérés elküldve<\\/h2>'
        '<p id=\\"quoteDoneMsg\\" class=\\"notice\\"><\\/p><button type=\\"button\\" class=\\"btn\\" id=\\"quoteDoneClose\\">Bezárás<\\/button><\\/div><\\/dialog>'
        '<dialog id=\\"modal\\" aria-labelledby=\\"modalTitle\\"><div class=\\"row\\"><div id=\\"category\\"'
    ),
    "en": (
        '<button type=\\"button\\" id=\\"mail\\" class=\\"btn\\" hidden>Send<\\/button><\\/div>\\n<\\/form>'
        '<div id=\\"quoteDone\\" hidden><h2 id=\\"quoteDoneTitle\\" tabindex=\\"-1\\">Quote request sent<\\/h2>'
        '<p id=\\"quoteDoneMsg\\" class=\\"notice\\"><\\/p><button type=\\"button\\" class=\\"btn\\" id=\\"quoteDoneClose\\">Close<\\/button><\\/div><\\/dialog>'
        '<dialog id=\\"modal\\" aria-labelledby=\\"modalTitle\\"><div class=\\"row\\"><div id=\\"category\\"'
    ),
    "de": (
        '<button type=\\"button\\" id=\\"mail\\" class=\\"btn\\" hidden>Senden<\\/button><\\/div>\\n<\\/form>'
        '<div id=\\"quoteDone\\" hidden><h2 id=\\"quoteDoneTitle\\" tabindex=\\"-1\\">Anfrage gesendet<\\/h2>'
        '<p id=\\"quoteDoneMsg\\" class=\\"notice\\"><\\/p><button type=\\"button\\" class=\\"btn\\" id=\\"quoteDoneClose\\">Schließen<\\/button><\\/div><\\/dialog>'
        '<dialog id=\\"modal\\" aria-labelledby=\\"modalTitle\\"><div class=\\"row\\"><div id=\\"category\\"'
    ),
}

OLD_SNIPPETS = {
    "hu": (
        '<button type=\\"button\\" id=\\"mail\\" class=\\"btn\\" hidden>Ajánlatkérés elküldése<\\/button><\\/div>\\n<\\/form><\\/dialog>'
        '<dialog id=\\"modal\\" aria-labelledby=\\"modalTitle\\"><div class=\\"row\\"><div id=\\"category\\"'
    ),
    "en": (
        '<button type=\\"button\\" id=\\"mail\\" class=\\"btn\\" hidden>Send quote request<\\/button><\\/div>\\n<\\/form><\\/dialog>'
        '<dialog id=\\"modal\\" aria-labelledby=\\"modalTitle\\"><div class=\\"row\\"><div id=\\"category\\"'
    ),
    "de": (
        '<button type=\\"button\\" id=\\"mail\\" class=\\"btn\\" hidden>Angebot anfragen<\\/button><\\/div>\\n<\\/form><\\/dialog>'
        '<dialog id=\\"modal\\" aria-labelledby=\\"modalTitle\\"><div class=\\"row\\"><div id=\\"category\\"'
    ),
}

SHOW_DONE_FN = r"""
function showQuoteDone(msg){
 $('#quoteDoneMsg').textContent=msg;
 $('#request').hidden=true;$('#progress').hidden=true;$('#qTitle').hidden=true;
 const ql=quote.querySelector('.row .label');if(ql)ql.hidden=true;
 $('#quoteDone').hidden=false;$('#quoteDoneTitle').focus({preventScroll:true});
}
$('#quoteDoneClose').onclick=()=>quote.close();
"""

SUCCESS_OLD = [
    (
        """  document.querySelector('#request .panel:nth-of-type(4) small').hidden=true;
  $('#summary').hidden=true;btn.hidden=true;$('#prev').hidden=true;
  $('#quoteSent').hidden=false;$('#quoteSent').textContent=data.message||'Ajánlatkérésed elküldve. Köszönöm — egy munkanapon belül jelentkezem.';
  $('#qTitle').textContent='Ajánlatkérés elküldve';""",
        "  showQuoteDone(data.message||'Ajánlatkérésed elküldve. Köszönöm — egy munkanapon belül jelentkezem.');",
    ),
    (
        """  document.querySelector('#request .panel:nth-of-type(4) small').hidden=true;
  $('#summary').hidden=true;btn.hidden=true;$('#prev').hidden=true;
  $('#quoteSent').hidden=false;$('#quoteSent').textContent=data.message||'Your quote request was sent. Thank you — I will reply within one business day.';
  $('#qTitle').textContent='Quote request sent';""",
        "  showQuoteDone(data.message||'Your quote request was sent. Thank you — I will reply within one business day.');",
    ),
    (
        """  document.querySelector('#request .panel:nth-of-type(4) small').hidden=true;
  $('#summary').hidden=true;btn.hidden=true;$('#prev').hidden=true;
  $('#quoteSent').hidden=false;$('#quoteSent').textContent=data.message||'Anfrage gesendet. Danke — ich melde mich innerhalb eines Werktags.';
  $('#qTitle').textContent='Anfrage gesendet';""",
        "  showQuoteDone(data.message||'Anfrage gesendet. Danke — ich melde mich innerhalb eines Werktags.');",
    ),
]

CATCH_BTN = [
    ("btn.textContent='Ajánlatkérés elküldése'", "btn.textContent='Küldés'"),
    ("btn.textContent='Send quote request'", "btn.textContent='Send'"),
    ("btn.textContent='Angebot anfragen'", "btn.textContent='Senden'"),
]

OPEN_OLD = "quote.showModal();$('#quoteSent').hidden=true;$('#summary').hidden=false;renderStep(0);"
OPEN_NEW = (
    "quote.showModal();$('#request').hidden=false;$('#progress').hidden=false;$('#qTitle').hidden=false;"
    "const ql=quote.querySelector('.row .label');if(ql)ql.hidden=false;$('#quoteDone').hidden=true;"
    "$('#quoteSent').hidden=true;$('#summary').hidden=false;renderStep(0);"
)


def main() -> None:
    text = PATH.read_text(encoding="utf-8")
    if text.count('id=\\"quoteDone\\"') >= 3:
        print("quoteDone already present")
        return

    for lang in ("hu", "en", "de"):
        old = OLD_SNIPPETS[lang]
        new = DONE_BLOCK[lang]
        if old not in text:
            raise SystemExit(f"missing {lang} button block")
        text = text.replace(old, new, 1)

    if "function showQuoteDone" not in text:
        anchor = "function renderStep(n){"
        if text.count(anchor) != 3:
            raise SystemExit("expected 3 renderStep")
        text = text.replace(anchor, SHOW_DONE_FN + anchor, 3)

    for old, new in SUCCESS_OLD:
        if old not in text:
            raise SystemExit("missing success block")
        text = text.replace(old, new, 1)

    for old, new in CATCH_BTN:
        text = text.replace(old, new)

    if text.count(OPEN_OLD) != 3:
        raise SystemExit(f"open reset count {text.count(OPEN_OLD)}")
    text = text.replace(OPEN_OLD, OPEN_NEW)

    PATH.write_text(text, encoding="utf-8")
    print("patched", PATH)


if __name__ == "__main__":
    main()