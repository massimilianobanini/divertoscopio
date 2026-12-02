"""Generate the online-only derivative of START-HERE; no semantic summarization."""
from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parents[1]
HEADER = "# START-HERE-ONLINE — copia operativa generata, V0.5.1\n\nNon caricare prima del gate. Questa copia contiene le sezioni operative di START-HERE; i due blocchi di fallback CORE e routing sono nel documento completo. Se un contratto o il registro non è accessibile, leggi START-HERE.md completo o usa il testo già fornito dall'utente. Non trattare questa copia come fallback autosufficiente.\n\n"
def build(s):
    core = s.index("FALLBACK CORE MINIMO — USA QUESTO")
    end = s.index("TEMPO PRIMA DEL PRIMO VALORE", core)
    reg = s.index("<!-- ROUTING-SNAPSHOT-BEGIN -->")
    marker = "<!-- ROUTING-SNAPSHOT-END -->"
    reg_end = s.index(marker) + len(marker)
    if not 0 <= core < end < reg < reg_end:
        raise ValueError("Marcatori fallback incoerenti")
    return (HEADER + s[:core]
            + "FALLBACK CORE MINIMO — consultalo in " + chr(96) + "START-HERE.md" + chr(96) + " completo se manca un contratto richiesto.\n\n"
            + s[end:reg]
            + "Fotografia di routing — consultala in " + chr(96) + "START-HERE.md" + chr(96) + " completo se SYSTEM-SUPPORT non è leggibile."
            + s[reg_end:])
if __name__ == "__main__":
    source = (ROOT / "START-HERE.md").read_text(encoding="utf-8")
    target = ROOT / "START-HERE-ONLINE.md"
    expected = build(source)
    if "--check" in sys.argv:
        if target.read_text(encoding="utf-8") != expected:
            raise SystemExit("START-HERE-ONLINE non aggiornato: rigenerare")
        print("PASS: copia operativa identica alla derivazione canonica")
    else:
        target.write_text(expected, encoding="utf-8")
