"""Generate the repository figure from the recorded optical decision counts."""

from .replay import REFERENCE, checked_summary

PANEL = REFERENCE / "rotation"
ROWS = (
    ("stationary", "Stationary"),
    ("pupil", "Rotated, aligned"),
    ("closer", "Half separation"),
    ("unknown_axis", "Unknown direction"),
    ("width_change", "Response changed"),
)


def figure() -> str:
    cases = checked_summary(PANEL)["cases"]
    lines = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="1060" height="502" '
        'viewBox="0 0 1060 502" role="img" aria-labelledby="title desc">',
        '<title id="title">Paired field rotation in synthetic photometry</title>',
        '<desc id="desc">The aligned case triggers on all blends. A changed response '
        "triggers on most single stars. Full counts are in the results table.</desc>",
        '<rect width="1060" height="502" fill="#f6f6f1"/>',
        '<g font-family="Helvetica, Arial, sans-serif" fill="#142e40">',
    ]

    def text(x, y, label, size=19, color="#142e40", weight=400, align="start"):
        lines.append(
            f'<text x="{x}" y="{y}" fill="{color}" font-size="{size}" '
            f'font-weight="{weight}" text-anchor="{align}">{label}</text>'
        )

    text(32, 37, "TIERRA+     /     SIMULATED J-BAND OBSERVATIONS", 15, "#096b66", 700)
    text(32, 81, "When does a second orientation reveal a companion?", 33, weight=700)
    text(32, 114, "Each row tests the same 36 atmospheric states under 32 noise draws.", 19)
    text(32, 164, "MEASUREMENT", 15, weight=700)
    text(285, 164, "BLENDS FLAGGED", 15, "#096b66", 700)
    text(590, 164, "SINGLES FLAGGED", 15, "#a03a1a", 700)
    text(1025, 164, "BLEND ERROR", 15, weight=700, align="end")
    for i, (name, label) in enumerate(ROWS):
        y = 190 + i * 51
        case = cases[name]["guarded"]
        lines.append(f'<path d="M32 {y-12}H1026" stroke="#c6cfc9"/>')
        text(32, y + 20, label, 20, weight=700 if i == 1 else 400)
        for x, group, color in [(285, "blend", "#097975"), (590, "single_star", "#bd4b24")]:
            q = case[group]["triggers"] / case[group]["n"]
            for width, paint in [(180, "#dce3df"), (180 * q, color)]:
                lines.append(
                    f'<rect x="{x}" y="{y+5}" width="{width:.3f}" ' f'height="14" fill="{paint}"/>'
                )
            text(x + 262, y + 20, f"{q:.1%}", 19, color, 700, align="end")
        text(1025, y + 20, f'{case["blend"]["mean_absolute_error_k"]:.1f} K', 20, align="end")
    text(
        32,
        456,
        "A flag selects the companion model. For a single star, that flag is a false alarm.",
        17,
    )
    text(
        32,
        482,
        "Error is the mean absolute difference from the primary temperature over all blends.",
        17,
    )
    return "\n".join(lines + ["</g></svg>", ""])


if __name__ == "__main__":
    (PANEL / "overview.svg").write_text(figure(), encoding="utf8")
