# DB-001 — evaluación generativa

Herramienta integrada image_gen; rol genérico. Prompts independientes por variante, plantilla común exacta y solo bloque seleccionado. Modelo y semilla no expuestos. Coloreado excluido.

Básica: candidate-02.png, PASS visual. La corrección amplió márgenes y sustituyó zonas faciales sólidas por contornos huecos.

Avanzada: candidate-03.png, FAIL. Agotadas dos correcciones. Candidate-02 mejoró márgenes y huecos pero introdujo tinta negra en ojos/nariz. Candidate-03 recuperó magenta, con regresión a márgenes escasos y pequeñas pupilas, fosas y remaches sólidos. Se selecciona solo como entrada diagnóstica disponible, sin certificación.

5 candidatos conservados sin transformación. candidate-manifest.json comprueba SHA256 igual entre cada fuente y copia. prompt-audit.json confirma plantilla, sustitución y argumentos guardados. assessment.json contiene los 12 criterios por candidato y separa dictamen visual de RGB/extracción.

RGB exacto, dimensiones y extracción quedan en la evaluación técnica del agente raíz. Un PASS visual no certifica RGB ni SVG. Comparación descriptiva, sin atribución causal ni certificación VideoScribe.
