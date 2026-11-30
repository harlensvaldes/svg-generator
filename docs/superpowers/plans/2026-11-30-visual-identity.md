# Identidad visual — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [x]`) syntax for tracking.

**Goal:** Aplicar la identidad oficial de trazoStudio en dos temas, con selector accesible y preferencia local.

**Architecture:** Un módulo pequeño aplica el tema antes del primer pintado y conecta el selector al cargar el DOM. Una hoja de tokens semánticos alimenta los tres CSS existentes; los recursos de dibujo quedan independientes. El logo oficial se sirve localmente intacto.

**Tech Stack:** JavaScript sin dependencias, CSS custom properties, HTML, Node test runner, Playwright y FastAPI existente.

**Spec:** `docs/superpowers/specs/2026-11-30-visual-identity-design.md`

## Global Constraints

- Todo el trabajo en `.worktrees/visual-identity`, rama `feat/visual-identity`; conservar main y el SVG del usuario.
- Claro: `#F5F3EE`, `#FFFFFF`, `#142C35`, `#F28C35`. Oscuro derivado del petróleo; naranja común con texto petróleo.
- Sin dependencias, cambios de backend ni cambios de organización o datos del dibujo.
- Preferencia local independiente de `.trazo`, inicialización antes de las hojas de estilo y fallo seguro sin almacenamiento.
- Cerrar los servidores temporales al terminar.

## Review Focus

- Preferencia guardada válida/inválida y acceso a localStorage que lanza excepción.
- Cambios del sistema antes y después de una elección explícita, sin duplicar eventos.
- Controles y diálogos heredados con colores literales, y foco visible en ambos temas.
- Cabecera estrecha con logo y selector, sin desbordamiento ni controles inaccesibles.
- Cambiar de tema con un proyecto abierto no altera selección, secuencia, máscara ni exportaciones.

### Task 1: Preferencia y selector de tema

**Files:** Create `studio/static/studio-theme.js`, `tests/studio_theme.test.cjs`; modify `studio/static/index.html`.

**Interfaces:** `StudioTheme` expone `STORAGE_KEY`, `resolveTheme(storage, prefersDark)`, `createController(environment)` para pruebas y un bootstrap de navegador. Atributo público `document.documentElement.dataset.theme`; botones `[data-theme-choice=light|dark]` con `aria-pressed`.

- [x] Escribir pruebas de comportamiento para elección persistida, sistema, fallo de almacenamiento y cambios del sistema.
- [x] Ejecutar `node --test tests/studio_theme.test.cjs`; comprobar fallo por módulo ausente.
- [x] Implementar bootstrap síncrono antes del CSS, selector y eventos, sin acceso al documento del editor.
- [x] Repetir pruebas y comprobar persistencia en navegador.

### Task 2: Sistema de colores y marca oficial

**Files:** Create `studio/static/theme.css`, `studio/static/brand/logo-TrazoStudio.svg`; modify `style.css`, `extras.css`, `studio-editor.css`, `index.html`, `favicon.svg` if an exact-logo SVG viewport is suitable.

**Interfaces:** Los CSS consumen tokens de fondo, panel, superficie, texto, borde, acento, selección, foco y estados definidos por `[data-theme]`. El módulo no altera CSS ni colores del dibujo por JavaScript.

- [x] Copiar el logo oficial y verificar SHA-256; inspeccionar su representación real.
- [x] Centralizar los colores de interfaz de las tres hojas; conservar lienzo y colores funcionales de zonas.
- [x] Integrar marca y selector con controles compactos y responsive; conservar la estructura del estudio.
- [x] Revisar capturas reales claro/oscuro, con proyecto abierto y en móvil. Corregir problemas observados sin crear tests que dupliquen el CSS.

### Task 3: Validación y documentación

**Files:** Modify `docs/guia-studio.md`; create a focused browser verification script and screenshots under `experiments/evidence-studio-editor/visual-identity/`.

**Interfaces:** El navegador usa el mismo módulo y CSS servidos por FastAPI, con el ejemplo real `.trazo` del tutorial.

- [x] Comprobar primera visita, selección por teclado, recarga, sistema y almacenamiento bloqueado.
- [x] Revisar menús, diálogos, máscara, zonas y secuencia; comparar el proyecto antes y después del cambio de tema.
- [x] Ejecutar todas las pruebas Node y Python, `git diff --check`, y revisión independiente de frontend del resultado completo.
- [x] Documentar el selector, registrar evidencia y cerrar el servidor de comprobación.
- [x] Guardar el trabajo verificado en la rama de la mejora; no integrar ni publicar sin nueva instrucción.
