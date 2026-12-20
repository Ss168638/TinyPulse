"""Export pure-NumPy decision trees to a standalone ESP8266 C++ header."""

from pathlib import Path


def _emit_node(node: dict, indent: int) -> list[str]:
    pad = "  " * indent
    if "leaf" in node:
        return [f"{pad}return {node['leaf']};"]
    lines = [f"{pad}if (f[{node['feat']}] <= {node['thresh']:.5f}f) {{"]
    lines.extend(_emit_node(node["left"], indent + 1))
    lines.append(f"{pad}}} else {{")
    lines.extend(_emit_node(node["right"], indent + 1))
    lines.append(f"{pad}}}")
    return lines


def export_forest_to_header(trees: list[dict], n_classes: int, out_path: Path) -> None:
    lines = [
        "#ifndef MODEL_WEIGHTS_H",
        "#define MODEL_WEIGHTS_H",
        "// Auto-generated TinyPulse Random Forest (0=NO_FINGER, 1=VALID_PULSE, 2=MOTION_NOISE)",
        "",
    ]
    for idx, tree in enumerate(trees):
        lines.append(f"static inline int tree_{idx}(const float* f) {{")
        lines.extend(_emit_node(tree, 1))
        lines.append("}")
        lines.append("")

    lines.append("inline int predict_signal_quality(const float* f) {")
    lines.append(f"  int votes[{n_classes}] = {{0}};")
    for idx in range(len(trees)):
        lines.append(f"  votes[tree_{idx}(f)]++;")
    lines.append("  int bestClass = 0;")
    lines.append(f"  for (int c = 1; c < {n_classes}; c++) {{")
    lines.append("    if (votes[c] > votes[bestClass]) bestClass = c;")
    lines.append("  }")
    lines.append("  return bestClass;")
    lines.append("}")
    lines.append("#endif")

    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
