from pathlib import Path
from datetime import datetime

from docx import Document
from docx.shared import Inches, Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH


NOTES = {
    "title": "HP PCB PWM Synchronous Buck: Working Principles",
    "overview": [
        "This is a single-phase synchronous buck regulator generating the GT rail (VCCGT).",
        "Blocks: PWM gate-driver IC (HGATE/LGATE/BST/PHASE/EN), high/low-side MOSFET half-bridge, inductor + output capacitors, bootstrap diode+cap, and DCR current-sense network feeding OCP/IMON.",
    ],
    "cycle": [
        "Enable: With driver VCC present and EN/SYNC asserted, the driver accepts a logic PWM command.",
        "PWM high → HGATE turns on: SW/PHASE jumps to VIN; inductor current ramps up; energy is delivered to the load. The BST cap (charged when SW was low) provides gate voltage above SW.",
        "Dead-time: both FETs briefly off to avoid shoot-through.",
        "PWM low → LGATE turns on: synchronous rectification; inductor current freewheels to ground; SW falls near 0 V; BST cap recharges through the bootstrap diode.",
        "Control loop adjusts duty so sensed output equals target. In steady-state, Vout ≈ D × Vin (minus losses).",
    ],
    "sense_protect": [
        "Inductor-DCR current sense: R–C network across inductor mirrors DCR (≈2.1 mΩ) to produce a voltage proportional to inductor current.",
        "OCP: Driver compares the sense voltage to an internal threshold; noted ILF ≈ 2.7 mV/A; OCP min ≈ 41.6 A.",
        "PGOOD/FAULT outputs to system; TEMP/NTC for thermal derating/shutdown; UVLO/OVP protections typical.",
    ],
    "probe": [
        "Driver VCC present (often ~5 V).",
        "EN/SYNC asserted when rail should be on.",
        "PWM pin: logic PWM ~100–500 kHz.",
        "HGATE/LGATE: complementary ~5–10 V gate pulses with small dead-time.",
        "BST–SW: ~5–7 V when high-side is on.",
        "SW/PHASE: square wave from 0 V to VIN; duty tracks command/load.",
        "VOUT (VCCGT): stable DC with low ripple; hiccup indicates OCP/OTP.",
    ],
    "fail_hints": [
        "No output but PWM present: check BST diode/cap, gate resistors, or a shorted MOSFET.",
        "Immediate hiccup: incorrect DCR-sense components or shorted load.",
        "Low or noisy VOUT: aging output capacitors or poor ground on sense lines.",
    ],
    "formulas": [
        "Vout ≈ D × Vin (ideal buck).",
        "Il,peak ≈ Iout + (Vin − Vout) × D / (2 × L × fsw).",
        "Sense gain example: ~2.7 mV/A → 41.6 A at ~113 mV threshold.",
    ],
}


def add_heading(document: Document, text: str, level: int = 1) -> None:
    p = document.add_paragraph()
    run = p.add_run(text)
    if level == 1:
        run.bold = True
        run.font.size = Pt(16)
    elif level == 2:
        run.bold = True
        run.font.size = Pt(13)
    else:
        run.bold = True
    return None


essential_image_candidates = [
    Path("images/hp-pwm-diagram.png"),  # preferred path
    Path("images/pwm-diagram.png"),     # alternate common name
    Path("images/create-octocat.png"),  # placeholder if nothing else is available
]


def find_image_path() -> Path | None:
    for candidate in essential_image_candidates:
        if candidate.exists():
            return candidate
    return None


def build_document(output_path: Path) -> Path:
    doc = Document()

    # Title
    title = doc.add_paragraph()
    trun = title.add_run(NOTES["title"])
    trun.bold = True
    trun.font.size = Pt(20)
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER

    # Date line
    subtitle = doc.add_paragraph()
    srun = subtitle.add_run(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')} UTC")
    srun.italic = True
    subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER

    # Diagram
    img = find_image_path()
    if img is not None:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        try:
            doc.add_picture(str(img), width=Inches(6.5))
        except Exception:
            # If python-docx can't read the image, continue without it
            pass
        cap = doc.add_paragraph()
        cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        cap_run = cap.add_run("Figure: PWM buck schematic (embedded)")
        cap_run.italic = True
        if img.name == "create-octocat.png":
            cap_run.add_break()
            cap_run2 = cap.add_run("Note: Placeholder image used. Replace with images/hp-pwm-diagram.png and re-run script.")
            cap_run2.italic = True
    else:
        note = doc.add_paragraph()
        run = note.add_run("[Diagram missing] Place the schematic at images/hp-pwm-diagram.png and re-run.")
        run.italic = True

    # Sections
    def add_section(title_text: str, items: list[str]):
        add_heading(doc, title_text, level=2)
        for line in items:
            doc.add_paragraph(line, style="List Bullet")

    add_section("Overview", NOTES["overview"])
    add_section("How it works (one cycle)", NOTES["cycle"])
    add_section("Sensing and protection", NOTES["sense_protect"])
    add_section("What to probe when diagnosing", NOTES["probe"])
    add_section("Typical failure hints", NOTES["fail_hints"])
    add_section("Key formulas", NOTES["formulas"])

    # Footer note
    doc.add_paragraph()
    foot = doc.add_paragraph()
    frun = foot.add_run("Prepared for field reference; values are indicative and depend on exact IC/BoM.")
    frun.italic = True

    output_path.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(output_path))
    return output_path


if __name__ == "__main__":
    out = Path("docs/hp-pwm-notes.docx")
    result = build_document(out)
    print(f"Wrote: {result}")
