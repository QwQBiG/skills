# Mastery map

Keep one local UTF-8 `session.json`. Write the rubric and interface labels once in the learner's language. Complete missing labels or definitions when resuming an older record. If the language changes, translate the wording and preserve scores, observations and focus.

| Fields | Contents |
| --- | --- |
| `topic`, `lang` | Topic and language tag. Optional fields are `summary`, `dir` (default `auto`), `goal` (default 4) and `current` (explicit topic rating). |
| `levels` | Six objects in order 0–5, each with a short `label` and a `meaning` describing what the learner could demonstrate in this topic. |
| `abilities` | One object per subskill with `name`, short `status`, `evidence` from the learner's work, and `state` (`guided`, `observed`, or `unassessed`). Include `level` (0–5) when assessed. |
| `focus`, `next_check` | Set `focus: true` on the current ability. An optional `next_check` describes what to test without revealing the answer. |
| Captions | `evidence_label`, `scale_label`, `current_label`, `goal_label`, `focus_label`, `check_label`. |
| Actions | `move_label`, `detail_label`, `back_label`, `quit_label`, `page_label`. The viewer supplies the keys. |

## Show the map

From the skill directory, run `python3 scripts/render_map.py session.json` (Python 3.9+). Use the visible terminal or the learner's requested format. In chat, share a file-backed inline preview when available, otherwise link the standalone page.

| Surface | Arguments and delivery |
| --- | --- |
| Visible terminal | Run as shown. ↑/↓ or j/k selects, Return or Space expands evidence, s toggles the scale, q quits. |
| Terminal requested from chat | Add `--format command --output mastery.command`. Share `sh "/actual/path/mastery.command"`. On macOS, use `open -a Terminal "/actual/path/mastery.command"` when asked to display it. |
| Browser | Add `--format html --output mastery.html` and link the offline page. |
| Inline web preview | Add `--format fragment --output mastery-fragment.html` and pass the file to the preview. |

Generate only the selected view. Let the renderer write the markup directly to disk, keeping template and output out of the conversation. Reuse the export while its record is current. Use `--once` for a terminal snapshot, `--scale` for all definitions, or `--help` for other flags.
