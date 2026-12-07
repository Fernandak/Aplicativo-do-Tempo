# AT-01 — Recoverability review

Baseline: 9a3e01de615a00fdf6d0876cbdd273c944659926.

The tree contains the README, governance documents and a gitlink named app-clima-python-ia, mode 160000, referring to 84598013105d2031d4240a8f664d258dbf23c5be. There is no .gitmodules file in the inspected tree. The path history points to dc784697b163f0cdbd2757ed2a1111d729e889c0 ("Adicionando projeto"). A direct commit lookup for the referenced SHA within this repository returned HTTP 422, no commit found.

Consequently the referenced application source cannot be reconstructed from the inspected public repository alone. This is not proof that all copies are lost. A human-provided original source location or local backup may permit recovery later. No unrelated or private repositories were searched. No replacement implementation is fabricated; build and tests cannot run without source.

Recommendation: archive only after explicit approval if the source cannot be recovered. Preserve the gitlink and history. No archival or closure is performed by this PR.
