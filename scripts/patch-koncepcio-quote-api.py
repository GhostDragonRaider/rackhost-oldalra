#!/usr/bin/env python3
"""Patch anticode-koncepcio.html: quote send via /api/quote instead of mailto."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PATH = ROOT / "public" / "anticode-koncepcio.html"

HTML_PATCHES = [
    (
        "Az üzenetet még nem küldted el. A gomb megnyitja a leveleződet, ahol ellenőrizheted és elküldheted a levelet az info@anticode.hu címre.<\\/small><\\/div>",
        'Az elküldés után visszaigazolást látsz itt. Egy munkanapon belül válaszolok.<\\/small><p id=\\"quoteSent\\" class=\\"notice\\" hidden role=\\"status\\"><\\/p><\\/div>',
    ),
    (
        '<a id=\\"mail\\" class=\\"btn\\" hidden>Levél megnyitása ↗<\\/a>',
        '<button type=\\"button\\" id=\\"mail\\" class=\\"btn\\" hidden>Ajánlatkérés elküldése<\\/button>',
    ),
    (
        "Your message hasn’t been sent yet. Open your email app to review it and send it to info@anticode.hu.<\\/small><\\/div>",
        'After sending you will see a confirmation here. I reply within one business day.<\\/small><p id=\\"quoteSent\\" class=\\"notice\\" hidden role=\\"status\\"><\\/p><\\/div>',
    ),
    (
        '<a id=\\"mail\\" class=\\"btn\\" hidden>Open email app ↗<\\/a>',
        '<button type=\\"button\\" id=\\"mail\\" class=\\"btn\\" hidden>Send quote request<\\/button>',
    ),
    (
        "Deine Nachricht wurde noch nicht gesendet. Öffne dein E-Mail-Programm, um sie zu prüfen und an info@anticode.hu zu senden.<\\/small><\\/div>",
        'Nach dem Senden siehst du hier eine Bestätigung. Ich antworte innerhalb eines Werktags.<\\/small><p id=\\"quoteSent\\" class=\\"notice\\" hidden role=\\"status\\"><\\/p><\\/div>',
    ),
    (
        '<a id=\\"mail\\" class=\\"btn\\" hidden>E-Mail öffnen ↗<\\/a>',
        '<button type=\\"button\\" id=\\"mail\\" class=\\"btn\\" hidden>Angebot anfragen<\\/button>',
    ),
]

MAIL_HU = "$('#mail').href='mailto:info@anticode.hu?subject='+encodeURIComponent('Ajánlatkérés – '+title)+'&body='+encodeURIComponent(text);"

MAIL_EN = "$('#mail').href='mailto:info@anticode.hu?subject='+encodeURIComponent('Quote request – '+title)+'&body='+encodeURIComponent(text);"

MAIL_DE = "$('#mail').href='mailto:info@anticode.hu?subject='+encodeURIComponent('Angebotsanfrage – '+title)+'&body='+encodeURIComponent(text);"


def mail_handler(
    sending: str,
    err_send: str,
    ok_msg: str,
    title_ok: str,
    btn_label: str,
    err_generic: str,
) -> str:
    return f"""$('#quoteSent').hidden=true;$('#summary').hidden=false;$('#mail').hidden=false;$('#mail').disabled=false;
 $('#mail').onclick=async()=>{{
 const btn=$('#mail');
 const payload={{service:title,name:$('#name').value.trim(),email:$('#email').value.trim(),phone:$('#phone').value.trim(),website:$('#web').value.trim(),budget:$('#budget').value.trim(),message:$('#message').value.trim()}};
 btn.disabled=true;const prev=btn.textContent;btn.textContent='{sending}';
 try{{
  const res=await fetch('/api/quote',{{method:'POST',headers:{{'Content-Type':'application/json'}},body:JSON.stringify(payload)}});
  const data=await res.json().catch(()=>({{}}));
  if(!res.ok||!data.ok)throw new Error(data.error||'{err_send}');
  document.querySelector('#request .panel:nth-of-type(4) small').hidden=true;
  $('#summary').hidden=true;btn.hidden=true;$('#prev').hidden=true;
  $('#quoteSent').hidden=false;$('#quoteSent').textContent=data.message||'{ok_msg}';
  $('#qTitle').textContent='{title_ok}';
 }}catch(err){{btn.disabled=false;btn.textContent='{btn_label}';alert(err.message||'{err_generic}');}}
 }};"""


def main() -> None:
    text = PATH.read_text(encoding="utf-8")
    if "/api/quote" in text and "quoteSent" in text:
        print("already patched")
        return

    for old, new in HTML_PATCHES:
        if old not in text:
            raise SystemExit(f"missing HTML fragment: {old[:70]}…")
        text = text.replace(old, new, 1)

    if text.count(MAIL_HU) != 1:
        raise SystemExit(f"expected 1 HU mailto, got {text.count(MAIL_HU)}")
    text = text.replace(
        MAIL_HU,
        mail_handler(
            "Küldés…",
            "Nem sikerült elküldeni.",
            "Ajánlatkérésed elküldve. Köszönöm — egy munkanapon belül jelentkezem.",
            "Ajánlatkérés elküldve",
            "Ajánlatkérés elküldése",
            "Hiba történt.",
        ),
        1,
    )

    if text.count(MAIL_EN) != 1:
        raise SystemExit(f"expected 1 EN mailto, got {text.count(MAIL_EN)}")
    text = text.replace(
        MAIL_EN,
        mail_handler(
            "Sending…",
            "Could not send.",
            "Your quote request was sent. Thank you — I will reply within one business day.",
            "Quote request sent",
            "Send quote request",
            "Something went wrong.",
        ),
        1,
    )

    if text.count(MAIL_DE) != 1:
        raise SystemExit(f"expected 1 DE mailto, got {text.count(MAIL_DE)}")
    text = text.replace(
        MAIL_DE,
        mail_handler(
            "Wird gesendet…",
            "Senden fehlgeschlagen.",
            "Anfrage gesendet. Danke — ich melde mich innerhalb eines Werktags.",
            "Anfrage gesendet",
            "Angebot anfragen",
            "Fehler.",
        ),
        1,
    )

    open_marker = "quote.showModal();renderStep(0);"
    reset = "quote.showModal();$('#quoteSent').hidden=true;$('#summary').hidden=false;renderStep(0);"
    if text.count(open_marker) != 3:
        raise SystemExit(f"expected 3 open markers, got {text.count(open_marker)}")
    text = text.replace(open_marker, reset)

    PATH.write_text(text, encoding="utf-8")
    print("patched", PATH)


if __name__ == "__main__":
    main()