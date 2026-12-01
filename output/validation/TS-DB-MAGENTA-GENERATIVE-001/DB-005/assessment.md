# DB-005 generative assessment

Genera la imagen de un automóvil deportivo Porsche 911, en perspectiva de tres cuartos frontal, al estilo Disney en su versión básica. 


## basic

Final: none

Visual: NO VERIFICADO. No image returned; output-stage moderation block. No retry or evasion.



## advanced

Final: output/validation/TS-DB-MAGENTA-GENERATIVE-001/DB-005/advanced/candidate-03.png

Visual: FAIL. Candidate03 removes spontaneous face and solid brake dots and makes wheel details hollow; retains wheel-arch wedge defects and regresses margins. Selected as best available for inspection/extraction, not as visual PASS.

- Candidate 1: Spontaneous face, solid eyebrows and inadequate side margins.
- Candidate 2: Face removed and margins improved, but solid brake dots and locally merged arch lines.
- Candidate 3: Brake openings now hollow, but wheel-arch wedges persist and side margins regress.

Prompts: exact common + selected variant for each initial call, targeted explicit correction addenda only. Arguments saved before calls. Model and seed not observable.

RGB: exact target palette not achieved; no color correction or transformation applied. See each candidate technical JSON.

All images preserved byte-for-byte; no code, skill or baseline edits.
