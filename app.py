"""Simple Gradio demo for the Hindi/Hinglish TTS text normalizer."""

from pathlib import Path
import sys

import gradio as gr

# Allow running `python app.py` directly without installing the package.
SRC_DIR = Path(__file__).resolve().parent / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from vaani_tn.pipeline import normalize_with_trace  # noqa: E402

EXAMPLES = [
    ["EMI ₹2,500 due on 5/1", True],
    ["Dear customer, EMI ₹12,500 due on 15/08/2026 before 5:00 PM.", True],
    ["Loan ₹1.5 lakh at 12.5% for 2 years", True],
    ["Your OTP is 3240 for A/c XXXX1234, call +91 9876543210", True],
    ["Pay 1/2 of Rs. 2,50,000 via UPI before 10:30 AM", False],
]


def run_normalizer(
    text: str, expand_abbreviations: bool
) -> tuple[str, list[list[str]]]:
    """Normalize input text and format trace events for the UI table."""
    if not text.strip():
        return "", []
    normalized, trace = normalize_with_trace(
        text, expand_abbreviations=expand_abbreviations
    )
    rows = [[event.rule, event.source, event.output] for event in trace]
    return normalized, rows


with gr.Blocks(title="Vaani TN — Hindi/Hinglish TTS Text Normalizer") as demo:
    gr.Markdown(
        "# Hindi / Hinglish TTS Text Normalizer\n"
        "Converts written banking/collections text into speakable Devanagari Hindi "
        "while preserving English words and protecting sensitive numeric entities."
    )

    with gr.Row():
        with gr.Column():
            input_box = gr.Textbox(
                label="Input Text",
                lines=4,
                placeholder="Example: EMI ₹2,500 due on 5/1 at 10:30 AM",
            )
            abbrev_toggle = gr.Checkbox(
                label="Expand banking abbreviations to Devanagari (EMI -> ई एम आई)",
                value=True,
            )
            run_btn = gr.Button("Normalize", variant="primary")

        with gr.Column():
            output_box = gr.Textbox(
                label="Normalized TTS Text",
                lines=4,
            )
            trace_table = gr.Dataframe(
                headers=["Rule", "Matched Source", "Normalized Output"],
                datatype=["str", "str", "str"],
                label="Rule Execution Trace",
                interactive=False,
            )

    gr.Examples(
        examples=EXAMPLES,
        inputs=[input_box, abbrev_toggle],
    )

    run_btn.click(
        fn=run_normalizer,
        inputs=[input_box, abbrev_toggle],
        outputs=[output_box, trace_table],
    )
    input_box.submit(
        fn=run_normalizer,
        inputs=[input_box, abbrev_toggle],
        outputs=[output_box, trace_table],
    )


if __name__ == "__main__":
    demo.launch()
