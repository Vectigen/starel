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
        '<svg xmlns="http://www.w3.org/2000/svg" width="1060" height="306" '
        'viewBox="0 0 1060 306" role="img" aria-labelledby="title">',
        '<title id="title">Simulated field rotation and companion detection</title>',
        '<rect width="1060" height="306" fill="white"/>',
        '<g font-family="Helvetica Neue, Helvetica, Arial, sans-serif" '
        'font-size="19" font-weight="400" letter-spacing="-0.02em" fill="#202020">',
    ]

    def text(x, y, label, align="start"):
        lines.append(f'<text x="{x}" y="{y}" text-anchor="{align}">{label}</text>')

    text(24, 34, "Observing setup")
    text(272, 34, "Blends flagged")
    text(548, 34, "False alarms")
    text(1036, 34, "Blend MAE (K)", align="end")
    for i, (name, label) in enumerate(ROWS):
        y = 74 + i * 48
        case = cases[name]["guarded"]
        lines.append(f'<path d="M24 {y-24}H1036" stroke="#dedede"/>')
        text(24, y + 7, label)
        for x, group in [(272, "blend"), (548, "single_star")]:
            q = case[group]["triggers"] / case[group]["n"]
            for width, paint in [(150, "#e8e8e8"), (150 * q, "#444444")]:
                lines.append(
                    f'<rect x="{x}" y="{y-3}" width="{width:.3f}" height="6" fill="{paint}"/>'
                )
            text(x + 234, y + 7, f"{q:.1%}", align="end")
        text(1036, y + 7, f'{case["blend"]["mean_absolute_error_k"]:.1f}', align="end")
    return "\n".join(lines + ["</g></svg>", ""])


if __name__ == "__main__":
    (PANEL / "overview.svg").write_text(figure(), encoding="utf8")
